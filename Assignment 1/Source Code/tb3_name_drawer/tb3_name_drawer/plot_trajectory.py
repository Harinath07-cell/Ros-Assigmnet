#!/usr/bin/env python3
"""Plots the odometry CSV written by name_drawer: pen-down samples in red, travel in grey."""
import argparse
import csv

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('csv_path')
    ap.add_argument('png_path')
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv_path)))
    fig, ax = plt.subplots(figsize=(14, 4.5))
    ax.plot([float(r['x']) for r in rows], [float(r['y']) for r in rows],
            color='0.75', lw=1, label='full trajectory (pen up + down)')
    # split pen-down samples into separate strokes so travel moves are not joined
    seg_x, seg_y, first = [], [], True
    for r in rows + [{'pen_down': '0', 'x': '0', 'y': '0'}]:
        if r['pen_down'] == '1':
            seg_x.append(float(r['x']))
            seg_y.append(float(r['y']))
        elif seg_x:
            ax.plot(seg_x, seg_y, color='red', lw=3, label='pen down (name)' if first else None)
            seg_x, seg_y, first = [], [], False
    ax.set_aspect('equal')
    ax.set_xlabel('x [m] (odom)')
    ax.set_ylabel('y [m] (odom)')
    ax.set_title(f'TurtleBot3 odometry trajectory - {len(rows)} samples from /odom')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right')
    fig.tight_layout()
    fig.savefig(a.png_path, dpi=120)
    print(f'saved {a.png_path}')


if __name__ == '__main__':
    main()
