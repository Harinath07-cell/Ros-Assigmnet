#!/usr/bin/env python3
"""Assignment 1 - make a turtle robot write HARINATH with its motion.

Every letter is a list of strokes inside a 1 x 2 box. For each segment the
node first ROTATES in place to face the next point, STOPS, then drives
STRAIGHT to it and STOPS again. All motion is sent as geometry_msgs/Twist on
the velocity topic. Pose feedback from /turtle1/pose is used to correct the
heading and distance of each move, so letters stay recognisable.
Between strokes the pen is lifted (turtlesim /turtle1/set_pen) so only the
letters are drawn.
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import SetPen

# Strokes for each letter, in a box 1 wide x 2 tall (origin bottom-left).
LETTERS = {
    'H': [[(0, 0), (0, 2)], [(0, 1), (1, 1)], [(1, 2), (1, 0)]],
    'A': [[(0, 0), (0.5, 2), (1, 0)], [(0.25, 1), (0.75, 1)]],
    'R': [[(0, 0), (0, 2), (0.85, 2), (1, 1.75), (1, 1.25), (0.85, 1), (0, 1), (1, 0)]],
    'I': [[(0, 2), (1, 2)], [(0.5, 2), (0.5, 0)], [(0, 0), (1, 0)]],
    'N': [[(0, 0), (0, 2), (1, 0), (1, 2)]],
    'T': [[(0, 2), (1, 2)], [(0.5, 2), (0.5, 0)]],
}


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


class NameDrawer(Node):
    def __init__(self):
        super().__init__('name_drawer')
        self.declare_parameter('name', 'HARINATH')
        self.declare_parameter('cmd_vel_topic', '/turtle1/cmd_vel')
        self.declare_parameter('linear_speed', 1.5)    # m/s (max)
        self.declare_parameter('angular_speed', 1.5)   # rad/s (max)
        self.declare_parameter('letter_width', 0.85)
        self.declare_parameter('letter_height', 2.2)
        self.declare_parameter('gap', 0.35)

        self.text = self.get_parameter('name').value.upper()
        self.v_max = float(self.get_parameter('linear_speed').value)
        self.w_max = float(self.get_parameter('angular_speed').value)
        self.lw = float(self.get_parameter('letter_width').value)
        self.lh = float(self.get_parameter('letter_height').value)
        self.gap = float(self.get_parameter('gap').value)

        topic = self.get_parameter('cmd_vel_topic').value
        self.cmd_pub = self.create_publisher(Twist, topic, 10)
        self.pose = None
        self.create_subscription(Pose, '/turtle1/pose', self._on_pose, 10)
        self.pen = self.create_client(SetPen, '/turtle1/set_pen')
        self.get_logger().info(f'Writing "{self.text}" by publishing Twist on {topic}')

    # ---------- helpers ----------
    def _on_pose(self, msg):
        self.pose = msg

    def spin_for(self, seconds):
        end = self.get_clock().now().nanoseconds + int(seconds * 1e9)
        while rclpy.ok() and self.get_clock().now().nanoseconds < end:
            rclpy.spin_once(self, timeout_sec=0.01)

    def publish(self, v=0.0, w=0.0):
        msg = Twist()
        msg.linear.x = float(v)
        msg.angular.z = float(w)
        self.cmd_pub.publish(msg)

    def stop(self):
        """Explicit stop command between every movement."""
        for _ in range(3):
            self.publish(0.0, 0.0)
            self.spin_for(0.03)

    def set_pen(self, down):
        if not self.pen.wait_for_service(timeout_sec=2.0):
            self.get_logger().warn('set_pen service not available')
            return
        req = SetPen.Request()
        req.r, req.g, req.b, req.width = 255, 255, 255, 4
        req.off = 0 if down else 1
        fut = self.pen.call_async(req)
        rclpy.spin_until_future_complete(self, fut, timeout_sec=2.0)

    def wait_for_pose(self):
        while rclpy.ok() and self.pose is None:
            rclpy.spin_once(self, timeout_sec=0.1)

    # ---------- primitive motions ----------
    def rotate_to(self, target):
        """Rotate in place (angular.z only) until facing `target` heading."""
        while rclpy.ok():
            err = wrap(target - self.pose.theta)
            if abs(err) < 0.005:
                break
            w = max(-self.w_max, min(self.w_max, 4.0 * err))
            if abs(w) < 0.1:
                w = math.copysign(0.1, err)
            self.publish(0.0, w)
            self.spin_for(0.016)
        self.stop()

    def drive_to(self, x, y):
        """Drive straight (linear.x, small heading correction) to (x, y)."""
        while rclpy.ok():
            dx, dy = x - self.pose.x, y - self.pose.y
            dist = math.hypot(dx, dy)
            # stop once reached, or if we have passed the point
            ahead = dx * math.cos(self.pose.theta) + dy * math.sin(self.pose.theta)
            if dist < 0.01 or ahead < 0:
                break
            v = max(0.15, min(self.v_max, 2.0 * dist))
            w = 3.0 * wrap(math.atan2(dy, dx) - self.pose.theta) if dist > 0.05 else 0.0
            self.publish(v, w)
            self.spin_for(0.016)
        self.stop()

    def go_to(self, x, y):
        dx, dy = x - self.pose.x, y - self.pose.y
        if math.hypot(dx, dy) < 0.01:
            return
        self.rotate_to(math.atan2(dy, dx))
        self.drive_to(x, y)

    # ---------- drawing ----------
    def draw(self):
        self.wait_for_pose()
        n = len(self.text)
        total = n * self.lw + (n - 1) * self.gap
        x0 = (11.09 - total) / 2.0           # centre the word in turtlesim
        y0 = 5.54 - self.lh / 2.0
        for i, ch in enumerate(self.text):
            strokes = LETTERS.get(ch)
            if strokes is None:
                self.get_logger().warn(f'No strokes for "{ch}", skipping')
                continue
            ox = x0 + i * (self.lw + self.gap)
            self.get_logger().info(f'Letter {i + 1}/{n}: {ch}')
            for stroke in strokes:
                pts = [(ox + px * self.lw, y0 + py * self.lh / 2.0) for px, py in stroke]
                self.set_pen(False)          # travel without drawing
                self.go_to(*pts[0])
                self.set_pen(True)           # draw the stroke
                for p in pts[1:]:
                    self.go_to(*p)
        self.set_pen(False)
        self.go_to(5.54, 2.0)                # park below the word
        self.rotate_to(math.pi / 2)
        self.stop()
        self.get_logger().info(f'Finished writing "{self.text}"')


def main():
    rclpy.init()
    node = NameDrawer()
    try:
        node.draw()
    except KeyboardInterrupt:
        node.get_logger().info('Interrupted - stopping robot')
    finally:
        if rclpy.ok():
            node.stop()                      # safe shutdown: zero velocity
            node.destroy_node()
            rclpy.shutdown()


if __name__ == '__main__':
    main()
