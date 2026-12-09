#!/usr/bin/env python3
"""Presses the teleop 'j' key, watches /odom, and presses 'k' when the robot faces the target.

Usage: teleop_turn_to.py TARGET_X TARGET_Y   (keys are sent to the focused Teleop window)
"""
import math
import subprocess
import sys
import time

import rclpy
from nav_msgs.msg import Odometry


def key(k):
    win = subprocess.run(['bash', '-c', "wmctrl -l | awk '{t=$0; sub(/^[^ ]+ +[^ ]+ +[^ ]+ +/,\"\",t); "
                          "if(t==\"Teleop\") print $1}'"], capture_output=True, text=True).stdout.strip()
    subprocess.run(['wmctrl', '-i', '-a', win])
    time.sleep(0.3)
    subprocess.run(['xdotool', 'key', k])


def main():
    tx, ty = float(sys.argv[1]), float(sys.argv[2])
    rclpy.init()
    node = rclpy.create_node('teleop_turn_to')
    pose = {}
    node.create_subscription(Odometry, '/odom', lambda m: pose.update(
        x=m.pose.pose.position.x, y=m.pose.pose.position.y,
        yaw=2 * math.atan2(m.pose.pose.orientation.z, m.pose.pose.orientation.w)), 10)
    while 'x' not in pose:
        rclpy.spin_once(node, timeout_sec=0.1)
    target = math.atan2(ty - pose['y'], tx - pose['x'])
    key('j')
    while True:
        rclpy.spin_once(node, timeout_sec=0.02)
        err = math.atan2(math.sin(target - pose['yaw']), math.cos(target - pose['yaw']))
        if abs(err) < math.radians(4):
            break
    key('k')
    print(f'target bearing {math.degrees(target):.1f} deg, stopped at {math.degrees(pose["yaw"]) % 360:.1f} deg')
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
