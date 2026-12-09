#!/usr/bin/env bash
# Usage: shot.sh N filename.png "description" "stage" "what it proves"
# Captures the whole Ubuntu desktop into Assignment N/Screenshots and rejects blank frames.
set -euo pipefail
source "$(dirname "$0")/common.sh"
N=$1; NAME=$2; DESC=${3:-}; STAGE=${4:-}; PROVES=${5:-}
OUT="$(assignment_dir "$N")/Screenshots/$NAME"
TMP="$REC_TMP/$NAME"
scrot -o "$TMP"
# a blank/uniform frame has almost no pixel variation
python3 -I - "$TMP" <<'EOF'
import sys
from PIL import Image, ImageStat
sd = ImageStat.Stat(Image.open(sys.argv[1]).convert('L')).stddev[0]
if sd < 5:
    sys.exit(f"Screenshot looks blank (stddev={sd:.1f}), not saved")
print(f"ok stddev={sd:.1f}")
EOF
cp "$TMP" "$OUT" && rm -f "$TMP"
log_evidence "$N" "Screenshots/$NAME" "$DESC" "$STAGE" "$PROVES"
echo "saved $OUT"
