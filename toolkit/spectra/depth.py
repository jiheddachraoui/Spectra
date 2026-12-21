"""SPECTRA depth: mask of the pixels near depth edges, computed from the released dense depth alone.

Near a depth edge one pixel sees two surfaces, so the label (and any single LiDAR scan) is ambiguous there.
Over the 26 released sequences (every 25th frame, compared with the raw LiDAR scan closest in time):
  all pixels (support <= 2, <= 50 m)        91.0 % within 10 % of the raw scan
  without the 3 px band (20 % of pixels)    97.8 %
  without the 5 px band (26 % of pixels)    98.3 %

    import cv2
    dense = cv2.imread("depth/dense/<stem>.png", cv2.IMREAD_UNCHANGED) / 256.0   # metres, 0 = no depth
    band = edge_band(dense, radius=3)
    keep = (dense > 0) & ~band
"""
from __future__ import annotations

import numpy as np


def edge_band(dense, radius=3, step=0.1):
    """True on pixels within `radius` px of a depth edge, i.e. of two neighbouring pixels whose depths differ by more
    than `step` in log depth (about 10 %). `dense`: depth in metres, 0 where there is no depth."""
    import cv2
    valid = dense > 0
    lg = np.log(np.where(valid, dense, np.nan))
    gx = np.abs(np.diff(lg, axis=1, prepend=np.nan))
    gy = np.abs(np.diff(lg, axis=0, prepend=np.nan))
    edge = ((np.nan_to_num(gx) > step) | (np.nan_to_num(gy) > step)).astype(np.uint8)
    k = np.ones((2 * radius + 1, 2 * radius + 1), np.uint8)
    return cv2.dilate(edge, k) > 0
