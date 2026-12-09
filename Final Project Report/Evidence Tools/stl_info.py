#!/usr/bin/env python3
"""Prints triangle count, bounding box, size, volume and centroid of binary STL files."""
import struct
import sys

import numpy as np


def load(path):
    with open(path, 'rb') as f:
        f.read(80)
        n = struct.unpack('<I', f.read(4))[0]
        dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('attr', '<u2')])
        return np.frombuffer(f.read(n * 50), dtype=dt, count=n)['v'].astype(np.float64)


def info(path):
    v = load(path)
    pts = v.reshape(-1, 3)
    lo, hi = pts.min(0), pts.max(0)
    # signed volume of tetrahedra from origin (valid for closed meshes)
    cross = np.cross(v[:, 1], v[:, 2])
    vol6 = np.einsum('ij,ij->i', v[:, 0], cross)
    vol = vol6.sum() / 6.0
    cen = (vol6[:, None] * (v[:, 0] + v[:, 1] + v[:, 2])).sum(0) / (24.0 * vol) if abs(vol) > 1e-12 else pts.mean(0)
    return len(v), lo, hi, vol, cen


if __name__ == '__main__':
    for p in sys.argv[1:]:
        n, lo, hi, vol, cen = info(p)
        f = lambda a: '(' + ', '.join(f'{x:9.3f}' for x in a) + ')'
        print(f'{p.split("/")[-1]:<22} tris={n:6d}\n  min {f(lo)}\n  max {f(hi)}\n'
              f'  size {f(hi - lo)}\n  centroid {f(cen)}  volume {vol:.1f}')
