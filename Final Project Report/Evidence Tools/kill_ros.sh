#!/usr/bin/env bash
# Stops every ROS 2 / Gazebo / RViz process started for a demo.
# Shell wrappers ("bash -c ...") are skipped so the calling command is never killed.
PATTERN='gzserver|gzclient|rviz2|robot_state_publisher|spawn_entity|name_drawer|turtlesim_node|slam_toolbox|teleop_twist_keyboard|ros2 launch|ros2 run|component_container|map_server|amcl|controller_server|planner_server|bt_navigator|behavior_server|lifecycle_manager|waypoint_follower|velocity_smoother|smoother_server|joint_state_publisher'
targets() {
  for pid in $(pgrep -f "$PATTERN"); do
    [ "$pid" = "$$" ] && continue
    cmd=$(tr '\0' ' ' < /proc/$pid/cmdline 2>/dev/null) || continue
    case "$cmd" in /bin/bash*|bash\ *|*kill_ros.sh*) continue ;; esac
    echo "$pid"
  done
}
P=$(targets); [ -n "$P" ] && kill -INT $P 2>/dev/null
sleep 3
P=$(targets); [ -n "$P" ] && kill -9 $P 2>/dev/null
ros2 daemon stop >/dev/null 2>&1
true
