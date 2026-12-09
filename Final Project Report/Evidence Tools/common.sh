# Shared settings for the evidence helpers. Source this file, do not run it.
export DISPLAY=:0
export XAUTHORITY=/run/user/1000/gdm/Xauthority
export XDG_RUNTIME_DIR=/run/user/1000
export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus
SUBMIT_ROOT="/mnt/win_downloads/ROS/Robotics_Assignments"
REC_TMP="$HOME/.evidence_rec"
mkdir -p "$REC_TMP"

# assignment_dir N  -> Windows-visible folder for assignment N
assignment_dir() { echo "$SUBMIT_ROOT/Assignment $1"; }

# log_evidence N file description stage proves
log_evidence() {
  local log; log="$(assignment_dir "$1")/Logs/evidence_log.csv"
  [ -f "$log" ] || echo "timestamp,file,description,stage,proves" > "$log"
  printf '%s,"%s","%s","%s","%s"\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$2" "$3" "$4" "$5" >> "$log"
}
