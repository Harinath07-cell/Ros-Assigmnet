#!/usr/bin/env bash
# Assignment 3 headless check: sends the same commands as the teleop keys i , j l k
# (speed 0.3 m/s, turn 0.8 rad/s) for 3 s each, with a stop in between.
source /opt/ros/humble/setup.bash
pub() { timeout "$2" ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "$1" >/dev/null; }
STOP='{}'
pub '{linear: {x: 0.3}}' 3;   pub "$STOP" 1.5
pub '{linear: {x: -0.3}}' 3;  pub "$STOP" 1.5
pub '{angular: {z: 0.8}}' 3;  pub "$STOP" 1.5
pub '{angular: {z: -0.8}}' 3; pub "$STOP" 1.5
echo SEQUENCE_DONE
