#!/usr/bin/env python3
"""Prints a summary of the live /map from SLAM Toolbox and the map -> base_footprint pose.

Run while mapping:  ros2 run harinath_bot_slam map_report
"""
import math

import rclpy
from nav_msgs.msg import OccupancyGrid
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from tf2_ros import Buffer, TransformListener


class MapReport(Node):
    def __init__(self):
        super().__init__('map_report')
        self.declare_parameter('duration', 4.0)
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                         durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.msg = None
        self.create_subscription(OccupancyGrid, '/map', self.on_map, qos)
        self.tf = Buffer()
        TransformListener(self.tf, self)

    def on_map(self, msg):
        self.msg = msg

    def report(self):
        m = self.msg
        if m is None:
            print('no /map received')
            return
        info = m.info
        cells = len(m.data)
        free = sum(1 for v in m.data if v == 0)
        occ = sum(1 for v in m.data if v >= 65)
        unknown = sum(1 for v in m.data if v < 0)
        print(f'/map frame={m.header.frame_id}  size={info.width} x {info.height} cells '
              f'({info.width * info.resolution:.2f} x {info.height * info.resolution:.2f} m)  '
              f'resolution={info.resolution:.3f} m')
        print(f'origin=({info.origin.position.x:.2f}, {info.origin.position.y:.2f})')
        print(f'cells: free={free} ({free * info.resolution ** 2:.2f} m^2)  occupied={occ}  '
              f'unknown={unknown}  total={cells}')
        for parent in ('map', 'odom'):
            try:
                t = self.tf.lookup_transform(parent, 'base_footprint', rclpy.time.Time())
                q = t.transform.rotation
                yaw = math.degrees(2 * math.atan2(q.z, q.w))
                print(f'{parent} -> base_footprint: x={t.transform.translation.x:.3f} '
                      f'y={t.transform.translation.y:.3f} yaw={yaw:.1f} deg')
            except Exception as e:  # noqa: BLE001
                print(f'{parent} -> base_footprint: unavailable ({e.__class__.__name__})')


def main():
    rclpy.init()
    node = MapReport()
    end = node.get_clock().now().nanoseconds + node.get_parameter('duration').value * 1e9
    while rclpy.ok() and node.get_clock().now().nanoseconds < end:
        rclpy.spin_once(node, timeout_sec=0.1)
    node.report()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
