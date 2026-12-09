# ROS 2 Mobile Robotics Project – Final Consolidated Report

**Student:** Harinath  **Platform:** Ubuntu 22.04.5 (VirtualBox) · ROS 2 Humble · Gazebo 11 · RViz2
**Work period:** 3–4 November 2026  **Submission deadline:** 6 November 2026

---

## 1. Project Overview

Five connected ROS 2 assignments, each implemented, tested and recorded inside an Ubuntu virtual machine:

| # | Assignment | What was built | Headline result |
|---|---|---|---|
| 1 | TurtleBot name drawing | Python node that drives a TurtleBot3 Burger in Gazebo so its path writes **HARINATH** | 17/17 strokes drawn; end-point error 1.1 cm mean on a 6.1 m word |
| 2 | 2WD robot modelling | ROS 2 description of the Harinath robot from the student's own Fusion 360 design and STL exports | All 6 meshes at their CAD positions (0.000 mm); diff drive matched the predicted circle |
| 3 | Gazebo world and sensors | Custom 8 × 6 m world; LiDAR and camera on the robot; keyboard teleop | `/scan` 360/360 valid beams; camera calibrated (fx = 465.74); all teleop directions measured |
| 4 | SLAM mapping | SLAM Toolbox mapping of the custom world, map saved | Every occupied map cell within 7.7 cm of the true geometry (mean 2.7 cm) |
| 5 | AMCL + Nav2 navigation | Localisation on the Assignment 4 map and autonomous navigation | 4/4 goals reached (0.055–0.140 m); AMCL error mean 5.6 cm |

Each assignment builds on the previous one. The robot from Assignment 2 gets sensors in Assignment 3, maps the Assignment 3 world in Assignment 4, and navigates on that map in Assignment 5.

## 2. Objectives

1. Command a mobile robot with `geometry_msgs/Twist` and close the loop on odometry (A1).
2. Turn an existing CAD design into a correct URDF/Xacro robot that works in RViz and Gazebo (A2).
3. Build a simulation environment and integrate simulated sensors, verified with ROS 2 tools (A3).
4. Produce a real occupancy-grid map with SLAM and check it against the true geometry (A4).
5. Localise on that map and navigate autonomously to several goals (A5).
6. For every assignment, keep genuine evidence: screenshots, a screen recording, logs and a detailed report.

## 3. System Architecture

![System architecture](figures/system_architecture.png)

| Layer | Components |
|---|---|
| Simulation | Gazebo 11 world. Plugins: differential drive (`/cmd_vel` → motion, `/odom`, `odom → base_footprint`), ray sensor (`/scan`), camera (`/camera/image_raw`), joint states, `/clock` |
| Robot description | `harinath_bot_description` (Xacro from the Fusion STL meshes) + `harinath_bot_gazebo` sensor Xacro, published by `robot_state_publisher` |
| Motion sources | A1 `name_drawer`, A3 `teleop_twist_keyboard`, A5 Nav2 `velocity_smoother`. All of them publish only `/cmd_vel` |
| Perception / mapping | A4 `slam_toolbox` → `/map` and `map → odom`; `map_saver_cli` → `map.pgm` / `map.yaml` |
| Localisation / navigation | A5 `map_server`, `amcl` (`map → odom`), `planner_server` (NavFn), `controller_server` (DWB), costmaps, `bt_navigator` |
| Visualisation | RViz2 in every assignment |

The TF chain grows across the assignments:

- **A2:** `odom → base_footprint → base_link →` wheels, caster, camera and LiDAR.
- **A3:** adds `camera_link_optical` and `lidar_scan_link`.
- **A4 and A5:** add `map → odom`, published by SLAM Toolbox and AMCL respectively.

## 4. Software and Hardware

| Item | Version / detail |
|---|---|
| Host | Windows PC (Dell), Oracle VirtualBox |
| Guest | Ubuntu 22.04.5 LTS, kernel 6.8, 4 vCPU, 19 GiB RAM, VMware SVGA II graphics (no GPU), Xorg session |
| ROS 2 | Humble: rclpy, robot_state_publisher, xacro, rviz2 11.2.29, teleop_twist_keyboard 2.4.1 |
| Simulator | Gazebo Classic 11.10.2, gazebo_ros_pkgs 3.9.0 |
| SLAM / navigation | slam_toolbox 2.6.10, navigation2 / nav2_amcl 1.1.20, nav2_bringup |
| Robots | TurtleBot3 Burger (turtlebot3_gazebo 2.3.8) for A1; Harinath 2WD robot (own design) for A2–A5 |
| CAD | Fusion 360 design `Harinath-ros.f3d` and 6 STL exports (provided by the student) |
| Evidence tools | scrot 1.7 (screenshots), ffmpeg 4.4.2 x11grab + libx264 (recordings), LibreOffice 7.3 (PDF reports), Python 3.10 + matplotlib (plots) |
| File exchange | VirtualBox shared folder `Downloads` mounted at `/mnt/win_downloads` (vboxsf, in `/etc/fstab`) |

## 5. Environment Setup (Phase 1)

The full Phase 1 log is `../Phase1_Environment_Inspection.md`. At the start the VM had:

- no ROS 2, no Gazebo, no screenshot or recording tools;
- a Wayland desktop that blocked screenshots;
- no shared folder mounted.

Steps taken:

1. Installed ROS 2 Humble desktop, Gazebo 11 / gazebo_ros, TurtleBot3, slam_toolbox, navigation2, teleop and the evidence tools with a logged install script (`setup/01_install_ros2_humble.sh`).
2. Ran the work in an "Ubuntu on Xorg" desktop session (login-screen choice), so that scrot and ffmpeg x11grab can capture the real desktop.
3. Installed the VirtualBox Guest Additions utilities. Mounted the shared folder and verified writing from Ubuntu to Windows (`Master Evidence Index/shared_folder_write_test.txt`) and reading Windows files from Ubuntu (the STL exports).
4. Wrote helper scripts:
   - `shot.sh`: screenshot that rejects blank frames and logs the evidence;
   - `rec_start.sh` / `rec_stop.sh`: recording that is verified by fully decoding it;
   - `term.sh`: visible terminals;
   - `md2pdf.py`: report to PDF with embedded images;
   - `sync_outputs.sh`: mirror to the second Windows folder.

## 6. Assignment-wise Implementation

### 6.1 Assignment 1 – TurtleBot name drawing

- **Package:** `tb3_name_drawer` (ament_python).
- **How it draws:**
  - The name is split into letters, the letters into straight strokes, and every stroke into *rotate – stop – drive – stop* segments.
  - Each segment is closed on `/odom`.
  - Pen-up moves between strokes are logged separately from pen-down strokes.
- **Robustness:** a stall watchdog stops the run if the wheels turn but `/odom` does not change.
- **Result:**
  - "HARINATH" was written in 502 s of simulation: 30.5 m of driving, 17/17 strokes.
  - Stroke end-point error was 1.1 cm mean (1.3 cm max) against the design.
  - The trajectory was re-plotted from the recorded odometry.

![A1 final result](../Screenshots/A1_09_final_result_HARINATH.png)

![A1 trajectory from odometry](../Screenshots/A1_10_trajectory_plot_from_odom.png)

### 6.2 Assignment 2 – 2WD robot modelling

- **Package:** `harinath_bot_description` (ament_cmake).
- **CAD analysis:**
  - Fusion 360 cannot run in Ubuntu, so the six STL exports were analysed directly.
  - They share one millimetre assembly frame, so each mesh is placed with scale 0.001 and a single offset.
  - Two file names did not match their content and were mapped correctly: `Harinath-ros.stl` is the LiDAR, and `left_wheel.stl` sits on the robot's right.
- **Xacro model:**
  - chassis;
  - two continuous wheel joints (separation 0.380 m, diameter 0.200 m);
  - frictionless caster;
  - LiDAR and camera mounts;
  - primitive collision shapes and inertias;
  - Gazebo diff-drive and joint-state plugins.
- **Result:**
  - `check_geometry.py` showed every mesh at its CAD position, error 0.000 mm.
  - The RViz joint sliders matched `tf2_echo` exactly.
  - In Gazebo, a constant-twist drive test ended 1.7 cm from the predicted circle point.

![A2 RViz](../Screenshots/A2_09_rviz_robot_model.png)

![A2 Gazebo](../Screenshots/A2_12_gazebo_robot_spawned.png)

### 6.3 Assignment 3 – Gazebo world and sensors

- **Package:** `harinath_bot_gazebo` (ament_python).
- **World (`custom_world.sdf`):**
  - 8 × 6 m room;
  - inner wall A (x = −1.2) and inner wall B (y = −0.9);
  - red, blue and orange boxes; green and yellow cylinders;
  - sun and two point lights.
- **Sensors (in a separate Xacro that includes the A2 model unchanged):**
  - **2D LiDAR:** 360 samples, 0.12–10 m, 10 Hz, on `/scan`.
  - **RGB camera:** 640×480, 69°, 15 Hz, on `/camera/image_raw`.
  - No ros_gz bridge is needed, because the Gazebo Classic plugins publish ROS 2 topics directly.
- **Teleoperation:** `teleop_twist_keyboard` at 0.3 m/s and 0.8 rad/s.
- **Result:**
  - LiDAR: 360/360 valid beams; the front range of 3.90 m matched the east wall.
  - Camera: fx = 465.74, as configured.
  - Teleop, measured from odometry: forward +3.749 m, backward −1.311 m, left +82° and +165°, right −130°, and stop within about 1 cm / 1.3°.

![A3 world and sensors](../Screenshots/A3_06_world_robot_spawned_sensors.png)

![A3 LiDAR and camera in RViz](../Screenshots/A3_12_rviz_lidar_scan_and_camera.png)

### 6.4 Assignment 4 – SLAM mapping

- **Package:** `harinath_bot_slam` (ament_python).
- **Configuration:**
  - `slam_params.yaml`: online async SLAM Toolbox; frames `map`/`odom`/`base_footprint`; `/scan`; 0.05 m resolution; the sensor's laser range; tuned scan matching and loop closure.
  - `slam_launch.py` reuses the A3 launch file.
- **Exploration:** a 17-waypoint teleop route of 30.7 m covered every area, including the west room behind wall A and the area behind wall B.
- **Map:** saved with `map_saver_cli` (162 × 122 cells).
- **Result:**
  - Every occupied cell lies within 7.7 cm of the true outline from the SDF (mean 2.7 cm), with no spurious obstacles.
  - SLAM's correction to odometry stayed at or below 2.2 cm during the run.

![A4 complete map](../Screenshots/A4_10_mapping_complete_rviz.png)

![A4 map vs world](figures/A4_map_vs_world_overlay.png)

### 6.5 Assignment 5 – AMCL and Nav2

- **Package:** `harinath_bot_navigation` (ament_python).
- **`nav2_params.yaml`:**
  - real polygon footprint around the axle (the chassis reaches 0.26 m forward and 0.10 m back);
  - `base_footprint` as the robot frame;
  - the LiDAR's range;
  - a 2D obstacle layer;
  - goal tolerance 0.15 m / 0.15 rad;
  - behaviour-tree server timeout 100 ms and controller rate 10 Hz, for the CPU-only VM.
- **`navigation_launch.py`:** world + robot + `nav2_bringup` with the A4 map + RViz.
- **Demo:** the robot spawns away from the origin. Its initial pose was set with **2D Pose Estimate**, then four **2D Goal Pose** goals were sent.
- **Result:**
  - All 4 goals SUCCEEDED in 24–31 s of simulation time, finishing 0.055–0.140 m from each goal (Gazebo ground truth).
  - AMCL position error over the run: mean 5.6 cm, max 15.3 cm.

![A5 initial pose and particles](../Screenshots/A5_08_initial_pose_amcl_particles.png)

![A5 path to the west room](../Screenshots/A5_14_goal3_path_to_west_room.png)

![A5 paths](figures/A5_navigation_paths.png)

![A5 summary](../Screenshots/A5_17_navigation_summary.png)

## 7. Technical Workflow

The same workflow was used for every assignment:

1. **Implement** the ROS 2 package in `~/ros2_ws/src` and build it with `colcon build --symlink-install`.
2. **Test headless first** (`gui:=false`) with scripted checks, then a GUI dry run.
3. **Record** the demonstration with ffmpeg from the start of the practical part.
   - Screenshots are taken at the key moments with `shot.sh`, which rejects blank frames and appends to `Logs/evidence_log.csv`.
   - Commands are typed in visible terminals so that they appear in the evidence.
4. **Verify the recording** by decoding it completely, and extract sample frames.
5. **Measure the result** against an independent reference:
   - A1: the letter design;
   - A2: the CAD positions;
   - A3: the world geometry and the configured sensor values;
   - A4: the SDF geometry;
   - A5: Gazebo ground truth.
6. **Write the report** with embedded screenshots, convert it to PDF, write the README and evidence index, and sync the mirror folder. The sync is checked with a recursive `diff`.

## 8. Commands Executed (main ones)

```bash
# build
cd ~/ros2_ws && colcon build --symlink-install && source install/setup.bash

# A1
ros2 launch tb3_name_drawer tb3_sim.launch.py
ros2 launch tb3_name_drawer name_drawer.launch.py
# A2
ros2 launch harinath_bot_description display.launch.py
ros2 launch harinath_bot_description gazebo.launch.py
# A3
ros2 launch harinath_bot_gazebo spawn_robot_world.launch.py
ros2 launch harinath_bot_gazebo teleop.launch.py
ros2 topic hz /scan; ros2 run harinath_bot_gazebo sensor_report
# A4
ros2 launch harinath_bot_slam slam_launch.py
ros2 run nav2_map_server map_saver_cli -f src/harinath_bot_slam/maps/map --ros-args -p use_sim_time:=true
ros2 run harinath_bot_slam check_map_accuracy --ros-args -p map:=src/harinath_bot_slam/maps/map.yaml
# A5
ros2 launch harinath_bot_navigation navigation_launch.py
ros2 lifecycle get /amcl
ros2 run harinath_bot_navigation nav_monitor --ros-args -p use_sim_time:=true

# verification tools used throughout
ros2 topic list/info/echo; ros2 run tf2_tools view_frames; ros2 run tf2_ros tf2_echo; check_urdf
```

## 9. Problems Encountered and Solutions Implemented

| A | Problem | Root cause | Solution |
|---|---|---|---|
| Setup | Screenshots denied, no recording tools | Wayland session; tools missing | "Ubuntu on Xorg" session; installed scrot and ffmpeg |
| Setup | Windows folder not visible in the VM | No shared folder mounted | Guest utilities, vboxsf mount, fstab entry, read/write test |
| A1 | Gazebo hung at start | It tried to reach the online model database | `GAZEBO_MODEL_DATABASE_URI=''` in every launch file |
| A1 | Robot fell through the world | Ground-plane model not found | Added Gazebo's model path; added a stall watchdog to the node |
| A1 | Long coasting at corners | Stock Burger wheel acceleration 1 rad/s² | Model copy with 8 rad/s² |
| A2 | STL names misleading, file name with spaces | Fusion export naming | Mapped meshes by measured geometry; safe mesh names |
| A2 | Wrong window moved by `wmctrl` | Substring title matching | Exact-title window-id matching |
| A3 | About 110 LiDAR beams hit the robot itself | Scan plane only 15 mm above the chassis; Gazebo drops sensor `<pose>` on fixed links | Real `lidar_scan_link` 80 mm higher: 0 self-hits |
| A3 | No camera images headless | The camera sensor needs a display | `DISPLAY=:0` for gzserver |
| A4 | RViz not starting from `slam_launch.py` | Included launch argument leaked into the parent scope | Scoped `GroupAction` |
| A4 | SLAM pose jumped 2.3 m, map distorted | False scan match / loop closure in a symmetric room | Smaller search window, stronger odometry penalties, stricter loop closure |
| A4 | `ros2 topic info` showed 0 publishers | Stale ROS 2 daemon after a CLI crash | `ros2 daemon stop; ros2 daemon start` |
| A5 | Gazebo crashed during a test | Ground truth polled with `gz model -p` once per second | `gazebo_ros_state` world plugin (`/model_states`) |
| A5 | gzserver loaded the Nav2 parameters | Launch argument name `params_file` reached `gzserver.launch.py` | Renamed it to `nav2_params_file` |
| A5 | First CLI goal ignored | `ros2 topic pub --once` exited before it connected | `-w 2`; RViz tools in the demo |
| A5 | 8 recoveries on one goal in the first recording | CPU-bound VM: 20 ms acknowledgement timeout and 20 Hz controller rate | 100 ms timeout, 10 Hz controller; demo re-recorded |
| All | Ubuntu crash dialogs over the windows | Earlier system crash reports (apport) | Moved the reports to `/var/crash_backup_assignments` |
| All | VM stopped twice from the host side | VirtualBox closed or host sleep (journal ends without a shutdown) | Affected runs repeated; no data lost |

## 10. Testing Results

| A | Test | Result |
|---|---|---|
| 1 | Name drawing, odometry | 17/17 strokes; end-point error mean 1.1 cm, max 1.3 cm; 30.53 m driven |
| 2 | Mesh placement vs CAD | 6/6 meshes, 0.000 mm |
| 2 | Joint → TF | Slider −0.758 rad = `tf2_echo` −0.758 rad |
| 2 | Diff-drive circle | Final odometry (−0.221, 0.071) vs predicted (−0.207, 0.062) m |
| 3 | LiDAR | 360/360 valid, 0.12–10 m, front 3.90 m = wall; 0 self-hits |
| 3 | Camera | 640×480 rgb8, fx = 465.74 = 320 / tan(34.5°) |
| 3 | Teleop | Forward +3.749 m, backward −1.311 m, left +82°/+165°, right −130°, stop ≤ 1.3° / 1.2 cm |
| 4 | Map vs world | Occupied → true outline: mean 2.7 cm, 95 % 6.5 cm, max 7.7 cm; walls 100 % covered |
| 4 | SLAM consistency | `map → odom` correction ≤ 2.2 cm / 0.81° over 30.7 m |
| 5 | Navigation | 4/4 goals SUCCEEDED, final true distance 0.055–0.140 m, 24–31 s each |
| 5 | AMCL | Position error mean 5.6 cm (95 % 11.6 cm, max 15.3 cm); yaw mean 0.8° |

## 11. Screen Recording References

| A | File | Duration | Size |
|---|---|---|---|
| 1 | `Assignment 1/Screen Recordings/Assignment_1_TurtleBot_Name_Drawing.mp4` | 11 min 34 s | 9.1 MB |
| 2 | `Assignment 2/Screen Recordings/Assignment_2_Robot_Model_Visualization.mp4` | 6 min 13 s | 11 MB |
| 3 | `Assignment 3/Screen Recordings/Assignment_3_Gazebo_Sensors_Teleoperation.mp4` | 8 min 46 s | 28 MB |
| 4 | `Assignment 4/Screen Recordings/Assignment_4_SLAM_Mapping.mp4` | 13 min 21 s | 52 MB |
| 5 | `Assignment 5/Screen Recordings/Assignment_5_Nav2_Autonomous_Navigation.mp4` | 7 min 53 s | 48 MB |

- **Format:** all recordings are 1280×800, 15 fps, H.264, captured from the real VM desktop.
- **Verification:** each was decoded end to end with ffmpeg.
- **Checksums:** SHA-256 values are in the Master Evidence Index.
- **Archived attempt:** the first A5 recording (6 min 31 s) is kept as `Assignment 5/Logs/first_attempt_cpu_overload/attempt1_recording.mp4`.

## 12. Deliverables Checklist

| # | Required item | Location |
|---|---|---|
| 1 | Python source code | `Assignment 1/Source Code/tb3_name_drawer`, `name_drawer`; Python nodes in the A3–A5 packages |
| 2 | ROS 2 packages | `tb3_name_drawer`, `name_drawer`, `harinath_bot_description`, `harinath_bot_gazebo`, `harinath_bot_slam`, `harinath_bot_navigation` (each assignment's `Source Code/`) |
| 3 | URDF / Xacro | `Assignment 2/URDF/`; sensor Xacro in `Assignment 3/Configuration Files/` |
| 4 | Fusion 360 working copy | `Assignment 2/CAD Model/Harinath-ros.f3d` (byte-identical to the original) |
| 5 | STL meshes | `Assignment 2/STL Meshes/` (6 files) |
| 6 | Gazebo worlds | `Assignment 3/Configuration Files/custom_world.sdf`; A1 `name_drawing.world`; A5 `custom_world_nav.sdf` |
| 7 | Sensor configuration | `Assignment 3/Configuration Files/harinath_bot_sensors.urdf.xacro` |
| 8 | Launch files | In every package; copies in each `Configuration Files/` |
| 9 | SLAM configuration | `Assignment 4/Configuration Files/slam_params.yaml`, `slam_launch.py` |
| 10 | Generated map | `Assignment 4/Maps/map.pgm`, `map.yaml` |
| 11 | Nav2 / AMCL configuration | `Assignment 5/Configuration Files/nav2_params.yaml`, `navigation_launch.py` |
| 12 | Five reports | `Assignment N/Report/Assignment_N_Report.md/.html/.pdf` (17–19 pages each) |
| 13 | Five screenshot folders | 11, 15, 15, 13 and 17 screenshots |
| 14 | Five recording folders | Section 11 |
| 15 | Five README files | `Assignment N/README.md` |
| 16 | Final consolidated report | This document (`Final Project Report/Report/`) |
| 17 | Master evidence index | `Master Evidence Index/Master_Evidence_Index.md` |

The Master Evidence Index re-checks every item above file by file.

## 13. Evidence Integrity

- **Genuine screenshots:** every screenshot was captured from the running VM desktop with scrot at the moment described. Each one was logged automatically with a timestamp, the stage and what it proves. None is edited, generated or staged.
- **Copies in this folder:** the screenshots in `Final Project Report/Screenshots/` are unmodified copies, prefixed with the assignment number.
- **Retakes and moves:** these are documented in the evidence indexes.
  - A3: two teleop screenshots were retaken because the key presses had not reached the window.
  - A5: the first recording was archived rather than deleted.
- **Plots:** they are clearly labelled and generated from the logged data. They are kept apart from the screenshots.
- **Automated input:** in A3 (teleop keys) and A4–A5 (teleop keys, RViz clicks), input was sent with `xdotool` to the real applications so routes and goals could be repeated. All motion still came from the standard ROS 2 tools. Each report states this.

## 14. Final Conclusions

- **The pipeline works end to end** inside a CPU-only VirtualBox VM: odometry-based motion control, a robot model from the student's own CAD design, a simulated environment with LiDAR and camera, SLAM mapping and autonomous navigation.
- **Every stage was checked against an independent reference** rather than only by eye:
  - the drawn letters (1 cm);
  - the mesh placement (0.000 mm);
  - the sensors (configured values and world geometry);
  - the map (7.7 cm worst case);
  - the navigation goals (≤ 0.14 m) and the localisation (5.6 cm mean).
- **Problems were analysed and fixed, not worked around:**
  - LiDAR self-hits;
  - a SLAM false match;
  - a Gazebo crash caused by the evaluation method;
  - CPU-related Nav2 timeouts.
  
  Each problem and its fix is documented with its logs.
- **Main limitation:** everything runs in simulation, with nearly perfect wheel odometry and at about 0.5–0.7× real time. On a real robot the SLAM and AMCL parameters would need re-tuning for wheel slip and sensor noise.
- **Reuse on a real TurtleBot3:** the A1 node uses only `/cmd_vel` and `/odom`, so it would run unchanged.
