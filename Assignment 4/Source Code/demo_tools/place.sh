#!/usr/bin/env bash
# Usage: place.sh "Exact window title" X Y W H   - moves/resizes the window with that exact title
source "$(dirname "$0")/common.sh"
W=$(wmctrl -l | awk -v T="$1" '{t=$0; sub(/^[^ ]+ +[^ ]+ +[^ ]+ +/,"",t); if(t==T) print $1}' | head -1)
[ -n "$W" ] || { echo "no window '$1'"; exit 1; }
wmctrl -i -r "$W" -b remove,maximized_vert,maximized_horz
wmctrl -i -r "$W" -e "0,$2,$3,$4,$5"
