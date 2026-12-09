# SLAM failure in dry run 1 and the parameter fix

**Date:** 4 November 2026, 09:48–10:01 IST (before the recorded run)

## What happened

Dry run 1 used `slam_params_v1_first_attempt.yaml` (in this folder): the stock
`mapper_params_online_async.yaml` values, plus sim time, laser range 0.12–10 m and travel thresholds of 0.25.
The robot was driven along the full exploration route with the teleop keys (`dry_run1_default_params_FAILED_drive.txt`).

- For the first 14 waypoints the map looked correct.
- Near the end, the SLAM map became distorted. Walls were doubled and the map frame grew to 8.80 × 8.75 m, even though the room is 8 × 6 m.
- The drive helper's LiDAR safety stop then halted the robot 0.28 m from the orange box, because it was steering by the wrong SLAM pose.

The poses at that moment:

| Source | x (m) | y (m) | yaw (deg) |
|---|---|---|---|
| Gazebo ground truth (`gz model -m harinath_bot -p`) | 3.071 | −1.685 | −97.0 |
| Odometry (`odom → base_footprint`) | 3.071 | −1.685 | −97.0 |
| SLAM (`map → base_footprint`) | 3.264 | **+0.628** | −91.1 |

- **Odometry was exact.** It matched Gazebo's true pose to the millimetre.
- **SLAM was wrong.** Its pose was 2.3 m off along y.
- **No warnings logged.** The slam_toolbox log had no warnings or errors.
- **Cause.** The scan matcher or loop closure accepted a wrong match. That is plausible in a rectangular room where walls look alike. A correlation search of 0.5 m with weak odometry penalties lets the matcher move the robot a long way from the odometry estimate.

## Fix

In `slam_params.yaml`, every change is marked with a comment:

| Parameter | Default | Used | Why |
|---|---|---|---|
| `correlation_search_space_dimension` | 0.5 | 0.3 | The matcher may not jump far from the odometry estimate |
| `distance_variance_penalty` | 0.5 | 0.3 | Stronger penalty for moving away from odometry, which is reliable here |
| `angle_variance_penalty` | 1.0 | 0.5 | Same, for heading |
| `loop_search_maximum_distance` | 3.0 | 2.0 | Fewer candidate loop closures far from the robot |
| `loop_match_minimum_response_coarse` | 0.35 | 0.5 | A loop closure needs a better scan match |
| `loop_match_minimum_response_fine` | 0.45 | 0.6 | Same |

Loop closure is still **enabled**.

## Verification

A new node, `map_odom_logger`, records the `map → odom` transform once per second. That transform is the correction SLAM applies to odometry.

| Run | Samples | Path driven | Max correction | Mean correction | Max yaw correction |
|---|---|---|---|---|---|
| Dry run 2, tuned parameters | 208 | 30.4 m | 2.1 cm | 0.7 cm | 0.61° |
| Recorded run, tuned parameters | 242 | 30.7 m | 2.2 cm | 0.9 cm | 0.81° |

- Both runs completed the full route, including the corner where dry run 1 failed.
- The final map was checked against the world geometry (`map_accuracy_check.txt`). Every occupied cell lies within 7.7 cm of a true outline.
