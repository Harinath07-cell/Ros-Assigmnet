#!/usr/bin/env bash
# Usage: rviz_goal.sh X Y DX DY  - map-frame goal (X,Y) set with the RViz "2D Goal Pose" tool:
# presses g in the RViz view and drags from the goal point in screen direction (DX,DY).
# Screen mapping of navigation.rviz in this layout: px = 375 + 58 x, py = 369 - 58 y.
source "$(dirname "$0")/common.sh"
W=$(wmctrl -l | awk '/RViz$/{print $1}'); wmctrl -i -a "$W"; sleep 0.4
read PX PY < <(python3 -c "print(round(375+58*$1), round(369-58*$2))")
xdotool mousemove 380 590; sleep 0.2; xdotool key g; sleep 0.4
xdotool mousemove "$PX" "$PY" mousedown 1; sleep 0.3
for i in 1 2 3 4 5; do xdotool mousemove $((PX + $3*i/5)) $((PY + $4*i/5)); sleep 0.08; done
sleep 0.3; xdotool mouseup 1
