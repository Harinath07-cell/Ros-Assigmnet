#!/usr/bin/env python3
"""Logs every change of the /cmd_vel command together with what the robot actually did.

For each command segment it prints the command (forward/backward/left/right/stop), how long it
was active, and the change in odometry position and heading. Used to verify teleoperation:
    ros2 run harinath_bot_gazebo motion_logger --ros-args -p log_file:=/tmp/teleop_test.csv
"""
import math
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


def label(v, w):
    if abs(v) < 1e-3 and abs(w) < 1e-3:
        return 'STOP'
    parts = []
    if v > 1e-3:
        parts.append('FORWARD')
    elif v < -1e-3:
        parts.append('BACKWARD')
    if w > 1e-3:
        parts.append('LEFT')
    elif w < -1e-3:
        parts.append('RIGHT')
    return '+'.join(parts)


class MotionLogger(Node):
    def __init__(self):
        super().__init__('motion_logger')
        self.log_path = self.declare_parameter('log_file', '').value
        self.pose = None
        self.seg = None          # (label, v, w, t0, x0, y0, yaw0)
        self.create_subscription(Odometry, '/odom', self.on_odom, 20)
        self.create_subscription(Twist, '/cmd_vel', self.on_cmd, 10)
        self.out = open(self.log_path, 'w') if self.log_path else None
        if self.out:
            self.out.write('command,v_cmd,w_cmd,duration_s,dx_body_m,dy_body_m,dyaw_deg,end_x,end_y,end_yaw_deg\n')
        print('motion_logger: waiting for /cmd_vel ...', flush=True)

    def on_odom(self, m):
        p = m.pose.pose
        self.pose = (p.position.x, p.position.y, 2 * math.atan2(p.orientation.z, p.orientation.w))

    def close_segment(self):
        if self.seg is None or self.pose is None:
            return
        name, v, w, t0, x0, y0, th0 = self.seg
        x, y, th = self.pose
        # displacement expressed in the robot frame at the start of the segment
        dxw, dyw = x - x0, y - y0
        dx = dxw * math.cos(th0) + dyw * math.sin(th0)
        dy = -dxw * math.sin(th0) + dyw * math.cos(th0)
        dth = math.degrees(math.atan2(math.sin(th - th0), math.cos(th - th0)))
        dur = time.time() - t0
        print(f'{name:<14} v={v:+.2f} w={w:+.2f}  {dur:5.1f} s   moved fwd {dx:+.3f} m, side {dy:+.3f} m, '
              f'turned {dth:+6.1f} deg   -> pose ({x:.2f}, {y:.2f}, {math.degrees(th):.0f} deg)', flush=True)
        if self.out:
            self.out.write(f'{name},{v:.3f},{w:.3f},{dur:.2f},{dx:.4f},{dy:.4f},{dth:.2f},{x:.4f},{y:.4f},{math.degrees(th):.2f}\n')
            self.out.flush()

    def on_cmd(self, m):
        v, w = m.linear.x, m.angular.z
        name = label(v, w)
        if self.seg and self.seg[0] == name and abs(self.seg[1] - v) < 1e-6 and abs(self.seg[2] - w) < 1e-6:
            return                                   # same command repeated
        self.close_segment()
        if self.pose is not None:
            self.seg = (name, v, w, time.time(), *self.pose)


def main():
    rclpy.init()
    node = MotionLogger()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.close_segment()
        if node.out:
            node.out.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
