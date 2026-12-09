#!/usr/bin/env bash
# Usage: rec_stop.sh "description" "stage" "what it proves"
# Stops the running recording cleanly, verifies it decodes, and moves it to Screen Recordings.
set -euo pipefail
source "$(dirname "$0")/common.sh"
PID=$(cat "$REC_TMP/rec.pid"); IFS='|' read -r N NAME < "$REC_TMP/rec.info"
kill -INT "$PID"                       # SIGINT lets ffmpeg write the mp4 index
while kill -0 "$PID" 2>/dev/null; do sleep 0.5; done
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$REC_TMP/$NAME")
# decode the whole file to prove it is playable end to end
ffmpeg -v error -i "$REC_TMP/$NAME" -f null - 2>&1 | head -3
OUT="$(assignment_dir "$N")/Screen Recordings/$NAME"
cp "$REC_TMP/$NAME" "$OUT" && rm -f "$REC_TMP/$NAME" "$REC_TMP/rec.pid" "$REC_TMP/rec.info"
log_evidence "$N" "Screen Recordings/$NAME" "${1:-} (duration ${DUR%.*} s)" "${2:-}" "${3:-}"
echo "saved $OUT duration=${DUR}s size=$(du -h "$OUT" | cut -f1)"
