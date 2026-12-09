# Assignment 3 – Gazebo World Creation and Sensor Integration

Custom Gazebo world, 2D LiDAR and RGB camera for the Harinath 2WD robot, with keyboard teleoperation.

## Folder contents

| Path | What it is |
|---|---|
| `Source Code/harinath_bot_gazebo/` | ROS 2 package (world, sensor Xacro, launch, teleop config, RViz, test nodes) |
| `Configuration Files/custom_world.sdf` | The custom world |
| `Configuration Files/harinath_bot_sensors.urdf.xacro` | Sensor configuration (LiDAR + camera plugins) |
| `Configuration Files/spawn_robot_world.launch.py` | Robot spawn launch file |
| `Configuration Files/teleop.launch.py`, `teleop_params.yaml` | Teleoperation launch/configuration |
| `Configuration Files/sensors.rviz` | RViz configuration |
| `Configuration Files/ros_gz_bridge_note.md` | Why no bridge is required (Gazebo Classic) |
| `Configuration Files/harinath_bot_sensors_generated.urdf` | Generated URDF |
| `Screenshots/` | Evidence 01–15 |
| `Screen Recordings/Assignment_3_Gazebo_Sensors_Teleoperation.mp4` | Demonstration |
| `Logs/` | Teleop motion log, LiDAR self-hit investigation, headless tests, launch logs, evidence log |
| `Report/Assignment_3_Report.md / .pdf` | Detailed report |

Requires `harinath_bot_description` from Assignment 2.

## How to run

```bash
cd ~/ros2_ws && colcon build --symlink-install && source install/setup.bash

# terminal 1 – world + robot + RViz
ros2 launch harinath_bot_gazebo spawn_robot_world.launch.py

# terminal 2 – keyboard teleop (opens its own window; i , j l k)
ros2 launch harinath_bot_gazebo teleop.launch.py

# checks
ros2 topic hz /scan
ros2 topic hz /camera/image_raw
ros2 run harinath_bot_gazebo sensor_report --ros-args -p duration:=5.0
ros2 run harinath_bot_gazebo motion_logger --ros-args -p log_file:=teleop_test.csv
```

## Topics

| Topic | Type | Source |
|---|---|---|
| `/scan` | sensor_msgs/LaserScan | libgazebo_ros_ray_sensor (frame `lidar_scan_link`) |
| `/camera/image_raw`, `/camera/camera_info` | sensor_msgs/Image, CameraInfo | libgazebo_ros_camera (frame `camera_link_optical`) |
| `/cmd_vel` → `/odom`, `/tf` | Twist → Odometry | libgazebo_ros_diff_drive |

Environment: Ubuntu 22.04.5 · ROS 2 Humble · Gazebo 11.10.2.
