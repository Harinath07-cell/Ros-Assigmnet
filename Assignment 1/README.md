# Assignment 1 – TurtleBot Name Drawing (HARINATH)

A Python ROS 2 (rclpy) node drives a **TurtleBot3 Burger** in **Gazebo 11** so that its
path writes the name **HARINATH**. Motion is commanded only through
`geometry_msgs/Twist` on `/cmd_vel`; `/odom` closes the loop.

## Folder contents

| Path | What it is |
|---|---|
| `Source Code/tb3_name_drawer/` | **Main submission** – ROS 2 ament_python package for TurtleBot3 |
| `Source Code/tb3_name_drawer/tb3_name_drawer/name_drawer.py` | The name-drawing node |
| `Source Code/tb3_name_drawer/tb3_name_drawer/plot_trajectory.py` | Plots the recorded odometry CSV |
| `Source Code/tb3_name_drawer/launch/tb3_sim.launch.py` | Gazebo + TurtleBot3 Burger + RViz |
| `Source Code/tb3_name_drawer/launch/name_drawer.launch.py` | Starts the drawing node |
| `Source Code/tb3_name_drawer/rviz/name_drawer.rviz` | Top-down RViz view of the name trace |
| `Source Code/tb3_name_drawer/worlds/name_drawing.world` | Empty world with GUI camera aimed at the word |
| `Source Code/tb3_name_drawer/models/turtlebot3_burger_fastacc/model.sdf` | Burger model copy (wheel acceleration 8 rad/s², LiDAR rays hidden) |
| `Source Code/name_drawer/` | Earlier turtlesim version (kept unchanged, also builds) |
| `Screenshots/` | Evidence screenshots 01–11 |
| `Screen Recordings/Assignment_1_TurtleBot_Name_Drawing.mp4` | Full demonstration recording |
| `Logs/` | Node log, simulation log, trajectory CSV, evidence log, failed-run logs |
| `Report/Assignment_1_Report.md / .pdf` | Detailed report |

## How to run

```bash
# one-time build
mkdir -p ~/ros2_ws/src && cp -r "Source Code/tb3_name_drawer" ~/ros2_ws/src/
cd ~/ros2_ws && source /opt/ros/humble/setup.bash && colcon build --symlink-install
source install/setup.bash

# terminal 1 – Gazebo + TurtleBot3 Burger + RViz
ros2 launch tb3_name_drawer tb3_sim.launch.py

# terminal 2 – write the name
ros2 launch tb3_name_drawer name_drawer.launch.py

# afterwards – plot the recorded trajectory
ros2 run tb3_name_drawer plot_trajectory ~/name_drawer_trajectory.csv trajectory.png
```

Useful parameters (`name_drawer.launch.py`): `name` (default `HARINATH`),
`letter_width` (0.5 m), `letter_height` (1.0 m), `gap` (0.3 m), `linear_speed` (0.20 m/s),
`csv_path`.

On a real TurtleBot3, skip terminal 1, start `turtlebot3_bringup robot.launch.py` and run
terminal 2 unchanged (it only uses `/cmd_vel` and `/odom`).

## Environment

Ubuntu 22.04.5 LTS (VirtualBox guest) · ROS 2 Humble · Gazebo 11.10.2 · Python 3.10.12 ·
TurtleBot3 Burger (simulated).
