"""Access to one SPECTRA sequence in the release tree:

    SPECTRA/sequences/<id>/
        calib.yaml, pairs.csv
        rgb/{left,right}/<stamp>.png          raw images
        semantic/{left,right}/                labels on the raw images, one per image (same stamp)
        depth/{dense,sparse,support,moving,disparity}/<stem>.png   rectified left frame
        events/{left,right}.h5, events/trigger.txt
        lidar_ins/traj.txt, lidar_ins/scans.pcd
        lidar_bin/lidar/<header_stamp_ns>.bin, lidar_bin/timestamps.csv, lidar_bin/column_t_ns.npy

Left and right frames are matched only through pairs.csv (stem -> right_file), never by name.
Not every pair has depth / disparity: the readers return None when a file is missing.
"""

from __future__ import annotations

import csv
from functools import cached_property
from pathlib import Path

import cv2
import numpy as np
import yaml

from .events import EventFile
from .rectify import StereoRig
from .semantic import read_labels

DEPTH_SCALE = 256.0  # depth/dense, depth/sparse: metres = value / 256
DISPARITY_SCALE = 64.0  # depth/disparity: pixels = value / 64


class Sequence:
    def __init__(self, root: str | Path, seq_id: str):
        self.id = seq_id
        self.dir = Path(root) / "sequences" / seq_id
        if not self.dir.is_dir():
            raise FileNotFoundError(f"no sequence folder {self.dir}")

    @cached_property
    def pairs(self) -> list:
        """Rows of pairs.csv: stem, left_file, right_file, t_left_ns, t_right_ns, dt_ms, residual_ms."""
        with open(self.dir / "pairs.csv") as f:
            return list(csv.DictReader(f))

    @cached_property
    def calib(self) -> dict:
        return yaml.safe_load(open(self.dir / "calib.yaml"))

    @cached_property
    def rig(self) -> StereoRig:
        return StereoRig(self.dir / "calib.yaml")

    # ---- images and labels (raw camera frames)

    def rgb(self, pair: dict, side: str = "left") -> np.ndarray:
        """BGR image (OpenCV order) of the left or right camera for a row of pairs.csv."""
        return cv2.imread(str(self.dir / "rgb" / side / pair[f"{side}_file"]), cv2.IMREAD_COLOR)

    def semantic_path(self, pair: dict, side: str = "left") -> Path | None:
        stamp = Path(pair[f"{side}_file"]).stem
        folder = self.dir / "semantic" / side
        for name in (f"{stamp}.png", f"seg_map_{stamp}.png"):
            if (folder / name).exists():
                return folder / name
        return None

    def semantic(self, pair: dict, side: str = "left") -> np.ndarray | None:
        """Class ids (Cityscapes train ids, 255 = void) or None if there is no label file."""
        path = self.semantic_path(pair, side)
        return None if path is None else read_labels(path)

    # ---- depth layers (rectified left frame)

    def _png(self, layer: str, stem: str) -> np.ndarray | None:
        path = self.dir / "depth" / layer / f"{stem}.png"
        return cv2.imread(str(path), cv2.IMREAD_UNCHANGED) if path.exists() else None

    def depth(self, stem: str, layer: str = "dense") -> np.ndarray | None:
        """Depth in metres (0 = none) of layer dense or sparse."""
        raw = self._png(layer, stem)
        return None if raw is None else raw.astype(np.float32) / DEPTH_SCALE

    def disparity(self, stem: str) -> np.ndarray | None:
        """Disparity in pixels (0 = none). Rectified left (x, y) matches rectified right (x - d, y)."""
        raw = self._png("disparity", stem)
        return None if raw is None else raw.astype(np.float32) / DISPARITY_SCALE

    def support(self, stem: str) -> np.ndarray | None:
        """0 = measured LiDAR point, 1..254 = px to the nearest measured pixel, 255 = no depth."""
        return self._png("support", stem)

    def moving(self, stem: str) -> np.ndarray | None:
        """255 = depth on a moving object, 0 = not."""
        return self._png("moving", stem)

    # ---- events, trigger, trajectory, LiDAR scans

    def events(self, side: str = "left") -> EventFile:
        return EventFile(self.dir / "events" / f"{side}.h5")

    def trigger_ns(self) -> np.ndarray:
        """Trigger edges of the left event camera (ns), two per 50 ms cycle."""
        return np.loadtxt(self.dir / "events" / "trigger.txt", dtype=np.int64, ndmin=1)

    def trajectory(self) -> np.ndarray:
        """lidar_ins/traj.txt as an (N, 8) array: timestamp_s, x, y, z, qx, qy, qz, qw (LiDAR pose, local ENU frame)."""
        return np.loadtxt(self.dir / "lidar_ins" / "traj.txt", comments="#", ndmin=2)

    @cached_property
    def lidar_stamps_ns(self) -> np.ndarray:
        """header.stamp (ns) of every raw LiDAR scan in lidar_bin/, in time order (row k = scan k)."""
        with open(self.dir / "lidar_bin" / "timestamps.csv", newline="") as f:
            return np.array([int(r["header_stamp_ns"]) for r in csv.DictReader(f)], dtype=np.int64)

    def lidar_scan(self, k: int) -> np.ndarray:
        """Raw scan k as a (32, 1024, 4) float32 array: x, y, z (m, LiDAR frame), intensity.
        Row = ring, column = firing column; (0, 0, 0) = no return. Not deskewed."""
        f = self.dir / "lidar_bin" / "lidar" / f"{self.lidar_stamps_ns[k]}.bin"
        return np.fromfile(f, dtype=np.float32).reshape(32, 1024, 4)

    def lidar_column_t_ns(self) -> np.ndarray:
        """(scans, 1024) uint32: time of each column after the scan's header.stamp, for deskewing."""
        return np.load(self.dir / "lidar_bin" / "column_t_ns.npy")

    def lidar_pose_index(self, max_gap_ms: float = 20.0) -> np.ndarray:
        """For each scan, the row of trajectory() that belongs to it, or -1 (the first scans have no pose).
        A pose is stamped about 9 ms before the header.stamp of its scan, so the nearest pose is taken."""
        t_pose = np.round(self.trajectory()[:, 0] * 1e9).astype(np.int64)
        t_scan = self.lidar_stamps_ns
        j = np.clip(np.searchsorted(t_pose, t_scan), 1, len(t_pose) - 1)
        j = np.where(np.abs(t_pose[j - 1] - t_scan) < np.abs(t_pose[j] - t_scan), j - 1, j)
        return np.where(np.abs(t_pose[j] - t_scan) <= max_gap_ms * 1e6, j, -1)


def sequence_ids(root: str | Path) -> list:
    """Ids of the sequences found under <root>/sequences."""
    return sorted(p.name for p in (Path(root) / "sequences").iterdir() if p.is_dir())
