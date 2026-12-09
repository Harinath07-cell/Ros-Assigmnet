#!/usr/bin/env bash
# Usage: term.sh "Window title" "command" [geometry COLSxROWS+X+Y]
# Opens a visible gnome-terminal on the desktop with ROS 2 sourced, types the command
# into the prompt line so it is visible in screenshots, runs it, and keeps the shell open.
source "$(dirname "$0")/common.sh"
TITLE=$1; CMD=$2; GEOM=${3:-100x24+0+0}
RC=$(mktemp "$REC_TMP/rc.XXXX")
printf '%s\n' "$CMD" > "$RC.cmd"     # shown verbatim, before any $VAR expansion
cat > "$RC" <<EOF
source ~/.bashrc
source /opt/ros/humble/setup.bash
[ -f ~/ros2_ws/install/setup.bash ] && source ~/ros2_ws/install/setup.bash
export TURTLEBOT3_MODEL=burger
export GAZEBO_MODEL_DATABASE_URI=
export GAZEBO_MODEL_PATH=/usr/share/gazebo-11/models
export GAZEBO_MODEL_PATH=\${GAZEBO_MODEL_PATH:-}:/opt/ros/humble/share/turtlebot3_gazebo/models
PS1='\[\e[1;32m\]vboxuser@ubuntu\[\e[0m\]:\[\e[1;34m\]\w\[\e[0m\]\$ '
cd ~/ros2_ws
printf '%s' "\${PS1@P}" | sed 's/\x01\|\x02//g'; cat "$RC.cmd"
history -s "$CMD"
$CMD
EOF
gnome-terminal --title="$TITLE" --geometry="$GEOM" -- bash --rcfile "$RC" -i >/dev/null 2>&1
