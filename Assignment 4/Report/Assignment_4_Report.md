# Assignment 4 – SLAM Mapping with SLAM Toolbox

**Student:** Harinath  **Platform:** ROS 2 Humble · Gazebo 11 · SLAM Toolbox · Nav2 map server · RViz2
**Date of implementation and test:** 4 November 2026

---

## 1. Assignment Title

Simultaneous Localisation and Mapping (SLAM) of the Assignment 3 custom world with SLAM Toolbox.
The Harinath 2WD robot was driven with keyboard teleoperation, and the resulting map was saved as `map.pgm` / `map.yaml`.

## 2. Objective

- Configure SLAM Toolbox for the Harinath robot's frames and 2D LiDAR.
- Launch it together with the custom Gazebo world.
- Explore the whole world with keyboard teleoperation while watching the occupancy-grid map grow live in RViz.
- Save the final map with the Nav2 map saver, then check the map against the true world geometry.

The saved map is the input for Assignment 5 (AMCL + Nav2).

## 3. Requirements

| Requirement | How it was met |
|---|---|
| Install / use SLAM Toolbox | `ros-humble-slam-toolbox` (`async_slam_toolbox_node`) |
| `slam_params.yaml` configured for the robot | `config/slam_params.yaml`: frames, `/scan`, sim time, tuned matching (screenshots 01–02) |
| SLAM launch file | `launch/slam_launch.py` (screenshot 03) |
| Correct TF tree `map → odom → base_footprint → … → lidar` | `view_frames` (screenshot 07, `Logs/tf_frames.pdf`) |
| Explore the environment with teleop, live map in RViz | 3 teleop segments, map growth (screenshots 05, 08–10) |
| Generate and save a real map: `map.pgm`, `map.yaml` | `map_saver_cli` (screenshots 11–12, `Maps/`) |
| Verify map quality | `check_map_accuracy` against `custom_world.sdf` (screenshot 13, Section 14) |
| Screen recording, screenshots, report | `Screen Recordings/Assignment_4_SLAM_Mapping.mp4` (13 min 21 s), 13 screenshots |

## 4. Software and Hardware Used

| Item | Version / detail |
|---|---|
| Host / guest | Windows + Oracle VirtualBox. Ubuntu 22.04.5 LTS guest, 4 vCPU, 19 GiB RAM, no GPU (VMware SVGA II) |
| ROS 2 | Humble: `slam_toolbox`, `nav2_map_server`, `tf2_tools`, `teleop_twist_keyboard`, `rviz2` |
| Simulator | Gazebo Classic 11.10.2, real-time factor about 0.6 with GUI, RViz and screen recording |
| Robot | Harinath 2WD robot with the Assignment 3 LiDAR: 360 samples, 0.12–10 m, 10 Hz, frame `lidar_scan_link` |
| World | `custom_world.sdf` from Assignment 3: 8 × 6 m room, 2 inner walls, 5 obstacles |
| New package | `harinath_bot_slam` (ament_python) |

## 5. Environment Configuration

- The workspace is `~/ros2_ws`. The new package is built with `colcon build --symlink-install --packages-select harinath_bot_slam`.
- The Gazebo environment fixes from Assignments 1–3 are reused through the included `spawn_robot_world.launch.py`. That file sets the empty model database URI, the local model paths and the resource path.
- The ROS 2 CLI daemon was restarted during the demo (`ros2 daemon stop; ros2 daemon start`). After an earlier `ros2` CLI crash it was reporting stale publisher counts (Section 11).

## 6. Implementation Methodology

### 6.1 Package `harinath_bot_slam`

```
harinath_bot_slam/
├── config/slam_params.yaml          SLAM Toolbox parameters
├── launch/slam_launch.py            world + robot + slam_toolbox + RViz
├── rviz/slam.rviz                   Map, LaserScan, RobotModel, TF, Odometry displays, fixed frame map
├── maps/map.pgm, map.yaml           the saved map (used by Assignment 5)
└── harinath_bot_slam/
    ├── map_report.py                summary of the live /map and the map/odom poses
    ├── map_odom_logger.py           logs the map→odom correction once per second to CSV
    └── check_map_accuracy.py        compares a saved map with the true world geometry
```

### 6.2 SLAM parameters (`config/slam_params.yaml`)

The file starts from SLAM Toolbox's `mapper_params_online_async.yaml`. A copy of that file is in `Configuration Files/reference_mapper_params_online_async.yaml`. Every changed value is marked in the file.

| Parameter | Value | Reason |
|---|---|---|
| `use_sim_time` | true | Gazebo `/clock` |
| `odom_frame` / `map_frame` / `base_frame` | `odom` / `map` / `base_footprint` | Frames of the diff-drive plugin and URDF |
| `scan_topic` | `/scan` | Gazebo ray-sensor plugin, frame `lidar_scan_link` |
| `mode` | mapping | Build a new map |
| `resolution` | 0.05 m | 5 cm cells; the 8 × 6 m room is 162 × 122 cells |
| `min_laser_range` / `max_laser_range` | 0.12 / 10.0 m | Match the simulated sensor |
| `map_update_interval` | 2.0 s | Faster map refresh in RViz (default 5 s) |
| `minimum_travel_distance` / `_heading` | 0.25 m / 0.25 rad | More scans added in a small room (default 0.5) |
| `correlation_search_space_dimension` | 0.3 m | See Section 11: prevents the scan matcher jumping far from odometry |
| `distance_variance_penalty` / `angle_variance_penalty` | 0.3 / 0.5 | Trust the accurate wheel odometry more |
| `do_loop_closing` | true | Loop closure stays on |
| `loop_search_maximum_distance` | 2.0 m | Stricter loop closure |
| `loop_match_minimum_response_coarse` / `_fine` | 0.5 / 0.6 | Stricter loop closure |
| `transform_publish_period` | 0.02 s | `map → odom` published at 50 Hz |

![slam_params.yaml part 1](../Screenshots/01_slam_params_frames_topics.png)

![slam_params.yaml part 2](../Screenshots/02_slam_params_matching_loop_closure.png)

### 6.3 Launch file (`launch/slam_launch.py`)

The launch file:

1. Includes the Assignment 3 `spawn_robot_world.launch.py`, which starts the Gazebo server and client, `robot_state_publisher` and the robot spawner. RViz is switched off in that include.
2. Starts `async_slam_toolbox_node` with `slam_params.yaml` and `use_sim_time`.
3. Starts RViz with `slam.rviz`, which uses the fixed frame `map` and shows the Map, LiDAR, Robot, TF and Odometry displays.

The include is wrapped in a scoped `GroupAction`. Without it, the `rviz:=false` passed to the included file overrode this file's own `rviz` argument, and RViz never started (Section 11).

Arguments: `gui` (Gazebo client, default true), `rviz` (default true) and `slam_params_file`.

![slam_launch.py](../Screenshots/03_slam_launch_py.png)

### 6.4 Exploration method

- **Teleop:** the robot was driven with `teleop_twist_keyboard`, using the Assignment 3 `teleop.launch.py` (0.30 m/s, 0.80 rad/s).
- **Key presses:** a small helper, `Source Code/demo_tools/teleop_drive_to.py`, pressed the teleop keys `j`, `l`, `i` and `k` in the visible Teleop window with `xdotool`.
  - It chose each key from the robot's `map → base_footprint` pose so the route could be repeated.
  - It never publishes velocity commands itself. All motion came from the teleop node's keyboard input.
  - It has a LiDAR safety stop: if anything is within 0.30 m in the front ±25° sector, it presses `k` and stops.
- **Route:** 17 waypoints in three segments, about 30.7 m in total. It ends back at the start so the trajectory forms a loop.

| Segment | Waypoints (map frame, m) | Area mapped |
|---|---|---|
| 1 | (2.6,0) → (3.2,1.9) → (2.6,2.5) → (0.4,2.4) | East side, inner wall B top face, green cylinder, north corridor |
| 2 | (−0.4,0.2) → (−2.2,0.1) → (−1.8,2.3) → (−2.0,0.6) → (−3.3,0.3) | Through the gap under inner wall A into the west room, yellow cylinder, west wall |
| 3 | (−1.7,−0.6) → (−1.7,−2.5) → (−0.6,−1.3) → (1.2,−1.4) → (2.4,−1.9) → (3.5,−1.4) → (1.2,−1.4) → (0,0) | Red box, south wall, blue box, area under inner wall B, orange box, back to the start |

Waypoints were chosen to keep at least about 0.1 m between the 0.43 m-wide robot and every obstacle.

## 7. Step-by-Step Procedure

Everything below is in the screen recording.

1. Displayed `slam_params.yaml` and `slam_launch.py` (screenshots 01–03).
2. Built the package and listed its executables (screenshot 04).
3. Launched `ros2 launch harinath_bot_slam slam_launch.py`. Gazebo showed the world; RViz showed the first map from a single scan (screenshot 05).
4. Checked nodes and topics (screenshot 06) and generated the TF tree with `view_frames` (screenshot 07).
5. Started `map_odom_logger` and the teleop window, then drove segment 1 (screenshot 08), segment 2 (screenshot 09) and segment 3 (screenshot 10).
6. Printed the correction summary, ran `map_report` and saved the map with `map_saver_cli` (screenshot 11).
7. Opened the saved `map.pgm` (screenshot 12) and ran `check_map_accuracy` (screenshot 13).

## 8. Important Commands Executed

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select harinath_bot_slam && source install/setup.bash
ros2 launch harinath_bot_slam slam_launch.py               # world + robot + SLAM + RViz

ros2 node list; ros2 topic info /scan; ros2 topic info /map  # checks
ros2 run tf2_tools view_frames                               # TF tree -> frames_*.pdf

ros2 run harinath_bot_slam map_odom_logger --ros-args -p use_sim_time:=true -p log_file:=slam_tf_log.csv
ros2 launch harinath_bot_gazebo teleop.launch.py             # keyboard teleop window

ros2 run harinath_bot_slam map_report
ros2 run nav2_map_server map_saver_cli -f src/harinath_bot_slam/maps/map --ros-args -p use_sim_time:=true
ros2 run harinath_bot_slam check_map_accuracy --ros-args -p map:=src/harinath_bot_slam/maps/map.yaml
```

## 9. Source Code Explanation

- **`map_report.py`:**
  - Subscribes to `/map` with transient-local QoS, which is how SLAM Toolbox latches the map.
  - Prints the size, origin, resolution and the number of free, occupied and unknown cells.
  - Also prints the `map → base_footprint` and `odom → base_footprint` poses from TF.
- **`map_odom_logger.py`:**
  - Once per second (sim time) it writes both robot poses and the `map → odom` transform to a CSV file.
  - In this simulation odometry is very accurate, so `map → odom` is a direct measure of how far SLAM's estimate departs from odometry.
  - A sudden jump would mean a wrong scan match.
- **`check_map_accuracy.py`:**
  - Reads `map.yaml` and `map.pgm`.
  - Converts every occupied pixel (value 0) to map coordinates.
  - Measures the distance from each occupied pixel to the nearest true outline. The outlines are the outer room, inner walls A and B, three boxes (including their rotation) and two cylinders, all with values copied from `custom_world.sdf`.
  - For each outline, also reports the share of its length that has an occupied cell within 10 cm.
- **`teleop_drive_to.py`** (demo tool): see Section 6.4.

## 10. Configuration Details

- **Map files:** `Maps/map.yaml` uses image `map.pgm`, mode trinary, resolution 0.05, origin [−4.06, −3.05, 0], occupied_thresh 0.65, free_thresh 0.25.
- **RViz (`slam.rviz`):**
  - Map display on `/map` with transient-local durability.
  - LaserScan display on `/scan` with Best Effort reliability, matching the Gazebo plugin.
  - Odometry arrows (yellow path), TF frames map/odom/base_footprint, top-down orthographic view.
- **Changes made for the demo:** the RViz Displays panel was closed after screenshot 05 so the map could use the full width.

## 11. Problems Encountered

| # | Problem | Effect |
|---|---|---|
| 1 | RViz did not start from `slam_launch.py` | The included launch file's `rviz:=false` leaked into the parent launch scope |
| 2 | The VM switched to the Ubuntu login screen (GDM greeter on tty1) between runs | Captures were black and Gazebo rendering stalled. The user logged in again; the VM had restarted |
| 3 | **SLAM lost track in dry run 1** with the default matching parameters | Map distorted and the SLAM pose was 2.3 m wrong, while odometry matched the truth exactly |
| 4 | `ros2 topic info … \| head` crashed the ros2 CLI (BrokenPipe) and opened an Ubuntu crash dialog; this is visible in the recording at about 2:00 | Cosmetic. The dialog was closed and the command repeated |
| 5 | After that crash, `ros2 topic info` showed **0 publishers** for `/map` and `/scan` | The ROS 2 daemon's discovery cache was stale |
| 6 | RViz prints a GLSL `indexed_8bit_image` shader link error | Known with software OpenGL in VirtualBox. The map display still renders correctly, as screenshots 05–10 show |

## 12. Troubleshooting Performed

1. **RViz not starting:** wrapped the include in `GroupAction([...])`, which scopes launch configurations, and relaunched. RViz started.
2. **Black captures:** checked `loginctl` and `/sys/class/tty/tty0/active`. The greeter session was active and the desktop session was inactive. I did not force a session switch, because that would bypass the login screen, and asked the user to log in instead. Afterwards I verified that the shared folder, display access and notification settings had survived the restart.
3. **SLAM failure (detailed in `Logs/slam_failure_investigation.md`):**
   - Compared Gazebo ground truth (`gz model -p`), odometry and the SLAM pose. This showed odometry was correct and scan matching or loop closure was at fault.
   - Tightened the correlation search window and the odometry penalties, and made loop-closure acceptance stricter.
   - Added `map_odom_logger` and recorded a rosbag for diagnosis.
   - Dry run 2 then completed the full route with a maximum correction of 2.1 cm.
4. **Broken pipe:** avoided piping `ros2` CLI output into `head`. Closed the crash dialog and moved the crash file to `/var/crash_backup_assignments`.
5. **Stale daemon:** confirmed with `ros2 topic info --no-daemon` (1 publisher each), then ran `ros2 daemon stop; ros2 daemon start` in the visible terminal. Screenshot 06 shows the correct counts.

## 13. Testing Methodology

- **Headless test (no GUI):**
  - `/map` appeared about 4 s after launch.
  - It grew from 3.8 m² to 37.8 m² of free space during a short scripted drive.
  - `map_saver_cli` produced a valid map (`Logs/dry_runs/test_map.*`).
- **GUI dry runs:** run 1 used the default parameters and failed; run 2 used the tuned parameters and passed. Both covered the full route.
- **Recorded run:** fresh launch, the full workflow on screen, and the correction logged throughout.
- **Ground-truth check:** the saved map was compared with the SDF geometry (`check_map_accuracy`), and an overlay figure was drawn (Section 14).

## 14. Actual Test Results

### TF tree

`view_frames` (screenshot 07) shows the chain:

- `map → odom`, from slam_toolbox
- `odom → base_footprint`, from the diff-drive plugin at about 50 Hz
- `base_footprint → base_link`
- `base_link → left_wheel / right_wheel`, from `robot_state_publisher` with joint states
- `base_link → caster_link`, `camera_link → camera_link_optical` and `lidar_link → lidar_scan_link` (static)

![TF tree](../Screenshots/07_tf_tree_map_odom_base.png)

### Topics

- `/scan` (LaserScan): 1 publisher (the LiDAR plugin) and 2 subscribers (slam_toolbox and RViz).
- `/map` (OccupancyGrid) and `/map_metadata`: published by slam_toolbox (screenshot 06).

![Nodes and topics](../Screenshots/06_nodes_and_topics.png)

### Map growth during exploration

![Initial map from the first scan](../Screenshots/05_slam_started_initial_map.png)

![After segment 1](../Screenshots/08_mapping_progress_east_north.png)

![After segment 2](../Screenshots/09_mapping_progress_west_room.png)

![Complete map](../Screenshots/10_mapping_complete_rviz.png)

### SLAM consistency (`Logs/slam_map_odom_correction_log.csv`)

| Measure | Recorded run |
|---|---|
| Samples (1 per sim-second) | 242 (t = 110–351 s) |
| Path driven | 30.7 m |
| `map → odom` correction | max 2.2 cm, mean 0.9 cm |
| Yaw correction | max 0.81° |
| Final pose (back at start) | map (0.058, −0.036, 126.3°), odom (0.064, −0.035, 126.7°) |

![SLAM correction over time](figures/slam_correction_over_time.png)

### Saved map

| Property | Value |
|---|---|
| Files | `Maps/map.pgm` (19 779 bytes), `Maps/map.yaml` |
| Size | 162 × 122 cells = 8.10 × 6.10 m at 0.05 m/cell |
| Origin | (−4.06, −3.05) |
| Cells | 17 611 free (44.03 m²), 1 196 occupied, 957 unknown |

The free area is 44.0 m². Expected free floor area: 48 m² (room) − about 2.2 m² (inner walls and obstacles) ≈ 45.8 m². Most of the difference is cells along wall faces, which are marked occupied, and the unreachable strip behind the blue box.

![Map saver](../Screenshots/11_map_saver_cli_saved.png)

![Saved map](../Screenshots/12_saved_map_pgm_and_map_report.png)

### Accuracy against the world geometry (`Logs/map_accuracy_check.txt`)

| Measure | Result |
|---|---|
| Occupied cell → nearest true outline | mean 2.7 cm, median 2.5 cm, 95th percentile 6.5 cm, max 7.7 cm |
| Occupied cells within 10 cm of a true outline | 100.0 % (no spurious obstacles) |

How much of each true outline the map captured (occupied cell within 10 cm):

| Feature | Covered |
|---|---|
| Outer walls | 100 % |
| Inner wall A | 100 % |
| Inner wall B | 100 % |
| Green cylinder | 100 % |
| Orange box | 90.6 % |
| Red box | 84.1 % |
| Yellow cylinder | 83.9 % |
| Blue box | 73.3 % |

The partly covered obstacles have faces the LiDAR never saw:

- The blue box's south face is 0.55 m from the wall, a gap too narrow for the robot.
- The red box's and yellow cylinder's west sides face the west wall.

![Map vs world](figures/map_vs_world_overlay.png)

![Accuracy check](../Screenshots/13_map_accuracy_vs_world.png)

## 15. Final Output

- **`Maps/map.pgm` and `Maps/map.yaml`:** a real occupancy-grid map of the custom world produced by SLAM Toolbox. Also copied into `harinath_bot_slam/maps/` for Assignment 5.
- **`Maps/map_preview_4x.png`:** the same map enlarged 4× for viewing.

## 16. Screen Recording Reference

- **File:** `Screen Recordings/Assignment_4_SLAM_Mapping.mp4`, 13 min 21 s (801 s), 1280×800, 15 fps, H.264, 52 MB. Recorded 10:03–10:16 IST, 4 Nov 2026.
- **Verification:** it was fully decoded with ffmpeg. Sample frames are in `Logs/recording_frames_contact_sheet.png`.
- **Contents:**

| Time | Section |
|---|---|
| 0:00–1:05 | Configuration files and build |
| 1:05–4:20 | Launch, first map, node/topic checks (including the broken-pipe dialog and daemon restart), TF tree |
| 4:20–10:45 | Teleop exploration in three segments, live map growth |
| 10:45–13:21 | Map saving, saved map and accuracy check |

## 17. Evidence Index

See `Evidence_Index.md` in the assignment folder. It is generated from `Logs/evidence_log.csv`, which the capture scripts wrote as each file was saved.

## 18. Notes and Limitations

- Gazebo ran at a real-time factor of about 0.6, so wall-clock topic rates are lower than the configured sim-time rates. `/scan` is 10 Hz in sim time and about 7 Hz wall-clock.
- Simulated wheel odometry is nearly perfect, which makes this an easier case than a real robot. Even so, the default SLAM parameters failed once (Section 11). The tuning relies on good odometry.
- A few obstacle faces were never seen by the LiDAR (Section 14). They are next to walls and cannot be reached, so they do not matter for navigation.
- Teleop keys were pressed by an automation helper rather than by hand, for a repeatable route. Every motion command still came from `teleop_twist_keyboard`.

## 19. Conclusion

- SLAM Toolbox was configured for the Harinath robot and launched together with the custom world.
- The robot was driven through every area with keyboard teleop, and the map was saved as `map.pgm` / `map.yaml`.
- **Map accuracy:** every occupied cell lies within 7.7 cm of a true wall or obstacle edge (mean 2.7 cm), and all walls are fully mapped.
- **SLAM consistency:** the correction to odometry stayed below 2.2 cm over 30.7 m of driving.
- **Fix found on the way:** a false-match failure with the default parameters was found, analysed against ground truth and fixed.
- The map is ready for AMCL localisation and Nav2 navigation in Assignment 5.
