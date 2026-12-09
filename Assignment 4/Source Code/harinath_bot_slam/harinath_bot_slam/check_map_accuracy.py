#!/usr/bin/env python3
"""Compares a saved SLAM map with the true geometry of custom_world.sdf (Assignment 3).

For every occupied cell the distance to the nearest true wall/obstacle outline is measured, and
for every true outline the share of its length that has an occupied cell within 0.1 m.

Usage: ros2 run harinath_bot_slam check_map_accuracy --ros-args -p map:=/path/map.yaml
"""
import math
import os

import rclpy
import yaml
from PIL import Image

# (name, kind, centre x, centre y, size x / radius, size y, yaw) - copied from custom_world.sdf
ROOM = ('outer walls (inner faces)', 'room', 0.0, 0.0, 8.0, 6.0, 0.0)
SHAPES = [
    ROOM,
    ('inner wall A', 'box', -1.2, 1.8, 0.15, 2.4, 0.0),
    ('inner wall B', 'box', 2.8, -0.9, 2.4, 0.15, 0.0),
    ('red box', 'box', -2.6, -1.6, 0.6, 0.6, 0.3),
    ('green cylinder', 'cyl', 1.8, 1.6, 0.3, 0, 0),
    ('blue box', 'box', 0.3, -2.2, 1.0, 0.5, 0.0),
    ('yellow cylinder', 'cyl', -2.7, 1.9, 0.25, 0, 0),
    ('orange box', 'box', 3.2, -2.2, 0.4, 0.4, 0.6),
]


def boundary_dist(shape, x, y):
    _, kind, cx, cy, a, b, yaw = shape
    dx, dy = x - cx, y - cy
    if kind == 'cyl':
        return abs(math.hypot(dx, dy) - a)
    c, s = math.cos(-yaw), math.sin(-yaw)
    lx, ly = c * dx - s * dy, s * dx + c * dy
    hx, hy = a / 2, b / 2
    ox, oy = abs(lx) - hx, abs(ly) - hy
    if ox > 0 or oy > 0:                       # outside the rectangle
        return math.hypot(max(ox, 0), max(oy, 0))
    return min(-ox, -oy)                       # inside: distance to the nearest edge


def outline_points(shape, step=0.05):
    _, kind, cx, cy, a, b, yaw = shape
    if kind == 'cyl':
        n = max(8, int(2 * math.pi * a / step))
        return [(cx + a * math.cos(2 * math.pi * i / n), cy + a * math.sin(2 * math.pi * i / n))
                for i in range(n)]
    hx, hy = a / 2, b / 2
    corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n):
            lx, ly = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            pts.append((cx + c * lx - s * ly, cy + s * lx + c * ly))
    return pts


def main():
    rclpy.init()
    node = rclpy.create_node('check_map_accuracy')
    node.declare_parameter('map', 'src/harinath_bot_slam/maps/map.yaml')
    path = node.get_parameter('map').value
    meta = yaml.safe_load(open(path))
    img = Image.open(os.path.join(os.path.dirname(path), meta['image']))
    res, (ox, oy, _) = meta['resolution'], meta['origin']
    w, h = img.size
    px = img.load()
    occ = [(ox + (i + 0.5) * res, oy + (h - 1 - j + 0.5) * res)
           for j in range(h) for i in range(w) if px[i, j] == 0]

    d = sorted(min(boundary_dist(s, x, y) for s in SHAPES) for x, y in occ)
    print(f'map {path}: {w} x {h} cells, resolution {res} m, {len(occ)} occupied cells')
    print(f'occupied cell -> nearest true outline: mean {sum(d) / len(d) * 100:.1f} cm, '
          f'median {d[len(d) // 2] * 100:.1f} cm, 95% {d[int(len(d) * 0.95)] * 100:.1f} cm, '
          f'max {d[-1] * 100:.1f} cm')
    print(f'occupied cells within 10 cm of a true outline: '
          f'{100 * sum(v <= 0.10 for v in d) / len(d):.1f} %')
    print('true outline covered by an occupied cell within 10 cm:')
    for s in SHAPES:
        pts = outline_points(s)
        hit = sum(any(abs(x - qx) <= 0.10 and abs(y - qy) <= 0.10 for qx, qy in occ) for x, y in pts)
        print(f'  {s[0]:<26} {100 * hit / len(pts):5.1f} %')
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
