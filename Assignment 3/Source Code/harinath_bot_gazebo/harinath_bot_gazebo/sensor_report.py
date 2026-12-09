#!/usr/bin/env python3
"""Listens to /scan, /camera/image_raw and /odom for a few seconds and prints what arrived.

Used to verify sensor publication from the command line:
    ros2 run harinath_bot_gazebo sensor_report --ros-args -p duration:=5.0
"""
import math
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Image, LaserScan


class SensorReport(Node):
    def __init__(self):
        super().__init__('sensor_report')
        self.duration = self.declare_parameter('duration', 5.0).value
        self.scans, self.images, self.odoms = [], [], []
        self.create_subscription(LaserScan, '/scan', lambda m: self.scans.append(m), qos_profile_sensor_data)
        self.create_subscription(Image, '/camera/image_raw', lambda m: self.images.append(m), qos_profile_sensor_data)
        self.create_subscription(Odometry, '/odom', lambda m: self.odoms.append(m), 10)

    def run(self):
        end = time.time() + self.duration
        while rclpy.ok() and time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.05)
        d = self.duration
        print(f'--- sensor report over {d:.1f} s (wall clock) ---')
        if self.scans:
            s = self.scans[-1]
            valid = [(r, s.angle_min + i * s.angle_increment) for i, r in enumerate(s.ranges)
                     if s.range_min <= r <= s.range_max and math.isfinite(r)]
            near = min(valid) if valid else (float('nan'), 0.0)
            print(f'/scan          {len(self.scans)} msgs ({len(self.scans) / d:.1f} Hz)  frame={s.header.frame_id}  '
                  f'beams={len(s.ranges)}  angle {math.degrees(s.angle_min):.0f}..{math.degrees(s.angle_max):.0f} deg  '
                  f'range {s.range_min:.2f}..{s.range_max:.1f} m')
            print(f'               valid returns={len(valid)}  nearest={near[0]:.2f} m at {math.degrees(near[1]):.0f} deg  '
                  f'front(0 deg)={s.ranges[len(s.ranges) // 2]:.2f} m')
        else:
            print('/scan          NO MESSAGES')
        if self.images:
            im = self.images[-1]
            data = bytes(im.data)
            mean = sum(data[::97]) / max(1, len(data[::97]))
            print(f'/camera/image_raw {len(self.images)} msgs ({len(self.images) / d:.1f} Hz)  '
                  f'{im.width}x{im.height} {im.encoding}  frame={im.header.frame_id}  mean pixel={mean:.0f}')
        else:
            print('/camera/image_raw NO MESSAGES')
        if self.odoms:
            p = self.odoms[-1].pose.pose
            yaw = 2 * math.atan2(p.orientation.z, p.orientation.w)
            print(f'/odom          {len(self.odoms)} msgs ({len(self.odoms) / d:.1f} Hz)  '
                  f'x={p.position.x:.3f} y={p.position.y:.3f} yaw={math.degrees(yaw):.1f} deg')
        else:
            print('/odom          NO MESSAGES')


def main():
    rclpy.init()
    node = SensorReport()
    node.run()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
