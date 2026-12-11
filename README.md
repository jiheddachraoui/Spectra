<p align="center">
  <img src="docs/media/spectra_teaser.gif" alt="SPECTRA teaser: RGB and event cameras in day, dawn, night and tunnel scenes" width="720"><br>
  <sub><a href="docs/media/spectra_teaser.mp4">Watch in full quality (MP4)</a></sub>
</p>

<h1 align="center">SPECTRA</h1>

<p align="center">
  <b>A driving dataset with stereo event cameras, stereo RGB cameras, LiDAR and GPS</b><br>
  <sub>Day, dawn, night and tunnels, recorded on real roads in Normandy, France.</sub>
</p>

<p align="center">
  <a href="https://openreview.net/forum?id=mqCUxEsfsI"><img src="https://img.shields.io/badge/paper-OpenReview-b31b1b?style=flat-square" alt="Paper"></a>
  <a href="#download"><img src="https://img.shields.io/badge/data-link%20at%20publication-e5484d?style=flat-square" alt="Data"></a>
  <a href="toolkit/README.md"><img src="https://img.shields.io/badge/toolkit-python%203.8%2B-3d6cf5?style=flat-square" alt="Toolkit"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-BSD--3--Clause-434b5a?style=flat-square" alt="Code license"></a>
  <a href="https://anr.fr/Project-ANR-21-CE22-0006"><img src="https://img.shields.io/badge/ANR-CERBERE-0b5394?style=flat-square" alt="ANR CERBERE project"></a>
</p>

<p align="center">
  <a href="#what-is-spectra">About</a> ·
  <a href="#whats-inside">What's inside</a> ·
  <a href="#get-started">Get started</a> ·
  <a href="#download">Download</a> ·
  <a href="docs/DATA_FORMAT.md">Data format</a> ·
  <a href="#citation">Citation</a>
</p>

---

## What is SPECTRA?

Event cameras don't take pictures. Each pixel reports the moment its brightness changes, millions of times per
second. This makes them very good where normal cameras struggle: fast motion, darkness and harsh light.

**SPECTRA** lets you study them on the road. We mounted **two event cameras next to two normal (RGB) cameras**,
added a **LiDAR** and an **RTK-GPS/INS**, and drove through towns, suburbs and tunnels by day, at dawn and at
night. Every RGB frame comes with **dense depth** and **stereo disparity**, so you can train and test models for depth,
stereo and more. Semantic labels are planned for a later version.

SPECTRA was made by the [LITIS laboratory](https://www.litislab.fr/) (Normandie Université / INSA Rouen) within
the [ANR CERBERE project](https://litis-cerbere.univ-rouen.fr/).

## News

- **2026-10-30**: SPECTRA v1.0. Disparity maps for every depth frame and a Python [toolkit](toolkit/README.md).
- **2025**: paper at the IROS 2025 Workshop on Neuromorphic Perception for Real World Robotics (NeuRobots).

## At a glance

| 🎬 **26** sequences | ⏱️ **25 min** of driving | 🛣️ **10.2 km** | 📅 **4** recording days |
|:---:|:---:|:---:|:---:|
| 📷 **29,553** stereo RGB pairs | 🌊 **27,648** frames with dense depth | ⚡ **25.7 billion** events | 💾 about **367 GB** |

## The car

<p align="center"><img src="docs/media/rig.png" alt="The sensor rig on the car roof, front view" width="820"></p>

All sensors sit on the roof, facing forward. From left to right: RGB camera, event camera, event camera, RGB camera,
with the LiDAR just above them.

| | Sensor | Model |
|---|---|---|
| ⚡ | 2 event cameras | Prophesee EVK4 |
| 📷 | 2 RGB cameras, 1280×720 at 20 Hz | FLIR Blackfly S |
| 📡 | LiDAR, 32 beams | Ouster OS1-32 |
| 🛰️ | GPS / INS with RTK | iXblue ATLANS A7 |

<p align="center"><img src="docs/media/four_views.jpg" alt="What the four cameras see, left to right" width="820"></p>
<p align="center"><sub>The same moment seen by the four cameras.</sub></p>

## What's inside

Each sequence folder holds:

| | What you get | Folder |
|---|---|---|
| 📷 | Stereo RGB images | `rgb/` |
| ⚡ | Stereo event streams, plus the camera trigger | `events/` |
| 🌊 | Dense depth up to 50 m, and stereo disparity | `depth/` |
| 📡 | LiDAR map and the car's trajectory | `lidar_ins/` |
| 📡 | Raw LiDAR scans, one `.bin` file per scan (as in KITTI) | `lidar_bin/` |
| 🎞️ | Small preview videos | `preview/` |
| 💾 | The original ROS recording with every sensor | `raw/` |

Semantic segmentation of the RGB cameras (19 Cityscapes classes) is planned for a later version and is not part of v1.0.

<p align="center"><img src="docs/media/depth_day_suburbs.jpg" alt="RGB image, events and dense depth of the same frames" width="900"></p>
<p align="center"><sub>One sequence, three views: RGB image, events and dense depth (red = near, blue = far).</sub></p>

The depth comes from the LiDAR, spread to every pixel with the help of the segmentation, so object borders stay
sharp. The full method, every file format and the calibration are explained in **[docs/DATA_FORMAT.md](docs/DATA_FORMAT.md)**.

### Sequences

Each sequence is named after the time it was recorded, `YYYY-MM-DD-HH-MM-SS`.

| Day | Conditions | Sequences |
|---|---|---|
| 2024-10-24 | 🌅 dawn, low light | `2024-10-24-08-15-20`, `2024-10-24-08-15-34` |
| 2024-11-28 | 🌙 night, suburbs | `2024-11-28-18-25-59` |
| 2024-11-29 | 🚇 tunnels, and suburbs by day | `2024-11-29-11-08-17`, `2024-11-29-11-13-51`, `2024-11-29-11-27-15` |
| 2025-07-22 | ☀️ town and suburbs, afternoon | 20 sequences, `2025-07-22-15-51-18` to `2025-07-22-17-06-23` |

## Get started

**1. Download** one sequence (see [Download](#download)) and unzip it. You get a `SPECTRA/` folder.

**2. Install the toolkit:**

```bash
git clone https://github.com/jiheddachraoui/SPECTRA.git
cd SPECTRA/toolkit
pip install -r requirements.txt
```

**3. Open a sequence:**

```bash
python scripts/quickstart_read.py --root /path/to/SPECTRA --seq 2024-10-24-08-15-20
```

Or in Python:

```python
import spectra as sp

seq   = sp.Sequence("SPECTRA", "2024-10-24-08-15-20")
pair  = next(p for p in seq.pairs if seq.depth(p["stem"]) is not None)

image = seq.rgb(pair, "left")         # the left RGB image
depth = seq.depth(pair["stem"])       # depth in metres
```

The toolkit can also draw depth on the images, turn events into videos, make labels for the right camera and
extract data from the raw recordings. See the **[toolkit guide](toolkit/README.md)**.

## Reading the events

Each sequence has `events/left.h5` (left event camera, `cam2`), `events/right.h5` (right event camera, `cam3`)
and `events/trigger.txt`. The HDF5 files follow the [DSEC](https://dsec.ifi.uzh.ch/) layout:

| Dataset | Type | Meaning |
|---|---|---|
| `events/x` | uint16 | column, 0 to 1279 |
| `events/y` | uint16 | row, 0 to 719 |
| `events/p` | uint8 | polarity: 1 = ON (brightness up), 0 = OFF (brightness down) |
| `events/t` | uint32 | time in µs after `t_offset`, sorted |
| `t_offset` | int64, shape (1,) | start of the file, µs since the Unix epoch (UTC) |
| `ms_to_idx` | uint64 | `ms_to_idx[k]` = index of the first event with `t >= 1000·k` µs |

What to know before you read them:

- **Absolute time = `t_offset + t`**, in µs since the Unix epoch. The left and right files each have their own
  `t_offset`, so compare absolute times only.
- **`import hdf5plugin` first.** The files use the Zstandard HDF5 filter; without it h5py fails with
  `can't find plugin`.
- **Read by time window.** A file holds up to 1.4 billion events: slice it with `ms_to_idx`, never load it whole.
- **Pixels are raw (distorted).** Intrinsics, distortion and extrinsics of `event_left` and `event_right` are in
  `calib.yaml`.
- **Trigger.** `events/trigger.txt` has one edge per line, in **ns** since the Unix epoch (divide by 1000 to compare
  with event times), two edges per 50 ms cycle.

With the toolkit:

```python
import spectra as sp

seq  = sp.Sequence("SPECTRA", "2024-11-28-18-25-59")
pair = seq.pairs[len(seq.pairs) // 2]
t    = int(pair["t_left_ns"]) // 1000                      # RGB stamp, ns -> µs

with seq.events("left") as ev:                              # or "right"
    e = ev.window(t - 10_000, t + 10_000)                   # 20 ms around the image
x, y, p, t_us = e["x"], e["y"], e["p"], e["t"]              # t_us: absolute time (µs)
picture = sp.render(e)                                      # event frame, BGR
edges_ns = seq.trigger_ns()                                 # trigger edges (ns)
```

With plain h5py:

```python
# pip install numpy h5py hdf5plugin
import h5py, hdf5plugin, numpy as np

def read_events(path, t0_us, t1_us):
    """Events with t0_us <= t < t1_us, t in absolute Unix time (µs)."""
    with h5py.File(path, "r") as f:
        off = int(f["t_offset"][0])
        ms, n = f["ms_to_idx"], f["events/t"].shape[0]
        k0 = (t0_us - off) // 1000                       # first millisecond needed
        k1 = -(-(t1_us - off) // 1000)                   # last one, rounded up
        idx = lambda k: 0 if k < 0 else (n if k >= len(ms) else int(ms[k]))
        i0, i1 = idx(k0), idx(k1)
        x, y, p, t = (f["events"][k][i0:i1] for k in ("x", "y", "p", "t"))
    t = t.astype(np.int64) + off                         # absolute time = t_offset + t
    keep = (t >= t0_us) & (t < t1_us)
    return x[keep], y[keep], p[keep], t[keep]

x, y, p, t = read_events("SPECTRA/sequences/2024-11-28-18-25-59/events/left.h5", t0_us, t0_us + 20_000)
frame = np.zeros((720, 1280), np.int32)
np.add.at(frame, (y, x), np.where(p == 1, 1, -1))       # signed event count per pixel
```

To bring a LiDAR point into the left event camera: `p_event = inv(T_rgb_left_event_left) · T_rgb_left_lidar · p_lidar`,
then the `event_left` camera model of `calib.yaml`. More in **[docs/DATA_FORMAT.md](docs/DATA_FORMAT.md)**.

## Using the raw bag

`raw/<id>.bag` holds the iXblue INS and IMU, the LiDAR and its IMU, the two event streams and the trigger. The camera images are provided separately, blurred, in `rgb/` (their time stamps in the bag are in `rgb/timestamps.csv`). It is a ROS 1 bag, bz2-compressed: `rosbags` (Python, no ROS needed) and ROS Noetic read it as it is.

| Topic | Type | Rate | What |
|---|---|---|---|
| `/ixblue_ins_driver/ix/ins` | `ixblue_ins_msgs/Ins` | 200 Hz | iXblue INS solution: `latitude`, `longitude`, `altitude`, `heading`, `roll`, `pitch` (degrees, metres) and the speed. |
| `/ixblue_ins_driver/standard/imu` | `sensor_msgs/Imu` | 200 Hz | iXblue IMU: `angular_velocity` (rad/s), `linear_acceleration` (m/s²) and the orientation. |
| `/ixblue_ins_driver/standard/navsatfix` | `sensor_msgs/NavSatFix` | 200 Hz | iXblue position as a GNSS fix. |
| `/ouster/points` | `sensor_msgs/PointCloud2` | 20 Hz | One LiDAR scan, 1024 × 32 points. Fields `x y z` (m), `intensity`, `t` (time of the point inside the scan, ns), `reflectivity`, `ring` (beam), `ambient`, `range` (mm). |
| `/ouster/imu` | `sensor_msgs/Imu` | 100 Hz | The LiDAR's own IMU: angular velocity and acceleration. |
| `/prophesee/camera1_master/…`, `/prophesee/camera2_slave/…` | `prophesee_event_msgs/EventArray`, `Trigger` | – | Raw event buffers of the left and right event cameras, and the trigger edges. The same events are in `events/left.h5` and `right.h5`, in a layout that is easier to use. |

- **Time.** Each message has a `header.stamp`, the time of the measurement. Use it to match the sensors, and take the nearest sample (the INS and the IMUs run at 100 to 200 Hz).
- **LiDAR.** Points with `range = 0` have no return and can be dropped. The point time `t` lets you correct the motion of the car during a scan.
- **With the released files.** `lidar_ins/traj.txt` has one LiDAR pose per scan (a local ENU frame tied to the INS positions), and `calib.yaml` has the LiDAR to iXblue IMU transform (`T_lidar_imu`) and its time lag (`time_lag_imu_to_lidar_s`). A pose is stamped about 9 ms before the `header.stamp` of its scan: match each pose to the scan with the nearest `header.stamp` (the bag record time jitters by up to 100 ms, do not use it). The scans in `lidar_bin/` are named by this `header.stamp`, and the first 5 to 9 scans of a sequence have no pose.
- **Reading.** Read all the topics you need in one pass, as below, and save what you keep (for example with `numpy.savez`).

```python
# pip install numpy "rosbags==0.9.19"       (no ROS needed; the bz2 bag is read as it is)
import numpy as np
from rosbags.rosbag1 import Reader
from rosbags.serde import deserialize_cdr, ros1_to_cdr
from rosbags.typesys import get_types_from_msg, register_types
from rosbags.typesys.types import FIELDDEFS

def read(bag, topics, seconds=10):                 # one pass over the bag, for all the topics you need
    out = {t: [] for t in topics}
    with Reader(bag) as r:
        for c in r.connections:                    # the message definitions are stored in the bag
            if c.msgtype not in FIELDDEFS:
                register_types(get_types_from_msg(c.msgdef, c.msgtype))
        for c, t, raw in r.messages(connections=[c for c in r.connections if c.topic in topics]):
            if t > r.start_time + seconds * 1e9:
                break
            m = deserialize_cdr(ros1_to_cdr(raw, c.msgtype), c.msgtype)
            out[c.topic].append((m.header.stamp.sec + m.header.stamp.nanosec * 1e-9, m))   # header stamp, in seconds
    return out

d = read("SPECTRA/sequences/<id>/raw/<id>.bag", ["/ixblue_ins_driver/ix/ins", "/ouster/points"])
t, ins = d["/ixblue_ins_driver/ix/ins"][0]
print(ins.latitude, ins.longitude, ins.heading, ins.roll, ins.pitch)           # degrees

t, m = d["/ouster/points"][10]                     # one LiDAR scan
dt = np.dtype({"names": [f.name for f in m.fields], "offsets": [f.offset for f in m.fields], "itemsize": m.point_step,
               "formats": [{7: "<f4", 6: "<u4", 4: "<u2"}[f.datatype] for f in m.fields]})
p = np.frombuffer(m.data.tobytes(), dt)            # x y z intensity t reflectivity ring ambient range
xyz = np.c_[p["x"], p["y"], p["z"]][p["range"] > 0]    # metres, sensor frame; range = 0 means no return
print(len(p), "points,", len(xyz), "with a return, stamp", round(t, 3))
```

A longer version that prints the INS, both IMUs and one scan, and matches them in time, is
[`toolkit/scripts/read_bag_example.py`](toolkit/scripts/read_bag_example.py).

## Download

The data is distributed from the [project page](https://litis-spectra.univ-rouen.fr/index.html). You can download **one archive per
sequence and per data type**, so you only fetch what you need:

| Archive | Contents |
|---|---|
| `<id>_rgb.zip` | stereo RGB images (faces and licence plates blurred) and `timestamps.csv` |
| `<id>_events.zip` | both event streams and the trigger file |
| `<id>_depth.zip` | dense depth, stereo disparity and their extra maps |
| `<id>_lidar_ins.zip` | LiDAR map and trajectory |
| `<id>_lidar_bin.zip` | raw LiDAR scans (`.bin`), their time stamps and the time of each scan column |
| `<id>_calib.zip` | calibration and the left/right frame pairs |
| `<id>_preview.zip` | the two preview videos |
| `<id>.bag` | the original ROS recording, without the camera images (large) |
| `sequences.csv`, `FILES.json` | the list of sequences, and the list of every archive with its size and SHA-256 |

Unzip all archives into the same folder: they rebuild the `SPECTRA/` tree. `FILES.json` gives the size and SHA-256 of
every archive.

The simplest way is the download script, which resumes interrupted downloads, checks every SHA-256 and unpacks the
archives. Give data types to download only those, for all sequences:

```bash
# Linux or macOS
curl -O https://litis-spectra.univ-rouen.fr/download_spectra.sh
bash download_spectra.sh                 # everything, about 367 GB
bash download_spectra.sh rgb depth       # only some data types
```

```powershell
# Windows 10 or 11, in PowerShell
curl.exe -O https://litis-spectra.univ-rouen.fr/download_spectra.ps1
powershell -ExecutionPolicy Bypass -File download_spectra.ps1 rgb depth
```

Data types: `calib rgb events lidar_ins lidar_bin depth preview bag`. To pick single sequences, use the table on the
[download page](https://litis-spectra.univ-rouen.fr/download.html).

## Good to know

A few things worth reading before you use the data. The full list is in **[docs/DATA_NOTES.md](docs/DATA_NOTES.md)**.

- Depth is **ground truth** made from the LiDAR, up to 50 m. Some frames have no depth on purpose.
- Left and right images are matched through `pairs.csv`, **not by file name**.
- Some sequences drop frames, so don't assume a fixed frame rate.
- The clocks of the different sensors are not merged into one time axis.

## This repository

| Folder | What it is |
|---|---|
| [`toolkit/`](toolkit/README.md) | Python tools to read and visualise SPECTRA |
| [`docs/`](docs) | the data format, the data notes and the figures |

## Citation

If SPECTRA helps your work, please cite:

```bibtex
@inproceedings{dachraoui2025spectra,
  title     = {{SPECTRA}: Synchronized Stereo Event-Camera Driving Dataset for Diverse Perception Tasks},
  author    = {Dachraoui, Jihed and El Moudni, Anass and Planterose, Elsa and Kramm, S{\'e}bastien and Morbidi, Fabio and Boutteau, R{\'e}mi},
  booktitle = {IROS 2025 Workshop on Neuromorphic Perception for Real World Robotics (NeuRobots)},
  year      = {2025},
  url       = {https://openreview.net/forum?id=mqCUxEsfsI}
}
```

## License

The code in this repository is under the [BSD 3-Clause License](LICENSE). The data are under the
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) license: free for research and other
non-commercial use, with attribution; for commercial use, contact us.

## Acknowledgements

This work was supported by the French National Research Agency (ANR) through the
[CERBERE project](https://doi.org/10.67599/ANR-21-CE22-0006). We would like to thank Arnaud Citerin for setting up
the hosting of the dataset.

## Contact

Questions about the data or the toolkit? Please [open an issue](https://github.com/jiheddachraoui/SPECTRA/issues).
If you appear in the data and want an image removed, open an issue as well and we will get in touch.
