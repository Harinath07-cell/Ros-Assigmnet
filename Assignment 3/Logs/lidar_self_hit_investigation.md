# LiDAR self-hit investigation (headless Gazebo tests, 3–4 Nov 2026)

Measured with a helper that counts /scan beams shorter than 0.5 m over 5 scans with the robot alone
in the middle of the room (any such return can only be the robot itself).

| Configuration | Self-hit beams |
|---|---|
| Scan at CAD housing centre, z = 0.235 m (15 mm above chassis top) | ~110 (rear 106–180 deg on both sides) |
| `<pose>` z offset inside `<sensor>` | no effect: pose dropped when Gazebo lumps the fixed links |
| Scan frame link +40 mm (z = 0.275 m) | ~15–18 (rear only) |
| +40 mm, scan frame rotated 90 deg | ~20 (moved with the frame -> grazing at shallow angle) |
| +40 mm, LiDAR collision box instead of cylinder | 18 |
| +40 mm, wheel collisions spheres | 23 |
| +40 mm, all robot collisions removed | 0 |
| +40 mm, only chassis collision box removed | 0 -> the chassis box is what is hit |
| **Scan frame link +80 mm (z = 0.315 m)** — final | **0** |

Final design: `lidar_scan_link` 80 mm above `lidar_link` (treated as the scanning head on top of the
CAD housing). The chassis collision box is unchanged, so physics is unaffected.
