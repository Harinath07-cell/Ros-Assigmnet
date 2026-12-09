#!/usr/bin/env python3
"""Checks that every STL mesh, placed through the URDF transforms, lands where the CAD put it.

Usage: check_geometry.py robot.urdf meshes_dir
Only translations are used by the visuals of this robot, so the check composes joint and
visual xyz offsets from base_footprint and compares mesh bounding boxes with the CAD ones
(CAD mm / 1000, shifted by the CAD position of base_footprint).
"""
import os
import struct
import sys
import xml.etree.ElementTree as ET

import numpy as np

BASE_FOOTPRINT_IN_CAD = np.array([-0.100, 0.0, 0.0])   # axle midpoint, on the ground


def stl_bbox(path):
    with open(path, 'rb') as f:
        f.read(80)
        n = struct.unpack('<I', f.read(4))[0]
        dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
        v = np.frombuffer(f.read(n * 50), dtype=dt, count=n)['v'].reshape(-1, 3)
    return v.min(0).astype(float), v.max(0).astype(float)


def xyz(el):
    o = el.find('origin')
    if o is None:
        return np.zeros(3)
    if any(abs(float(a)) > 1e-9 for a in o.get('rpy', '0 0 0').split()):
        raise ValueError('rotated visual/joint not supported by this check')
    return np.array([float(a) for a in o.get('xyz', '0 0 0').split()])


def main():
    urdf, mesh_dir = sys.argv[1], sys.argv[2]
    root = ET.parse(urdf).getroot()
    parent = {j.find('child').get('link'): (j.find('parent').get('link'), xyz(j))
              for j in root.findall('joint')}

    def link_pos(name):
        p = np.zeros(3)
        while name in parent:
            name, off = parent[name][0], parent[name][1]
            p += off
        return p

    ok = True
    print(f'{"link":<12} {"mesh":<18} {"URDF bbox min (m)":<28} {"URDF bbox max (m)":<28} err(mm)')
    for link in root.findall('link'):
        vis = link.find('visual')
        if vis is None or vis.find('geometry/mesh') is None:
            continue
        mesh = vis.find('geometry/mesh').get('filename').split('/')[-1]
        lo, hi = stl_bbox(os.path.join(mesh_dir, mesh))
        place = link_pos(link.get('name')) + xyz(vis)
        u_lo, u_hi = lo * 0.001 + place, hi * 0.001 + place
        c_lo, c_hi = lo * 0.001 - BASE_FOOTPRINT_IN_CAD, hi * 0.001 - BASE_FOOTPRINT_IN_CAD
        err = max(np.abs(u_lo - c_lo).max(), np.abs(u_hi - c_hi).max()) * 1000
        ok &= err < 0.5
        f = lambda a: '(' + ', '.join(f'{x:6.3f}' for x in a) + ')'
        print(f'{link.get("name"):<12} {mesh:<18} {f(u_lo):<28} {f(u_hi):<28} {err:.3f}')

    print()
    for name in ('left_wheel', 'right_wheel'):
        p = link_pos(name)
        print(f'{name}: axle centre {p.round(4)}, lowest point z = {p[2] - 0.100:.4f} m')
    c = link_pos('caster_link')
    print(f'caster_link: ball centre {c.round(4)}, lowest point z = {c[2] - 0.040:.4f} m')
    print(f'wheel separation = {link_pos("left_wheel")[1] - link_pos("right_wheel")[1]:.3f} m')
    print('RESULT:', 'PASS - all meshes at their CAD positions' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
