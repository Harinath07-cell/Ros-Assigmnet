# Assignment 3 – Gazebo World Creation and Sensor Integration

**Student:** Harinath  **Platform:** ROS 2 Humble · Gazebo 11 · RViz2 · teleop_twist_keyboard
**Date of implementation and test:** 3–4 November 2026

---

## 1. Assignment Title

Gazebo World Creation and Sensor Integration – a custom world, a 2D LiDAR and an RGB camera for the
Harinath 2WD robot, driven with keyboard teleoperation.

## 2. Objective

Build a custom Gazebo world with walls, obstacles and lighting; add simulated LiDAR and camera
sensors to the robot from Assignment 2; spawn the robot in the world; drive it with the keyboard;
and verify the sensor data with ROS 2 command-line tools and in RViz.

## 3. Requirements

| Requirement | How it was met |
|---|---|
| Custom world: ground, walls, obstacles, objects, lighting, SDF | `custom_world.sdf` (Section 6.1, screenshots 01–02, 06) |
| LiDAR and camera on the robot, Gazebo plugins | `harinath_bot_sensors.urdf.xacro` (screenshots 03–04) |
| ROS–Gazebo bridge if required | Not required with Gazebo Classic – plugins publish ROS 2 topics directly (`Configuration Files/ros_gz_bridge_note.md`) |
| Verify `/scan` and camera publication, topics | `ros2 topic list/info/hz/echo`, `sensor_report` (screenshots 07–08) |
| Spawn robot in the world, differential drive | `spawn_robot_world.launch.py`; diff drive from Assignment 2 |
| Keyboard teleoperation installed and configured | `teleop_twist_keyboard` + `teleop.launch.py` + `teleop_params.yaml` |
| Test forward, backward, left, right, stop | Recorded and measured with `motion_logger` (screenshots 09–10, 14) |
| Sensor visualisation in RViz | LaserScan and Image displays (screenshots 06, 11–13) |

## 4. Software and Hardware Used

| Item | Version / detail |
|---|---|
| Host / guest | Windows + Oracle VirtualBox; Ubuntu 22.04.5 LTS, 4 vCPU, 19 GiB RAM, no GPU (VMware SVGA II) |
| ROS 2 | Humble; `gazebo_ros_pkgs`, `teleop_twist_keyboard`, `rviz2`, `xacro`, `robot_state_publisher` |
| Simulator | Gazebo Classic 11.10.2 |
| Robot | Harinath 2WD robot (`harinath_bot_description`, Assignment 2) |
| New package | `harinath_bot_gazebo` (ament_python) |

## 5. Environment Configuration

* Workspace `~/ros2_ws` with `harinath_bot_description` (Assignment 2, unchanged) and the new
  `harinath_bot_gazebo` package.
* The launch file sets `GAZEBO_MODEL_DATABASE_URI=''` and adds Gazebo's local model/resource paths
  (fixes from Assignment 1), and the description package's parent directory so the CAD meshes resolve.
* Teleop runs in its own `gnome-terminal` window because `teleop_twist_keyboard` reads keys from a TTY.

## 6. Implementation Methodology

### 6.1 Custom world (`worlds/custom_world.sdf`)

An 8 m × 6 m room (inner faces at x = ±4 m, y = ±3 m) with walls 0.8 m high so they cross the LiDAR
plane. Two wooden inner walls make the space asymmetric and divide it into a west room and a
south-east bay, which gives SLAM (Assignment 4) distinctive features. Every passage is at least 1 m
wide for the 0.43 m wide robot (needed for Nav2 in Assignment 5).

| Element | Pose / size |
|---|---|
| Ground plane, sun | `model://ground_plane`, `model://sun` |
| Outer walls (grey) | 8.3 × 0.15 × 0.8 m (N/S), 0.15 × 6.0 × 0.8 m (E/W) |
| Inner wall A (wood) | x = −1.2, y = 0.6 … 3.0 m |
| Inner wall B (wood) | y = −0.9, x = 1.6 … 4.0 m |
| Red box | 0.6 × 0.6 × 0.5 m at (−2.6, −1.6), yaw 0.3 |
| Green cylinder | r 0.3, h 0.6 m at (1.8, 1.6) |
| Blue box | 1.0 × 0.5 × 0.4 m at (0.3, −2.2) |
| Yellow cylinder | r 0.25, h 0.7 m at (−2.7, 1.9) |
| Orange box | 0.4 m cube at (3.2, −2.2), yaw 0.6 |
| Lighting | sun + two ceiling point lights at (±2, 0, 2.5); ambient 0.45 |
| Physics | ODE, 1 ms step, 1000 Hz |

![World SDF – walls and lights](../Screenshots/01_custom_world_sdf_walls.png)

*Screenshot 01 – `custom_world.sdf`: point lights, scene, GUI camera, physics and the start of the static `room_walls` model.*

![World SDF – obstacles](../Screenshots/02_custom_world_sdf_obstacles.png)

*Screenshot 02 – the obstacle models with collision and coloured visual geometry.*

### 6.2 Sensors (`urdf/harinath_bot_sensors.urdf.xacro`)

The file includes the Assignment 2 description unchanged and adds sensors on its mounting links.

| | LiDAR | Camera |
|---|---|---|
| Gazebo sensor | `ray` (CPU – works without a GPU) | `camera` |
| Plugin | `libgazebo_ros_ray_sensor.so` | `libgazebo_ros_camera.so` |
| Frame | `lidar_scan_link` (80 mm above `lidar_link`) | `camera_link_optical` (z forward, x right, y down) |
| Topic | `/scan` – `sensor_msgs/LaserScan` | `/camera/image_raw`, `/camera/camera_info` |
| Rate | 10 Hz (simulation time) | 15 Hz (simulation time) |
| Geometry | 360 beams, −180…+180°, 1° step, 0.12–10 m | 640 × 480 RGB, 69° HFOV, clip 0.05–20 m |
| Noise | Gaussian σ = 0.01 m | Gaussian σ = 0.007 |

![LiDAR sensor](../Screenshots/03_lidar_sensor_xacro.png)

*Screenshot 03 – LiDAR sensor block.*

![Camera sensor](../Screenshots/04_camera_sensor_xacro.png)

*Screenshot 04 – camera sensor block.*

### 6.3 Launch, teleoperation and test tools

| File | Purpose |
|---|---|
| `launch/spawn_robot_world.launch.py` | gzserver + gzclient with the custom world, `robot_state_publisher` (sim time), `spawn_entity.py` from `/robot_description`, RViz with `sensors.rviz`; arguments `world gui rviz rviz_config x y yaw` |
| `launch/teleop.launch.py` | Starts `teleop_twist_keyboard` in a separate terminal (`prefix='gnome-terminal --wait --'`) with `teleop_params.yaml`, publishing `/cmd_vel` |
| `config/teleop_params.yaml` | `speed: 0.3` m/s, `turn: 0.8` rad/s (defaults 0.5 / 1.0 are too fast indoors) |
| `rviz/sensors.rviz` | Fixed frame `odom`, top-down view, Grid, RobotModel, LaserScan (`Best Effort` QoS), Image panel |
| `harinath_bot_gazebo/sensor_report.py` | Subscribes to `/scan`, `/camera/image_raw`, `/odom` for N s and prints rate, frame, beam count, nearest return, image size/encoding |
| `harinath_bot_gazebo/motion_logger.py` | Splits `/cmd_vel` into command segments and prints/logs how far the robot actually moved and turned (from `/odom`) in each |

Teleop keys: **i** forward, **,** backward, **j** turn left, **l** turn right, **k** stop.

## 7. Step-by-Step Procedure

1. Created `harinath_bot_gazebo`; wrote the world, sensor Xacro, launch files, teleop config, RViz
   config and the two test nodes.
2. Validated: `gz sdf -k custom_world.sdf`, `check_urdf` of the generated URDF, colcon build
   (screenshot 05).
3. Headless test (no GUI): checked topics and rates, ran a scripted forward/backward/left/right test.
4. Found and fixed the LiDAR self-hit problem (Section 11).
5. Recorded demonstration: launched world + RViz, inspected topics, ran `sensor_report`, started
   `motion_logger` and teleop, and drove the robot with the keyboard keys through all directions,
   then to the green cylinder.

## 8. Important Commands Executed

```bash
colcon build --symlink-install --packages-select harinath_bot_description harinath_bot_gazebo
gz sdf -k src/harinath_bot_gazebo/worlds/custom_world.sdf
xacro src/harinath_bot_gazebo/urdf/harinath_bot_sensors.urdf.xacro > /tmp/a3.urdf && check_urdf /tmp/a3.urdf

ros2 launch harinath_bot_gazebo spawn_robot_world.launch.py        # world + robot + RViz
ros2 launch harinath_bot_gazebo teleop.launch.py                   # keyboard teleop window

ros2 topic list
ros2 topic info /scan ; ros2 topic info /camera/image_raw
ros2 topic hz /scan ; ros2 topic hz /camera/image_raw
ros2 topic echo --once /scan --field header
ros2 topic echo --once /camera/camera_info --field k
ros2 run harinath_bot_gazebo sensor_report --ros-args -p duration:=8.0
ros2 run harinath_bot_gazebo motion_logger --ros-args -p log_file:=teleop_test.csv
```

## 9. Source Code Explanation

* **World** – one static `room_walls` model with a link per wall (each with matching collision and
  visual boxes and Gazebo materials), five static obstacle models, two point lights and a GUI camera
  looking down at the room.
* **Sensor Xacro** – `xacro:include` of the Assignment 2 robot, an optical frame
  (`rpy = −π/2, 0, −π/2`) for the camera, a `lidar_scan_link` fixed 80 mm above `lidar_link`, and two
  `<gazebo reference=…>` blocks with the sensors and plugins. The LiDAR plugin remaps its output to
  `scan` and sets `output_type` to `LaserScan`; the camera plugin's `camera_name` gives the
  `/camera/...` topics.
* **sensor_report.py** – uses `qos_profile_sensor_data` (best effort) to match the plugins, collects
  messages for the given wall-clock time and prints a summary.
* **motion_logger.py** – a new segment starts whenever the commanded (v, ω) changes; at the end of a
  segment the odometry displacement is rotated into the robot frame at the segment start, so
  "forward", "sideways" and "turned" can be read directly.

## 10. Configuration Details

| Item | Value |
|---|---|
| Spawn pose | (0, 0, 0.01), yaw 0 – centre of the room |
| LiDAR scan height | 0.315 m above ground (above every robot part, below the 0.8 m walls; all obstacles ≥ 0.4 m high) |
| RViz LaserScan QoS | Best Effort (matches the Gazebo sensor publisher) |
| Teleop | 0.3 m/s, 0.8 rad/s |
| TF | `odom → base_footprint` (diff drive), robot links (robot_state_publisher), `lidar_link → lidar_scan_link`, `camera_link → camera_link_optical` |
| Bridge | none (see `Configuration Files/ros_gz_bridge_note.md`) |

![Build and validation](../Screenshots/05_build_and_validation.png)

*Screenshot 05 – colcon build, `gz sdf -k` ("Check complete"), `check_urdf` with the new `lidar_scan_link` and `camera_link_optical`, teleop parameters and package executables.*

## 11. Problems Encountered

| # | Problem |
|---|---|
| P1 | The LiDAR saw the robot's own chassis: ~110 of 360 beams (rear and sides) returned 0.14–0.23 m |
| P2 | A `<pose>` offset inside the `<sensor>` element had no effect |
| P3 | The camera did not publish in the first headless test |
| P4 | `gz sdf -k` hung in a terminal opened without the Gazebo environment variables |
| P5 | Teleop key presses sent while the Teleop window was not focused did nothing (first attempt at screenshots 09/10 showed no motion) |
| P6 | Headless scripted test: one `ros2 topic pub` call failed with "context is invalid" |
| P7 | RViz panning with the mouse moved the view off the room |

## 12. Troubleshooting Performed

* **P1** – a helper counted every scan return shorter than 0.5 m with the robot alone in the room.
  Experiments (full table in `Logs/lidar_self_hit_investigation.md`):

  | Configuration | Self-hit beams |
  |---|---|
  | Scan at CAD housing centre (z = 0.235 m, 15 mm above chassis top) | ~110 |
  | Scan frame +40 mm | ~15–18 |
  | +40 mm with box LiDAR collision / sphere wheels / rotated frame | 18 / 23 / ~20 |
  | +40 mm, chassis collision box removed | **0** → the chassis box is the obstacle |
  | **Scan frame +80 mm (z = 0.315 m)** | **0** (final) |

  The CAD cylinder is treated as the LiDAR's base with the scanning head on top, so the chassis
  collision (and the robot's physics) stayed unchanged.
* **P2** – Gazebo merges fixed-joint links into `base_footprint` and dropped the sensor's own pose
  (the generated SDF showed the sensor still at z = 0.235 m). The offset was moved into a real link,
  `lidar_scan_link`, which also gives the scan its own correct TF frame.
* **P3** – the headless test had no `DISPLAY`; the camera sensor needs an OpenGL context even without
  the GUI. With `DISPLAY=:0` the camera published 640 × 480 images.
* **P4** – the evidence terminal helper now exports `GAZEBO_MODEL_DATABASE_URI=` and Gazebo's model
  path; the build screenshot was retaken.
* **P5** – those two screenshots were deleted (not used as evidence) and their log entries removed;
  the window is now activated before each key and motion was confirmed in `/odom` before capturing.
* **P6** – the command after it still ran; the logger showed the remaining segments. The recorded
  demonstration used the real teleop node instead of scripted publishing.
* **P7** – the view was dragged back; visible in the recording around 7:00.

## 13. Testing Methodology

1. Static checks: `gz sdf -k`, `check_urdf`, colcon build.
2. Sensor publication: topic list, types, publisher/subscriber counts, rates, headers,
   `camera_info` intrinsics, beam count, range limits, valid returns.
3. Self-detection test: no return shorter than 0.5 m with the robot alone (after the fix: 0 beams).
4. Teleoperation: each key held as one segment; `motion_logger` measures the actual forward,
   sideways and rotational displacement from `/odom`; after `k` the residual motion must be small.
5. Sensor plausibility: drive towards a known obstacle; the front range must shrink and the camera
   must show it.

## 14. Actual Test Results

![Robot spawned with sensors](../Screenshots/06_world_robot_spawned_sensors.png)

*Screenshot 06 – the robot in the custom world (LiDAR rays visualised in blue in Gazebo); RViz shows the camera image of the wooden inner wall B and the scan outline of the room.*

![Topics](../Screenshots/07_ros_topics_info_rates.png)

*Screenshot 07 – topic list, types and publisher counts, and measured rates.*

![Sensor report](../Screenshots/08_sensor_report_scan_camera.png)

*Screenshot 08 – sensor_report, the scan header frame and the camera intrinsic matrix.*

| Test | Result |
|---|---|
| World check | `gz sdf -k`: Check complete |
| URDF | Parsed; new links `lidar_scan_link`, `camera_link_optical` |
| `/scan` | `sensor_msgs/msg/LaserScan`, frame `lidar_scan_link`, 360 beams, −180…180°, 0.12–10 m, 360/360 valid returns; front range 3.90 m (east wall at x = 4.0 m minus LiDAR offset 0.1 m) |
| `/camera/image_raw` | `sensor_msgs/msg/Image`, 640 × 480 `rgb8`, frame `camera_link_optical`; `camera_info` fx = fy = 465.74 = 320 / tan(34.5°), cx = 320.5, cy = 240.5 |
| Rates (wall clock) | headless: `/scan` 9.4–9.8 Hz, camera 4.0 Hz, `/odom` 47 Hz; with GUI + RViz + recording (RTF 0.4–0.6): `/scan` ≈ 4.6–4.9 Hz, camera ≈ 1.6–1.8 Hz – the configured 10 / 15 Hz are in simulation time |
| Self-hit beams | ~110 → **0** after the fix |

### Keyboard teleoperation (measured by `motion_logger`, `Logs/teleop_motion_log.csv`)

| Key | Command | Duration | Measured motion | Residual after `k` |
|---|---|---|---|---|
| i | FORWARD 0.30 m/s | 30.8 s | **+3.749 m** forward, 0.6 mm sideways, 0.0° | 0.1 mm |
| , | BACKWARD −0.30 m/s | 7.5 s | **−1.311 m** | 11 mm coast, 0° |
| j | LEFT +0.80 rad/s | 18.2 s* | **+82.0°**, 2 mm translation | 1.3° |
| l | RIGHT −0.80 rad/s | 5.5 s | **−129.9°**, 1 mm translation | 1.3° |
| j | LEFT +0.80 rad/s | 7.3 s | **+165.2°** (to face the green cylinder) | 1.0° |
| i | FORWARD | 6.5 s | +1.135 m (to the cylinder, front range 0.24 m) | 12 mm |
| , | BACKWARD | 3.1 s | −0.551 m | 11 mm |

Straight moves stay straight (≤ 6 mm sideways drift over 3.7 m); rotations are in place (≤ 4 mm
translation); `k` stops the robot within ~1 cm / 1.3°. Distances are smaller than v·t of wall-clock
time because the simulation ran at 0.4–0.6 × real time. *The first left turn includes the time the
teleop window waited for focus.

![Forward and stop](../Screenshots/09_teleop_forward_stop.png)

*Screenshot 09 – after `i` and `k`: the robot drove 3.749 m straight to the east wall and stopped; the camera shows the wall.*

![Backward and left turn](../Screenshots/10_teleop_backward_left_turn.png)

*Screenshot 10 – after `,` and `k`, during `j`: BACKWARD −1.311 m and STOP logged; robot turning left.*

![Camera view](../Screenshots/11_camera_view_green_cylinder.png)

*Screenshot 11 – robot turned with the teleop keys to face the green cylinder; the camera image shows the cylinder with the wooden inner wall A behind it on the left.*

![LiDAR in RViz](../Screenshots/12_rviz_lidar_scan_and_camera.png)

*Screenshot 12 – RViz enlarged: the live scan outlines the north-east area (east wall, inner wall B, arc of the green cylinder, inner wall A) and the more distant west walls and obstacles.*

![Obstacle approach](../Screenshots/13_obstacle_approach_lidar_camera.png)

*Screenshot 13 – after driving to the cylinder: front range 0.24 m and the camera image filled by the cylinder.*

![Motion log](../Screenshots/14_teleop_motion_log_all_directions.png)

*Screenshot 14 – complete motion log of the teleoperation session.*

## 15. Final Output

The robot spawns in the custom world, publishes valid LiDAR scans and camera images, shows both in
RViz, and is driven forward, backward, left and right and stopped with the keyboard. All files are
in `Source Code/harinath_bot_gazebo` and `Configuration Files/`.

## 16. Screen Recording Reference

| File | Duration | Content |
|---|---|---|
| `Screen Recordings/Assignment_3_Gazebo_Sensors_Teleoperation.mp4` | 8 min 46 s | World and robot launch; topic list/info/hz; sensor report; teleop in all directions with live LiDAR and camera in RViz; turn to and approach the green cylinder; motion log |

![Recording frames](../Screenshots/15_recording_frame_check.png)

*Screenshot 15 – frames from the recording at 10 %, 50 % and 85 % of its length.*

## 17. Evidence Index

| File | Captured | Stage | Proves |
|---|---|---|---|
| 01_custom_world_sdf_walls.png | 03 Nov 23:52:28 | World | Walls, lights in SDF |
| 02_custom_world_sdf_obstacles.png | 23:52:35 | World | Obstacles in SDF |
| 03_lidar_sensor_xacro.png | 23:56:23 | Sensors | LiDAR + plugin |
| 04_camera_sensor_xacro.png | 23:56:40 | Sensors | Camera + plugin |
| 05_build_and_validation.png | 23:57:49 | Build | Valid world and URDF |
| 06_world_robot_spawned_sensors.png | 23:58:36 | Spawning | Robot in world, sensors live |
| 07_ros_topics_info_rates.png | 23:59:41 | Verification | Topics, types, rates |
| 08_sensor_report_scan_camera.png | 04 Nov 00:00:18 | Verification | Sensor data content |
| 09_teleop_forward_stop.png | 00:02:31 | Teleop | Forward + stop |
| 10_teleop_backward_left_turn.png | 00:03:00 | Teleop | Backward, stop, left |
| 11_camera_view_green_cylinder.png | 00:03:56 | Camera | Camera output |
| 12_rviz_lidar_scan_and_camera.png | 00:05:39 | LiDAR | LiDAR in RViz |
| 13_obstacle_approach_lidar_camera.png | 00:06:12 | Verification | Sensors react to obstacle |
| 14_teleop_motion_log_all_directions.png | 00:06:34 | Teleop | All directions measured |
| Assignment_3_Gazebo_Sensors_Teleoperation.mp4 | 23:58:11 – 00:06:57 | Demonstration | Full demo |
| 15_recording_frame_check.png | 00:07:00 | Verification | Recording playable |

## 18. Notes and Limitations

* The teleop keys were sent to the real `teleop_twist_keyboard` window by the automation tool
  (`xdotool key`), exactly as typed keys; no velocity commands were injected in the recorded run.
* Sensor rates in wall-clock time are lower than configured because the VM simulates at 0.4–0.6 ×
  real time with the Gazebo GUI, RViz and screen recording on 4 CPU cores and no GPU.
* RViz printed "Message Filter dropping message … queue is full" for some scans while the
  simulation clock and TF lagged under load; the scan was still displayed continuously.

## 19. Conclusion

A custom, asymmetric indoor world was created in SDF, and the Assignment 2 robot was given a 2D LiDAR
and an RGB camera through Gazebo Classic plugins that publish standard ROS 2 topics without a bridge.
Systematic testing found that the scan plane at the CAD housing centre intersected the robot's own
chassis collision box; raising the scan frame by 80 mm removed all ~110 self-hits while leaving the
robot model unchanged. Keyboard teleoperation was configured and every direction was verified
quantitatively from odometry. The world, sensors and TF set-up are ready for SLAM in Assignment 4.
