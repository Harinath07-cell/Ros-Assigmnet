#!/usr/bin/env bash
# Usage: rec_start.sh N filename.mp4
# Starts a full-desktop ffmpeg recording. Recorded to local disk, moved by rec_stop.sh.
set -euo pipefail
source "$(dirname "$0")/common.sh"
N=$1; NAME=$2
SIZE=$(xdpyinfo | awk '/dimensions:/{print $2}')
nohup ffmpeg -y -loglevel error -f x11grab -draw_mouse 1 -framerate 15 -video_size "$SIZE" -i "$DISPLAY" \
  -c:v libx264 -preset ultrafast -crf 28 -pix_fmt yuv420p "$REC_TMP/$NAME" \
  > "$REC_TMP/ffmpeg.log" 2>&1 &
echo $! > "$REC_TMP/rec.pid"
echo "$N|$NAME" > "$REC_TMP/rec.info"
sleep 1; kill -0 "$(cat "$REC_TMP/rec.pid")" && echo "recording $NAME ($SIZE) pid $(cat "$REC_TMP/rec.pid")"
