#!/usr/bin/env bash
# Assignment 1: follows the name_drawer log and captures screenshots at fixed drawing stages.
T=$(dirname "$0"); source "$T/common.sh"
LOG=$1
wait_for() { until grep -q "$1" "$LOG" 2>/dev/null; do sleep 1; done; }
wait_for "Letter 4/8: I"
"$T/shot.sh" 1 07_drawing_progress_HAR.png "Mid-run: H, A and R written (red trace in RViz from /odom), robot starting letter I in Gazebo, node log in terminal" "Robot movement" "The robot is physically moving in Gazebo and its real odometry traces the first letters H-A-R"
wait_for "Letter 7/8: T"
"$T/shot.sh" 1 08_drawing_progress_HARINA.png "Mid-run: H-A-R-I-N-A written, robot starting letter T" "Robot movement" "Name trajectory progressing letter by letter with stops between strokes"
wait_for "Finished writing"
sleep 3
"$T/shot.sh" 1 09_final_result_HARINATH.png "Final result: complete HARINATH trace in RViz, robot parked below the word in Gazebo, terminal shows 'Finished writing HARINATH'" "Final result" "The TurtleBot3 traced the full name HARINATH using only Twist commands on /cmd_vel"
echo WATCH_DONE
