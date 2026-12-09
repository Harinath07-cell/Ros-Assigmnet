#!/usr/bin/env python3
"""Drives the robot through waypoints by pressing keys in the visible teleop_twist_keyboard window.

Usage: teleop_drive_to.py X,Y [X,Y ...]   (map-frame coordinates, metres)

Only the teleop keys are used: j / l turn in place, i forward, k stop. The robot pose comes
from the map -> base_footprint transform published by SLAM Toolbox. If the LiDAR sees anything
closer than STOP_DIST in front while driving forward, the robot is stopped and the script exits.
"""
import math
import subprocess
import sys
import time

import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener

ARRIVE = 0.15                 # m
TURN_TOL = math.radians(4)    # stop turning when this close to the bearing
REALIGN = math.radians(14)    # stop and re-turn if the heading drifts this far while driving
STOP_DIST = 0.30              # m, LiDAR range in the front +-25 deg sector


def win_id():
    return subprocess.run(['bash', '-c', "wmctrl -l | awk '{t=$0; sub(/^[^ ]+ +[^ ]+ +[^ ]+ +/,\"\",t); "
                           "if(t==\"Teleop\") print $1}'"], capture_output=True, text=True).stdout.strip()


def key(k):
    subprocess.run(['wmctrl', '-i', '-a', win_id()])
    time.sleep(0.2)
    subprocess.run(['xdotool', 'key', k])


class Driver:
    def __init__(self):
        self.node = rclpy.create_node('teleop_drive_to')
        self.tf = Buffer()
        TransformListener(self.tf, self.node)
        self.front = float('inf')
        self.node.create_subscription(LaserScan, '/scan', self.on_scan, qos_profile_sensor_data)

    def on_scan(self, m):
        sector = [r for i, r in enumerate(m.ranges)
                  if abs(m.angle_min + i * m.angle_increment) < math.radians(25) and m.range_min < r]
        self.front = min(sector) if sector else float('inf')

    def pose(self):
        while True:
            rclpy.spin_once(self.node, timeout_sec=0.02)
            try:
                t = self.tf.lookup_transform('map', 'base_footprint', rclpy.time.Time())
            except Exception:  # noqa: BLE001  (transform not available yet)
                continue
            q = t.transform.rotation
            return t.transform.translation.x, t.transform.translation.y, 2 * math.atan2(q.z, q.w)

    def bearing_err(self, tx, ty):
        x, y, yaw = self.pose()
        target = math.atan2(ty - y, tx - x)
        return math.atan2(math.sin(target - yaw), math.cos(target - yaw)), math.hypot(tx - x, ty - y)

    def turn_to(self, tx, ty):
        err, _ = self.bearing_err(tx, ty)
        if abs(err) < TURN_TOL:
            return
        key('j' if err > 0 else 'l')
        sign = 1 if err > 0 else -1
        while True:
            err, _ = self.bearing_err(tx, ty)
            if abs(err) < TURN_TOL or err * sign < 0:
                break
        key('k')
        time.sleep(0.3)

    def go(self, tx, ty):
        while True:
            self.turn_to(tx, ty)
            key('i')
            while True:
                err, dist = self.bearing_err(tx, ty)
                if dist < ARRIVE:
                    key('k')
                    return True
                if self.front < STOP_DIST:
                    key('k')
                    print(f'  obstacle {self.front:.2f} m ahead - stopped')
                    return False
                if abs(err) > REALIGN:
                    key('k')
                    time.sleep(0.3)
                    break


def main():
    rclpy.init()
    d = Driver()
    for wp in sys.argv[1:]:
        tx, ty = (float(v) for v in wp.split(','))
        x, y, _ = d.pose()
        print(f'from ({x:+.2f}, {y:+.2f}) to waypoint ({tx:+.2f}, {ty:+.2f})', flush=True)
        if not d.go(tx, ty):
            break
        time.sleep(0.5)
        x, y, yaw = d.pose()
        print(f'  reached ({x:+.2f}, {y:+.2f}) yaw {math.degrees(yaw):+.0f} deg', flush=True)
    d.node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
