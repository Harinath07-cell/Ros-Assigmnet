#!/usr/bin/env bash
# Installs ROS 2 Humble + Gazebo Classic 11 + all packages needed for Assignments 1-5,
# plus screenshot/recording/report tools. Target: Ubuntu 22.04 (jammy).
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

# 1. Locale (ROS 2 requires UTF-8)
sudo apt-get update
sudo apt-get install -y locales software-properties-common curl gnupg lsb-release
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8

# 2. ROS 2 apt repository (official key + source list)
sudo add-apt-repository -y universe
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" \
  | sudo tee /etc/apt/sources.list.d/ros2.list >/dev/null
sudo apt-get update

# 3. ROS 2 Humble desktop (rclpy, RViz2, TF2, demos) + build tools
sudo apt-get install -y ros-humble-desktop python3-colcon-common-extensions python3-rosdep git

# 4. Gazebo Classic 11 + ROS integration, robot description tools
sudo apt-get install -y ros-humble-gazebo-ros-pkgs ros-humble-xacro \
  ros-humble-robot-state-publisher ros-humble-joint-state-publisher \
  ros-humble-joint-state-publisher-gui ros-humble-teleop-twist-keyboard

# 5. TurtleBot3 (Assignment 1), SLAM Toolbox (Assignment 4), Nav2 (Assignment 5)
sudo apt-get install -y ros-humble-turtlebot3 ros-humble-turtlebot3-simulations \
  ros-humble-slam-toolbox ros-humble-navigation2 ros-humble-nav2-bringup

# 6. Evidence + report tooling and VirtualBox shared-folder utilities
sudo apt-get install -y scrot ffmpeg xdotool wmctrl imagemagick python3-markdown \
  virtualbox-guest-utils

# 7. Free disk space
sudo apt-get clean
echo "INSTALL_COMPLETE"
