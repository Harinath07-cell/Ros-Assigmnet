# Assignment 1 – TurtleBot Name Drawing Using Python (HARINATH)

**Student:** Harinath  **Platform:** ROS 2 Humble · Gazebo 11 · TurtleBot3 Burger (simulated)
**Date of implementation and test:** 3 November 2026

---

## 1. Assignment Title

TurtleBot Name Drawing Using Python – making a TurtleBot write the name **HARINATH** with its own motion.

## 2. Objective

Develop a Python ROS 2 node (rclpy) that controls a TurtleBot through `geometry_msgs/Twist`
velocity commands so that the path travelled by the robot forms the uppercase letters
**H-A-R-I-N-A-T-H**, and demonstrate it running.

## 3. Requirements

| # | Requirement | How it was met |
|---|---|---|
| 1 | Identify physical robot or simulation | No physical TurtleBot available → TurtleBot3 Burger simulated in Gazebo 11 |
| 2 | Identify robot model | `TURTLEBOT3_MODEL=burger` (screenshot 01) |
| 3–4 | Inspect topics, find velocity topic | `ros2 topic list / info` → `/cmd_vel` (`geometry_msgs/msg/Twist`) (screenshot 06) |
| 5–6 | rclpy node using Twist | `name_drawer.py` publishes `Twist` on `/cmd_vel` |
| 7–9 | Movement sequence per letter, straight moves + rotations | Stroke table per letter; each segment = rotate in place → stop → drive straight → stop |
| 10–11 | Linear/angular velocities and durations | 0.20 m/s and 1.2 rad/s caps with braking profiles; durations come from closed-loop odometry (Section 9) |
| 12 | Stop commands between movements | `stop()` publishes zero Twist for 0.4 s after every rotation and every straight move |
| 13 | Safe shutdown | Ctrl+C keeps the ROS context alive and sends a final zero Twist; stall watchdog aborts safely |
| 14–15 | Test and tune | Dry run → plot → tuning (Section 12); final stroke endpoint error 1.1 cm mean |
| 16 | Demonstrate full name | Recorded 11.6-minute demonstration, screenshots 07–10 |

## 4. Software and Hardware Used

| Item | Version / detail |
|---|---|
| Host | Windows PC running Oracle VirtualBox |
| Guest OS | Ubuntu 22.04.5 LTS (jammy), kernel 6.8.0-138, 4 vCPU, 19 GiB RAM, VMware SVGA II graphics |
| ROS 2 | Humble Hawksbill (`ros-humble-desktop`) |
| Simulator | Gazebo Classic 11.10.2 with `gazebo_ros_pkgs` |
| Robot | TurtleBot3 **Burger** (`ros-humble-turtlebot3`, `ros-humble-turtlebot3-simulations`) |
| Language | Python 3.10.12, rclpy |
| Visualisation | RViz2, matplotlib 3.5.1 |
| Build | colcon (`python3-colcon-common-extensions`) |
| Evidence tools | scrot (screenshots), ffmpeg x11grab + libx264 (recording) on an Xorg session |

## 5. Environment Configuration

1. ROS 2 Humble and all packages were installed from `packages.ros.org` with the script
   `setup/01_install_ros2_humble.sh` (log kept in the Final Project Report folder).
2. The desktop session was switched from Wayland to **Ubuntu on Xorg** because GNOME 42 on Wayland
   refuses programmatic screenshots (`AccessDenied: Screenshot is not allowed`).
3. The Windows folder `C:\Users\Dell\Downloads` is mounted in Ubuntu through a VirtualBox shared
   folder at `/mnt/win_downloads`; all evidence is written there directly.
4. Workspace: `~/ros2_ws` with packages `tb3_name_drawer` (this assignment) and `name_drawer`
   (an earlier turtlesim version, kept unchanged).

![Environment setup](../Screenshots/01_environment_setup.png)

*Screenshot 01 – Ubuntu 22.04.5, `ROS_DISTRO=humble`, Gazebo 11.10.2, Python 3.10.12, TurtleBot3 packages, `TURTLEBOT3_MODEL=burger`, workspace packages.*

## 6. Implementation Methodology

**Letters as strokes.** Each letter is a list of strokes inside a 1 × 2 unit box; a stroke is a
polyline. The box is scaled to 0.5 m × 1.0 m and letters are placed 0.8 m apart (0.5 m + 0.3 m gap),
so the word spans 6.1 m.

| Letter | Strokes (unit box, origin bottom-left) |
|---|---|
| H | (0,0)→(0,2) · (0,1)→(1,1) · (1,2)→(1,0) |
| A | (0,0)→(0.5,2)→(1,0) · (0.25,1)→(0.75,1) |
| R | (0,0)→(0,2)→(0.75,2)→(1,1.75)→(1,1.25)→(0.75,1)→(0,1)→(1,0) |
| I | (0,2)→(1,2) · (0.5,2)→(0.5,0) · (0,0)→(1,0) |
| N | (0,0)→(0,2)→(1,0)→(1,2) |
| T | (0,2)→(1,2) · (0.5,2)→(0.5,0) |

**Motion primitives.** A differential-drive robot can only move forward and turn, so every segment
is executed as: **rotate in place** to face the next point → **stop** → **drive straight** to it →
**stop**. Both primitives are closed-loop on `/odom`.

**Virtual pen.** A TurtleBot has no pen. The node keeps a pen-up/pen-down flag; while the pen is
down, the robot's *measured* odometry positions are appended to a red `LINE_LIST` marker on
`/name_trace`. Moves between strokes (pen up) only appear in the grey full trajectory `/robot_path`.
Every odometry sample is also written to a CSV file, from which the trajectory plot is produced.

```
          ┌──────────────── name_drawer (rclpy) ────────────────┐
/odom ───▶│ pose (x, y, yaw) ─▶ rotate_to / drive_to controllers │──▶ /cmd_vel (Twist) ──▶ Gazebo diff-drive
          │        │                                             │
          │        └─▶ CSV log, /robot_path (Path), /name_trace (Marker) ──▶ RViz
          └──────────────────────────────────────────────────────┘
```

## 7. Step-by-Step Procedure

1. Inspected the environment and installed ROS 2 Humble, Gazebo 11 and TurtleBot3 packages.
2. Created the ament_python package `tb3_name_drawer` in `~/ros2_ws/src`.
3. Wrote `name_drawer.py`, `plot_trajectory.py`, two launch files, an RViz configuration, a world
   file and a copy of the Burger model.
4. Built with `colcon build --symlink-install` (screenshot 04).
5. Ran a headless dry run (no Gazebo GUI), found and fixed two simulator problems (Section 11).
6. Second dry run completed; plotted the trajectory and confirmed every letter was readable.
7. Started the screen recording, launched Gazebo + RViz, inspected the topics, ran the node,
   captured screenshots at fixed stages, plotted the trajectory and stopped the recording.
8. Verified the recording by decoding it fully and extracting frames (screenshot 11).

## 8. Important Commands Executed

```bash
# build
cd ~/ros2_ws && source /opt/ros/humble/setup.bash
colcon build --symlink-install && source install/setup.bash

# terminal 1 – Gazebo + TurtleBot3 Burger + RViz
ros2 launch tb3_name_drawer tb3_sim.launch.py

# topic inspection
ros2 topic list
ros2 topic info /cmd_vel        # geometry_msgs/msg/Twist, 1 subscriber (turtlebot3_diff_drive)
ros2 topic info /odom           # nav_msgs/msg/Odometry, 1 publisher

# terminal 2 – write the name
ros2 launch tb3_name_drawer name_drawer.launch.py csv_path:=/home/vboxuser/a1_demo/trajectory.csv

# plot the recorded odometry
ros2 run tb3_name_drawer plot_trajectory trajectory.csv trajectory_plot.png

# diagnostics used during troubleshooting
gz model -m burger -p           # robot pose inside Gazebo
gz stats                        # real-time factor
ros2 topic echo --once /joint_states
```

![Package build](../Screenshots/04_package_build.png)

*Screenshot 04 – `colcon build --symlink-install` finishes both packages without errors; `ros2 pkg executables` lists `name_drawer` and `plot_trajectory`; the launch, RViz and world files are present.*

## 9. Source Code Explanation

![Source code – letter definitions](../Screenshots/02_source_code_letters.png)

*Screenshot 02 – `name_drawer.py`: module description, imports and the `LETTERS` stroke table.*

![Source code – motion primitives](../Screenshots/03_source_code_motion.png)

*Screenshot 03 – closed-loop rotation with braking profile, `drive_to`, `go_to` and the start of `draw()`.*

| Function | Purpose |
|---|---|
| `_on_odom()` | Stores x, y, yaw from `/odom`; logs the sample to CSV; extends `/robot_path`; while the pen is down extends the red `/name_trace` marker |
| `publish(v, w)` | Publishes one `Twist` (`linear.x = v`, `angular.z = w`) on `/cmd_vel` |
| `stop()` | Publishes zero velocity for 0.4 s – the explicit stop between every movement |
| `rotate_to(θ)` | Pure rotation. Command `w = min(w_max, √(2·α·|e|), 3·|e|)` (min 0.08 rad/s) until heading error `|e|` < 0.015 rad |
| `drive_to(x, y)` | Straight drive. `v = min(v_max, √(2·a·d), 2·d)` (min 0.03 m/s) with a small heading correction (|w| ≤ 0.5 rad/s); ends when distance < 1.5 cm or the point is passed |
| `check_stall()` | Raises an error if motion is commanded but odometry has not changed for 10 s |
| `go_to(x, y)` | `rotate_to` the bearing of the target, then `drive_to` it |
| `draw()` | For each letter and stroke: pen up → `go_to` stroke start → pen down → `go_to` each point. Finally parks below the word |
| `main()` | `rclpy.init(signal_handler_options=NO)` keeps the context alive on Ctrl+C so the `finally` block can still send a zero `Twist` |

The square-root terms are braking profiles: the commanded speed is never higher than the speed from
which the robot can stop in the remaining distance (or angle) at the given deceleration. This is what
keeps the letter corners sharp. The *durations* of the movements are therefore not fixed timers; each
movement lasts until odometry says the target is reached. The demo log shows 50–65 s per letter.

**Parameters** (`name_drawer.launch.py`): `name=HARINATH`, `linear_speed=0.20 m/s` (Burger maximum
0.22 m/s), `angular_speed=1.2 rad/s` (Burger maximum 2.84 rad/s), `linear_accel=0.15 m/s²`,
`angular_accel=1.5 rad/s²`, `letter_width=0.5 m`, `letter_height=1.0 m`, `gap=0.3 m`.

Other files:

| File | Purpose |
|---|---|
| `launch/tb3_sim.launch.py` | Sets Gazebo environment variables, starts `gzserver`/`gzclient` with `worlds/name_drawing.world`, TurtleBot3 `robot_state_publisher`, spawns the Burger model, opens RViz |
| `launch/name_drawer.launch.py` | Starts the node with configurable parameters |
| `rviz/name_drawer.rviz` | Top-down orthographic view on frame `odom` with Grid, RobotModel, Path and Marker displays |
| `worlds/name_drawing.world` | TurtleBot3 empty world with the GUI camera aimed at the 6.1 m × 1 m writing area |
| `models/turtlebot3_burger_fastacc/model.sdf` | Copy of the stock Burger model with two changes (Section 10) |
| `tb3_name_drawer/plot_trajectory.py` | Reads the CSV and draws pen-down samples in red and the full path in grey |

## 10. Configuration Details

| Setting | Value | Reason |
|---|---|---|
| Velocity topic | `/cmd_vel` (`geometry_msgs/Twist`) | TurtleBot3 diff-drive plugin subscription |
| Feedback topic | `/odom` (`nav_msgs/Odometry`, 30 Hz) | Published by the Gazebo diff-drive plugin |
| RViz fixed frame | `odom` | Same frame as the odometry used for drawing |
| `GAZEBO_MODEL_DATABASE_URI` | empty | Prevents the hang on the unreachable online model database |
| `GAZEBO_MODEL_PATH` | `/usr/share/gazebo-11/models` + TurtleBot3 models | Needed so `ground_plane` and `sun` load (Section 11) |
| Burger `max_wheel_acceleration` | **8.0 rad/s²** (stock: 1.0) | Stock value ≈ 0.033 m/s² linear: about 6 s to stop and ~0.6 m of coasting, which rounds off every corner |
| Burger LiDAR `<visualize>` | false | Only hides the blue ray fan in the Gazebo GUI; the sensor still publishes `/scan` |
| Spawn pose | (0, 0, 0.01), yaw 0 | The word is drawn relative to the start pose |

The original files in `/opt/ros/humble/share/turtlebot3_gazebo` were not modified; the changes are in
the package's own copy.

![Simulation launched](../Screenshots/05_simulation_launched.png)

*Screenshot 05 – first launch of `tb3_sim.launch.py`: Gazebo with the Burger (LiDAR rays still visible at this point), RViz with its display list, and the launch terminal reporting odometry on `/odom`.*

![ROS topics](../Screenshots/06_ros_topics_cmd_vel.png)

*Screenshot 06 – topic inspection on the running robot: `/cmd_vel` is `geometry_msgs/msg/Twist` with one subscriber (the diff-drive plugin); `/odom` is `nav_msgs/msg/Odometry` with one publisher.*

## 11. Problems Encountered

| # | Problem | Symptom |
|---|---|---|
| P1 | Gazebo hung at start-up | `spawn_entity`: *Service /spawn_entity unavailable* after 30 s |
| P2 | Robot fell through the world | First full dry run stayed on letter H for 28 min; `/odom` stayed at (0,0,0) while `/joint_states` showed wheels at ±2.9 rad/s |
| P3 | Slow wheel acceleration of stock Burger model | Analysis of `model.sdf`: `max_wheel_acceleration 1.0` would cause long coasting at every corner |
| P4 | Ubuntu crash-report dialogs on screen | `apport` dialogs for gnome-shell/systemd crashes from earlier that morning appeared over the windows |
| P5 | Window layout unsuitable for recording | First take: RViz display panel and Gazebo world panel left only small 3D views |
| P6 | Cleanup command killed its own shell | `pkill -f "ros2 launch"` matched the calling shell's command line |

## 12. Troubleshooting Performed

* **P1** – gzserver tries to download models from the old online database, which no longer responds.
  Fixed by setting `GAZEBO_MODEL_DATABASE_URI=''` in the launch file; the robot then spawned in 6 s.
* **P2** – `gz model -m burger -p` returned **z = −9 962 660 m**: the robot was falling freely.
  `gz model -m ground_plane -p` → *Unable to get info on model[ground_plane]*. With the database disabled
  there is no fallback, and `GAZEBO_MODEL_PATH` did not contain `/usr/share/gazebo-11/models`.
  Fixed by appending that path (and `GAZEBO_RESOURCE_PATH=/usr/share/gazebo-11`) in the launch file.
  Afterwards the robot rests at z = 0.0085 m. A **stall watchdog** was added to the node so the same
  failure now stops the robot and exits with an error after 10 s instead of waiting forever.
  Logs of the failed run are kept in `Logs/failed_run1_robot_fell_through_ground/`.
* **P3** – the model was copied into the package and the limit raised to 8 rad/s² (≈ 0.26 m/s²);
  the node additionally uses braking profiles (0.15 m/s², 1.5 rad/s²) that stay within it.
* **P4** – the six crash files were *moved* (not deleted) from `/var/crash` to
  `/var/crash_backup_assignments`, and GNOME notification banners were turned off for the recording.
* **P5** – the first take was discarded before the demonstration started (screenshot 05 is from it).
  LiDAR rays hidden in the model copy, RViz display panel closed, Gazebo world panel collapsed, and the
  Gazebo GUI camera moved to (3.05, −5.2, 5.5) so the whole word area is visible.
* **P6** – `tools/kill_ros.sh` now skips shell wrapper processes.

## 13. Testing Methodology

1. **Build test** – `colcon build` must finish without errors for both packages (screenshot 04).
2. **Interface test** – the topics, message types and publisher/subscriber counts of `/cmd_vel` and
   `/odom` were checked with `ros2 topic info` on the running robot (screenshot 06).
3. **Headless dry run** – complete run without the Gazebo GUI; trajectory CSV plotted and inspected
   (`Logs/dry_run_success/`: 8 983 samples, 357 s, all letters readable).
4. **Recorded demonstration** – full run with Gazebo GUI, RViz and screen recording.
5. **Quantitative check** – from the demonstration CSV: number of strokes, distance between each
   stroke's actual start/end point and its nominal point, bounding box of the pen-down samples.
6. **Recording check** – full decode with `ffmpeg -f null`, frames extracted at 60 s, 330 s and 640 s.

## 14. Actual Test Results

| Test | Result |
|---|---|
| colcon build | 2 packages finished, 0 errors |
| `/cmd_vel` | `geometry_msgs/msg/Twist`, subscribed by `turtlebot3_diff_drive` |
| Dry run (headless) | HARINATH completed in 357 s, 8 983 odometry samples |
| Demonstration run | `Finished writing "HARINATH" in 502 s`, node exited cleanly |
| Odometry samples (demo) | 8 661 |
| Total path driven | 30.53 m (19.05 m pen down, 11.48 m travel) |
| Strokes drawn | 17 of 17 |
| Stroke end-point error vs. design | **mean 1.1 cm, max 1.3 cm** |
| Pen-down extent | x −0.004 … 6.103 m, y −0.002 … 1.001 m (design: x 0 … 6.1 m, y 0 … 1.0 m) |
| Gazebo real-time factor | 0.5 – 0.7 (software rendering in VirtualBox + recording) |
| Recording | H.264, 1280×800, 15 fps, 694 s, 9.2 MB, decodes without errors |

The demo took longer in wall-clock time than the headless dry run (502 s vs 357 s) because the
Gazebo GUI, RViz and ffmpeg share the 4 virtual CPUs and the simulation ran at 0.5–0.7× real time.

### Drawing progress

![Progress HAR](../Screenshots/07_drawing_progress_HAR.png)

*Screenshot 07 – captured automatically when the node logged "Letter 4/8: I": H, A, R are written in RViz; the robot is moving in Gazebo.*

![Progress HARINA](../Screenshots/08_drawing_progress_HARINA.png)

*Screenshot 08 – captured when the node logged "Letter 7/8: T": H-A-R-I-N-A written.*

## 15. Final Output

![Final result HARINATH](../Screenshots/09_final_result_HARINATH.png)

*Screenshot 09 – final result: the complete name HARINATH in RViz (red = pen down, grey = travel), the robot parked below the word in Gazebo, and the node terminal reporting `Finished writing "HARINATH" in 502 s` and a clean exit.*

![Trajectory plot](../Screenshots/10_trajectory_plot_from_odom.png)

*Screenshot 10 – trajectory plot produced by `plot_trajectory.py` from the 8 661 recorded `/odom` samples of the demonstration run.*

## 16. Screen Recording Reference

| File | Duration | Content |
|---|---|---|
| `Screen Recordings/Assignment_1_TurtleBot_Name_Drawing.mp4` | 11 min 34 s | Simulation launch, window set-up, topic inspection, complete HARINATH run with live RViz trace, final trajectory plot |

![Recording frame check](../Screenshots/11_recording_frame_check.png)

*Screenshot 11 – three frames extracted from the recording at 60 s, 330 s and 640 s, confirming that it contains the demonstration from start to finish.*

## 17. Evidence Index

| File | Captured | Stage | Proves |
|---|---|---|---|
| 01_environment_setup.png | 22:35:24 | Initial setup | Environment and robot model |
| 02_source_code_letters.png | 22:35:41 | Implementation | Node and letter definitions exist |
| 03_source_code_motion.png | 22:36:09 | Implementation | Straight/rotate primitives with stops |
| 04_package_build.png | 22:37:51 | Build | colcon build succeeds |
| 05_simulation_launched.png | 22:38:55 | Robot setup | Burger spawns, publishes `/odom` |
| 06_ros_topics_cmd_vel.png | 22:41:55 | Robot setup | `/cmd_vel` and `/odom` identified |
| 07_drawing_progress_HAR.png | 22:44:57 | Robot movement | Robot moving, HAR written |
| 08_drawing_progress_HARINA.png | 22:47:53 | Robot movement | HARINA written |
| 09_final_result_HARINATH.png | 22:50:25 | Final result | Full name written |
| 10_trajectory_plot_from_odom.png | 22:52:11 | Final result | Name backed by real odometry |
| Assignment_1_TurtleBot_Name_Drawing.mp4 | 22:40:43 – 22:52:31 | Demonstration | Complete practical demonstration |
| 11_recording_frame_check.png | 22:53:01 | Verification | Recording is playable and correct |

All times are on 3 November 2026 (IST); the machine-written log is `Logs/evidence_log.csv`.

## 18. Supplementary: turtlesim Version

The folder `Source Code/name_drawer` contains an earlier implementation of the same task for
**turtlesim** (pen colour set with `/turtle1/set_pen`, feedback from `/turtle1/pose`). It was found in
the submission folder at the start of this work, kept unchanged, and builds successfully in the same
workspace (screenshot 04). It was **not** re-demonstrated as part of this assignment; the assignment
requirement ("TurtleBot") is met by `tb3_name_drawer`.

## 19. Conclusion

A Python rclpy node was developed that writes **HARINATH** with a simulated TurtleBot3 Burger using
only `geometry_msgs/Twist` commands on `/cmd_vel`. Splitting every letter into strokes, and every
stroke into rotate-stop-drive-stop segments closed on `/odom`, produced clearly readable letters: all
17 strokes were drawn with an end-point error of about 1 cm on a 6.1 m wide word. Two simulator
configuration problems (an online model database hang and a missing ground plane) were diagnosed with
Gazebo's own tools and fixed in the launch file, and a stall watchdog was added so that the same kind of
fault is now caught automatically. The complete run is documented with eleven screenshots, the
odometry data and an 11.6-minute screen recording.
