# Assignment 2 – 2WD Robot Modelling and Visualization

ROS 2 description of the **Harinath 2WD robot** built from the student's own Fusion 360 design
(`Harinath-ros.f3d`) and its STL exports, visualised in **RViz** and simulated in **Gazebo 11**.

## Folder contents

| Path | What it is |
|---|---|
| `CAD Model/Harinath-ros.f3d` | Working copy of the Fusion 360 design (byte-identical to the original) |
| `CAD Model/Harinath-ros_f3d_embedded_preview.png` | Preview image stored by Fusion inside the .f3d |
| `STL Meshes/*.stl` | Working copies of the 6 STL exports (original names) |
| `STL Meshes/STL_assembly_render.png` | Render of the STLs together in their CAD frame |
| `URDF/harinath_bot.urdf.xacro`, `harinath_bot.gazebo.xacro` | Robot description source |
| `URDF/harinath_bot.urdf` / `harinath_bot_rviz_only.urdf` | Generated plain URDF (with / without Gazebo plugins) |
| `Source Code/harinath_bot_description/` | Complete ament_cmake package (meshes, urdf, launch, rviz, worlds, scripts) |
| `Screenshots/` | Evidence 01–15 |
| `Screen Recordings/Assignment_2_Robot_Model_Visualization.mp4` | Demonstration recording |
| `Logs/` | STL analysis, check_urdf, geometry check, TF tree, launch logs, evidence log |
| `Report/Assignment_2_Report.md / .pdf` | Detailed report |

## STL → URDF mapping

| STL (Fusion name) | URDF link | Note |
|---|---|---|
| `base_link (1).stl` | `base_link` | chassis 302 × 330 × 170 mm |
| `right_wheel.stl` | `left_wheel` | at CAD +Y = robot's left (+X is forward) |
| `left_wheel.stl` | `right_wheel` | at CAD −Y = robot's right |
| `castor_wheel.stl` | `caster_link` | Ø80 mm ball, frictionless in Gazebo |
| `Harinath-ros.stl` | `lidar_link` | Ø100 × 30 mm cylinder on top |
| `camera.stl` | `camera_link` | 30 × 30 × 25 mm at the front |

## How to run

```bash
cp -r "Source Code/harinath_bot_description" ~/ros2_ws/src/
cd ~/ros2_ws && source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select harinath_bot_description
source install/setup.bash

# RViz only, with wheel sliders
ros2 launch harinath_bot_description display.launch.py

# Gazebo + RViz
ros2 launch harinath_bot_description gazebo.launch.py
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.15}, angular: {z: 0.4}}'

# geometry check against the CAD
xacro src/harinath_bot_description/urdf/harinath_bot.urdf.xacro > /tmp/robot.urdf
python3 src/harinath_bot_description/scripts/check_geometry.py /tmp/robot.urdf \
        src/harinath_bot_description/meshes
```

Environment: Ubuntu 22.04.5 · ROS 2 Humble · Gazebo 11.10.2 · Python 3.10.12.
