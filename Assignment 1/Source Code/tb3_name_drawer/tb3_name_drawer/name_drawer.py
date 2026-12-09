#!/usr/bin/env python3
"""Assignment 1 - make a TurtleBot3 write HARINATH with its motion.

Every letter is a list of strokes inside a 1 x 2 unit box. For every segment the
node first ROTATES in place to face the next point, STOPS, then drives
STRAIGHT to it and STOPS again. All motion is sent as geometry_msgs/Twist on
/cmd_vel; /odom feedback closes the loop on heading and distance so letters
stay recognisable.

A TurtleBot has no pen, so the node keeps a virtual pen state: while the pen is
"down" the robot's real odometry positions are published as a red LINE_LIST
marker (/name_trace) - that is the written name. Travel moves between strokes
are only shown in the grey full-trajectory path (/robot_path). Every odometry
sample is also written to a CSV file for the post-run trajectory plot.
"""
import csv
import math
import os
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import Point, PoseStamped, Twist
from nav_msgs.msg import Odometry, Path
from visualization_msgs.msg import Marker

# Strokes for each letter, in a box 1 wide x 2 tall (origin bottom-left).
LETTERS = {
    'H': [[(0, 0), (0, 2)], [(0, 1), (1, 1)], [(1, 2), (1, 0)]],
    'A': [[(0, 0), (0.5, 2), (1, 0)], [(0.25, 1), (0.75, 1)]],
    'R': [[(0, 0), (0, 2), (0.75, 2), (1, 1.75), (1, 1.25), (0.75, 1), (0, 1), (1, 0)]],
    'I': [[(0, 2), (1, 2)], [(0.5, 2), (0.5, 0)], [(0, 0), (1, 0)]],
    'N': [[(0, 0), (0, 2), (1, 0), (1, 2)]],
    'T': [[(0, 2), (1, 2)], [(0.5, 2), (0.5, 0)]],
}


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def yaw_from_quat(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class NameDrawer(Node):
    def __init__(self):
        super().__init__('name_drawer')
        self.declare_parameter('name', 'HARINATH')
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('linear_speed', 0.20)    # m/s  (Burger max 0.22)
        self.declare_parameter('angular_speed', 1.2)    # rad/s (Burger max 2.84)
        self.declare_parameter('linear_accel', 0.15)    # m/s^2 used for braking profile
        self.declare_parameter('angular_accel', 1.5)    # rad/s^2 used for braking profile
        self.declare_parameter('letter_width', 0.5)     # m
        self.declare_parameter('letter_height', 1.0)    # m
        self.declare_parameter('gap', 0.3)              # m between letters
        self.declare_parameter('csv_path', os.path.expanduser('~/name_drawer_trajectory.csv'))

        self.text = self.get_parameter('name').value.upper()
        self.v_max = float(self.get_parameter('linear_speed').value)
        self.w_max = float(self.get_parameter('angular_speed').value)
        self.a_lin = float(self.get_parameter('linear_accel').value)
        self.a_ang = float(self.get_parameter('angular_accel').value)
        self.lw = float(self.get_parameter('letter_width').value)
        self.lh = float(self.get_parameter('letter_height').value)
        self.gap = float(self.get_parameter('gap').value)

        cmd_topic = self.get_parameter('cmd_vel_topic').value
        self.cmd_pub = self.create_publisher(Twist, cmd_topic, 10)
        self.trace_pub = self.create_publisher(Marker, '/name_trace', 10)
        self.path_pub = self.create_publisher(Path, '/robot_path', 10)
        self.create_subscription(Odometry, self.get_parameter('odom_topic').value, self._on_odom, 20)

        self.x = self.y = self.yaw = None
        self.frame = 'odom'
        self.pen_down = False
        self.trace = Marker()
        self.trace.ns, self.trace.id, self.trace.type = 'name', 0, Marker.LINE_LIST
        self.trace.scale.x = 0.04
        self.trace.color.r, self.trace.color.a = 1.0, 1.0
        self.trace.pose.orientation.w = 1.0
        self.path = Path()
        self.last_pen_pt = None
        self.t0 = time.time()

        self.csv_file = open(self.get_parameter('csv_path').value, 'w', newline='')
        self.csv = csv.writer(self.csv_file)
        self.csv.writerow(['t', 'x', 'y', 'yaw', 'pen_down'])
        self.get_logger().info(f'Writing "{self.text}" by publishing Twist on {cmd_topic}')

    # ---------- feedback + visualisation ----------
    def _on_odom(self, msg):
        p = msg.pose.pose
        self.x, self.y, self.yaw = p.position.x, p.position.y, yaw_from_quat(p.orientation)
        self.frame = msg.header.frame_id or 'odom'
        self.csv.writerow([f'{time.time() - self.t0:.3f}', f'{self.x:.4f}', f'{self.y:.4f}',
                           f'{self.yaw:.4f}', int(self.pen_down)])

        ps = PoseStamped()
        ps.header = msg.header
        ps.pose = p
        self.path.poses.append(ps)
        if len(self.path.poses) % 5 == 0:
            self.path.header = msg.header
            self.path_pub.publish(self.path)

        pt = Point(x=self.x, y=self.y, z=0.01)
        if self.pen_down:
            if self.last_pen_pt is not None:
                self.trace.points += [self.last_pen_pt, pt]
            self.last_pen_pt = pt
            self.trace.header = msg.header
            self.trace_pub.publish(self.trace)
        else:
            self.last_pen_pt = None

    def set_pen(self, down):
        self.pen_down = down
        if not down:
            self.last_pen_pt = None

    # ---------- helpers ----------
    def spin_for(self, seconds):
        end = time.time() + seconds
        while rclpy.ok() and time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.01)

    def publish(self, v=0.0, w=0.0):
        msg = Twist()
        msg.linear.x = float(v)
        msg.angular.z = float(w)
        self.cmd_pub.publish(msg)

    def stop(self, settle=0.4):
        """Explicit stop command between every movement, then let the robot settle."""
        end = time.time() + settle
        while rclpy.ok() and time.time() < end:
            self.publish(0.0, 0.0)
            self.spin_for(0.05)

    def check_stall(self, state):
        """Abort if the robot is commanded to move but odometry has not changed for 10 s."""
        now = (self.x, self.y, self.yaw)
        if state.get('pose') is None or max(abs(a - b) for a, b in zip(now, state['pose'])) > 0.002:
            state['pose'], state['since'] = now, time.time()
        elif time.time() - state['since'] > 10.0:
            raise RuntimeError('Robot is not moving although velocity is commanded - '
                               'check that it is on the ground and /cmd_vel is connected')

    def wait_for_odom(self):
        self.get_logger().info('Waiting for odometry...')
        while rclpy.ok() and self.x is None:
            rclpy.spin_once(self, timeout_sec=0.1)

    # ---------- primitive motions ----------
    def rotate_to(self, target):
        """Rotate in place (angular.z only) until facing `target` heading."""
        stall = {}
        while rclpy.ok():
            self.check_stall(stall)
            err = wrap(target - self.yaw)
            if abs(err) < 0.015:
                break
            # braking profile: never command more than we can stop from in the remaining angle
            w = min(self.w_max, math.sqrt(2.0 * self.a_ang * abs(err)), 3.0 * abs(err))
            w = max(w, 0.08)
            self.publish(0.0, math.copysign(w, err))
            self.spin_for(0.02)
        self.stop()

    def drive_to(self, x, y):
        """Drive straight (linear.x with small heading correction) to (x, y)."""
        stall = {}
        while rclpy.ok():
            self.check_stall(stall)
            dx, dy = x - self.x, y - self.y
            dist = math.hypot(dx, dy)
            ahead = dx * math.cos(self.yaw) + dy * math.sin(self.yaw)
            if dist < 0.015 or ahead < 0:       # reached, or just passed the point
                break
            v = min(self.v_max, math.sqrt(2.0 * self.a_lin * dist), 2.0 * dist)
            v = max(v, 0.03)
            w = 2.0 * wrap(math.atan2(dy, dx) - self.yaw) if dist > 0.05 else 0.0
            self.publish(v, max(-0.5, min(0.5, w)))
            self.spin_for(0.02)
        self.stop()

    def go_to(self, x, y):
        if math.hypot(x - self.x, y - self.y) < 0.015:
            return
        self.rotate_to(math.atan2(y - self.y, x - self.x))
        self.drive_to(x, y)

    # ---------- drawing ----------
    def draw(self):
        self.wait_for_odom()
        x0, y0 = self.x, self.y                  # word starts where the robot starts
        n = len(self.text)
        for i, ch in enumerate(self.text):
            strokes = LETTERS.get(ch)
            if strokes is None:
                self.get_logger().warn(f'No strokes for "{ch}", skipping')
                continue
            ox = x0 + i * (self.lw + self.gap)
            self.get_logger().info(f'Letter {i + 1}/{n}: {ch}')
            for stroke in strokes:
                pts = [(ox + px * self.lw, y0 + py * self.lh / 2.0) for px, py in stroke]
                self.set_pen(False)              # travel without drawing
                self.go_to(*pts[0])
                self.set_pen(True)               # draw the stroke
                for p in pts[1:]:
                    self.go_to(*p)
        self.set_pen(False)
        total = n * self.lw + (n - 1) * self.gap
        self.go_to(x0 + total / 2.0, y0 - 0.5)  # park below the middle of the word
        self.rotate_to(math.pi / 2)
        self.stop()
        self.get_logger().info(f'Finished writing "{self.text}" in {time.time() - self.t0:.0f} s')

    def close(self):
        self.csv_file.close()


def main():
    # keep the context alive on Ctrl+C so a final zero-velocity command can still be sent
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = NameDrawer()
    try:
        node.draw()
        node.spin_for(1.0)                       # let RViz receive the final markers
    except KeyboardInterrupt:
        node.get_logger().info('Interrupted - stopping robot')
    except RuntimeError as e:
        node.get_logger().error(str(e))
    finally:
        node.stop()                              # safe shutdown: zero velocity
        node.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
