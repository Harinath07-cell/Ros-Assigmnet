#!/usr/bin/env python3
"""Renders the exported STL files together (in their shared CAD frame) to a PNG.

Usage: render_stl_assembly.py out.png file1.stl[:colour[:label]] ...
"""
import struct
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402


def load(path):
    with open(path, 'rb') as f:
        f.read(80)
        n = struct.unpack('<I', f.read(4))[0]
        dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
        return np.frombuffer(f.read(n * 50), dtype=dt, count=n)


def main():
    out = sys.argv[1]
    fig = plt.figure(figsize=(14, 6.5))
    views = [(25, -135, 'isometric (front-left)'), (90, -90, 'top view (+X right)')]
    for k, (elev, azim, title) in enumerate(views):
        ax = fig.add_subplot(1, 2, k + 1, projection='3d')
        light = np.array([0.4, -0.3, 0.85]) / np.linalg.norm([0.4, -0.3, 0.85])
        for spec in sys.argv[2:]:
            path, colour, label = (spec.split(':') + ['0.7', ''])[:3]
            tri = load(path)
            shade = 0.45 + 0.55 * np.clip(tri['n'] @ light, 0, 1)
            base = np.array(matplotlib.colors.to_rgb(colour))
            faces = Poly3DCollection(tri['v'], linewidths=0)
            faces.set_facecolor(np.clip(base[None, :] * shade[:, None] + 0.08, 0, 1))
            ax.add_collection3d(faces)
            if label and k == 0:
                c = tri['v'].reshape(-1, 3).mean(0)
                ax.text(c[0], c[1], tri['v'][..., 2].max() + 25, label, fontsize=8)
        ax.set_xlim(-220, 200)
        ax.set_ylim(-220, 220)
        ax.set_zlim(0, 300)
        ax.set_box_aspect((420, 440, 300))
        ax.view_init(elev, azim)
        ax.set_xlabel('X [mm]')
        ax.set_ylabel('Y [mm]')
        ax.set_zlabel('Z [mm]')
        ax.set_title(title)
    fig.suptitle('Fusion 360 STL exports rendered together in their shared CAD frame')
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    print('saved', out)


if __name__ == '__main__':
    main()
