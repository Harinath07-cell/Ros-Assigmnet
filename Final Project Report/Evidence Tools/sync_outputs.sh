#!/usr/bin/env bash
# Mirrors the primary submission folder to the second Windows location.
#   C:\Users\Dell\Downloads\ROS\Robotics_Assignments              (primary)
#   C:\Users\Dell\Downloads\ROS FInal Assignment\All-Assignment    (mirror)
# Additive only: nothing is deleted from the mirror.
set -euo pipefail
SRC="/mnt/win_downloads/ROS/Robotics_Assignments/"
DST="/mnt/win_downloads/ROS FInal Assignment/All-Assignment/"
mountpoint -q /mnt/win_downloads || { echo "Shared folder not mounted"; exit 1; }
# vboxsf has no Unix permissions/ownership, so copy contents + timestamps only
rsync -rt --no-perms --no-owner --no-group --modify-window=2 "$SRC" "$DST"
echo "Synced $(find "$DST" -type f | wc -l) files to $DST"
