#!/usr/bin/env python3
"""Logs the SLAM correction (map -> odom) and both robot poses once per second to a CSV file.

With accurate wheel odometry the map -> odom correction should stay small; a sudden jump means
the scan matcher or a loop closure moved the robot to a wrong place.

Run while mapping:  ros2 run harinath_bot_slam map_odom_logger --ros-args -p log_file:=slam_tf.csv
"""
import math

import rclpy
from rclpy.node import Node
from tf2_ros import Buffer, TransformListener


def xyyaw(t):
    q = t.transform.rotation
    return (t.transform.translation.x, t.transform.translation.y,
            math.degrees(2 * math.atan2(q.z, q.w)))


class MapOdomLogger(Node):
    def __init__(self):
        super().__init__('map_odom_logger')
        self.declare_parameter('log_file', 'slam_tf.csv')
        self.tf = Buffer()
        TransformListener(self.tf, self)
        self.out = open(self.get_parameter('log_file').value, 'w')
        self.out.write('sim_time,map_x,map_y,map_yaw,odom_x,odom_y,odom_yaw,'
                       'corr_x,corr_y,corr_yaw,corr_dist\n')
        self.create_timer(1.0, self.tick)

    def tick(self):
        try:
            m = xyyaw(self.tf.lookup_transform('map', 'base_footprint', rclpy.time.Time()))
            o = xyyaw(self.tf.lookup_transform('odom', 'base_footprint', rclpy.time.Time()))
            c = xyyaw(self.tf.lookup_transform('map', 'odom', rclpy.time.Time()))
        except Exception:  # noqa: BLE001  (not available yet)
            return
        t = self.get_clock().now().nanoseconds / 1e9
        d = math.hypot(c[0], c[1])
        self.out.write(f'{t:.1f},' + ','.join(f'{v:.3f}' for v in m + o + c) + f',{d:.3f}\n')
        self.out.flush()


def main():
    rclpy.init()
    node = MapOdomLogger()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.out.close()


if __name__ == '__main__':
    main()
