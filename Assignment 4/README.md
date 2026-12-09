# Assignment 4 – SLAM Mapping with SLAM Toolbox

The Harinath 2WD robot maps the Assignment 3 custom world with SLAM Toolbox while being driven by keyboard teleop. The map is saved as `map.pgm` / `map.yaml`.

## Folder contents

| Path | What it is |
|---|---|
| `Maps/map.pgm`, `Maps/map.yaml` | **The saved SLAM map** (162 × 122 cells, 0.05 m/cell); used by Assignment 5 |
| `Maps/map_preview_4x.png` | The same map enlarged 4× for viewing |
| `Configuration Files/slam_params.yaml` | SLAM Toolbox parameters; changed values are marked |
| `Configuration Files/slam_launch.py` | Launch file: world + robot + slam_toolbox + RViz |
| `Configuration Files/slam.rviz` | RViz layout: Map, LiDAR, robot, TF, odometry path |
| `Configuration Files/reference_mapper_params_online_async.yaml` | SLAM Toolbox's stock file, for comparison |
| `Source Code/harinath_bot_slam/` | ROS 2 package (config, launch, rviz, maps, `map_report`, `map_odom_logger`, `check_map_accuracy`) |
| `Source Code/demo_tools/` | `teleop_drive_to.py` (presses the teleop keys for the exploration route) and `place.sh` (window layout) |
| `Screenshots/` | Evidence 01–13 |
| `Screen Recordings/Assignment_4_SLAM_Mapping.mp4` | Full demonstration, 13 min 21 s |
| `Logs/` | SLAM correction log, drive logs, map accuracy check, TF tree PDF, the SLAM failure investigation, dry runs, launch logs, evidence log |
| `Report/Assignment_4_Report.md / .html / .pdf` | Detailed report |

Requires `harinath_bot_description` (Assignment 2) and `harinath_bot_gazebo` (Assignment 3).

## How to run

```bash
cd ~/ros2_ws && colcon build --symlink-install && source install/setup.bash

# terminal 1 – world, robot, SLAM Toolbox, RViz
ros2 launch harinath_bot_slam slam_launch.py

# terminal 2 – keyboard teleop (i forward, , back, j/l turn, k stop)
ros2 launch harinath_bot_gazebo teleop.launch.py

# optional – SLAM correction log and live map summary
ros2 run harinath_bot_slam map_odom_logger --ros-args -p use_sim_time:=true -p log_file:=slam_tf.csv
ros2 run harinath_bot_slam map_report

# save the map when the whole world is explored
ros2 run nav2_map_server map_saver_cli -f src/harinath_bot_slam/maps/map --ros-args -p use_sim_time:=true

# compare the saved map with the true world geometry
ros2 run harinath_bot_slam check_map_accuracy --ros-args -p map:=src/harinath_bot_slam/maps/map.yaml
```

## Results

- **Map size:** 8.10 × 6.10 m, with 44.0 m² free.
- **Accuracy:** every occupied cell is within 7.7 cm of a true wall or obstacle outline (mean 2.7 cm).
- **SLAM consistency:** the `map → odom` correction stayed at or below 2.2 cm (0.81° in yaw) over 30.7 m of exploration.

Environment: Ubuntu 22.04.5 · ROS 2 Humble · Gazebo 11.10.2 · slam_toolbox (Humble).
