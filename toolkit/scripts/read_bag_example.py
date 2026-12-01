#!/usr/bin/env python3
"""
read_bag_example.py - read the INS, the IMUs and the LiDAR of a SPECTRA raw bag, without ROS.

  pip3 install --user numpy "rosbags==0.9.19"
  python3 read_bag_example.py /path/to/<id>.bag [seconds]      # default: the first 10 s of the bag

It prints the INS position and attitude, the IMU rates, one LiDAR scan, and for that scan the INS and IMU sample
closest in time. rosbags reads the bz2 bag as it is (no `rosbag decompress` needed). The bz2 chunks hold all the
topics together: read all the topics you need in ONE pass, as here, and save what you need (numpy .npz) for the next run.
Written for rosbags 0.9.19 (newer 0.9.x releases fail on the INS message definitions); the bag is only read.
"""
import sys
import numpy as np
from rosbags.rosbag1 import Reader
from rosbags.serde import deserialize_cdr, ros1_to_cdr
from rosbags.typesys import get_types_from_msg, register_types
from rosbags.typesys.types import FIELDDEFS

INS, IMU = "/ixblue_ins_driver/ix/ins", "/ixblue_ins_driver/standard/imu"
LIDAR, LIDAR_IMU = "/ouster/points", "/ouster/imu"
POINT_TYPES = {1: "i1", 2: "u1", 3: "<i2", 4: "<u2", 5: "<i4", 6: "<u4", 7: "<f4", 8: "<f8"}   # sensor_msgs/PointField


def read(bag, topics, seconds=None):
    """one pass over the bag: {topic: [(header stamp in s, message), ...]} for the given topics, in file order.
    seconds: stop that long after the first message of the bag."""
    out = {t: [] for t in topics}
    with Reader(bag) as r:
        for c in r.connections:        # the driver messages (ixblue_ins_msgs, prophesee) carry their definition in the bag
            if c.msgtype not in FIELDDEFS:
                register_types(get_types_from_msg(c.msgdef, c.msgtype))
        for c, t, raw in r.messages(connections=[c for c in r.connections if c.topic in topics]):
            if seconds is not None and t > r.start_time + seconds * 1e9:
                break
            m = deserialize_cdr(ros1_to_cdr(raw, c.msgtype), c.msgtype)
            out[c.topic].append((m.header.stamp.sec + m.header.stamp.nanosec * 1e-9, m))
    return out


def points(m):
    """a sensor_msgs/PointCloud2 as a numpy structured array (x, y, z, intensity, t, reflectivity, ring, ambient, range)."""
    dt = np.dtype({"names": [f.name for f in m.fields], "formats": [POINT_TYPES[f.datatype] for f in m.fields],
                   "offsets": [f.offset for f in m.fields], "itemsize": m.point_step})
    return np.frombuffer(m.data.tobytes(), dt)


if __name__ == "__main__":
    bag = sys.argv[1]
    d = read(bag, [INS, IMU, LIDAR_IMU, LIDAR], seconds=float(sys.argv[2]) if len(sys.argv) > 2 else 10.0)

    ins = d[INS]                                                # 200 Hz: position (deg, m) and attitude (deg)
    t_ins = np.array([t for t, _ in ins])
    a, b = ins[0][1], ins[-1][1]
    print(f"INS: {len(ins)} messages, {len(ins) / (t_ins[-1] - t_ins[0]):.0f} Hz, frame '{a.header.frame_id}'")
    print(f"  first: lat {a.latitude:.6f} lon {a.longitude:.6f} alt {a.altitude:.1f} m, "
          f"heading {a.heading:.1f} roll {a.roll:.1f} pitch {a.pitch:.1f} deg")
    print(f"  last:  lat {b.latitude:.6f} lon {b.longitude:.6f}")

    imu = d[IMU]                                                # 200 Hz: rad/s and m/s^2
    t_imu = np.array([t for t, _ in imu])
    gyro = np.array([[m.angular_velocity.x, m.angular_velocity.y, m.angular_velocity.z] for _, m in imu])
    acc = np.array([[m.linear_acceleration.x, m.linear_acceleration.y, m.linear_acceleration.z] for _, m in imu])
    print(f"INS IMU: {len(imu)} messages, mean acceleration {acc.mean(0).round(2)} m/s^2, mean gyro {gyro.mean(0).round(4)} rad/s")
    print(f"LiDAR IMU: {len(d[LIDAR_IMU])} messages, frame '{d[LIDAR_IMU][0][1].header.frame_id}', no orientation")

    t, m = d[LIDAR][min(10, len(d[LIDAR]) - 1)]                 # the 11th scan: 20 Hz, 1024 x 32 points
    p = points(m)
    ok = p["range"] > 0                                         # range = 0: no return, x = y = z = 0
    print(f"LiDAR scan: header stamp {t:.3f} s, {len(p)} points, {ok.sum()} with a return, frame '{m.header.frame_id}'")
    print(f"  x {p['x'][ok].min():.1f}..{p['x'][ok].max():.1f} m, range max {p['range'][ok].max() / 1000:.1f} m (mm in the file), "
          f"rings {p['ring'].min()}..{p['ring'].max()}, point time within the scan up to {p['t'].max() * 1e-6:.1f} ms")

    i, j = np.abs(t_ins - t).argmin(), np.abs(t_imu - t).argmin()   # match by HEADER stamp, not by the time stored in the bag
    print(f"  nearest INS sample: {abs(t_ins[i] - t) * 1e3:.1f} ms away, heading {ins[i][1].heading:.1f} deg")
    print(f"  nearest IMU sample: {abs(t_imu[j] - t) * 1e3:.1f} ms away")
