#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHROME="${CHROME:-google-chrome-stable}"
NAMES=(default github producthunt editorial-paper blueprint-grid neon-plum chalkboard-green pastel-chapter)
IMAGES=()

command -v "$CHROME" >/dev/null || {
  echo "Chrome not found: $CHROME (set CHROME=/path/to/chrome)" >&2
  exit 1
}

python3 "$HERE/build.py"
mkdir -p "$HERE/shots"

for name in "${NAMES[@]}"; do
  IMAGES+=("$HERE/shots/$name.png")
  echo "rendering $name"
  "$CHROME" \
    --headless \
    --no-sandbox \
    --disable-gpu \
    --disable-dev-shm-usage \
    --hide-scrollbars \
    --force-device-scale-factor=1 \
    --run-all-compositor-stages-before-draw \
    --virtual-time-budget=500 \
    --window-size=1920,1080 \
    --screenshot="$HERE/shots/$name.png" \
    "file://$HERE/$name.html" >/dev/null 2>&1
done

if command -v montage >/dev/null; then
  montage \
    "${IMAGES[@]}" \
    -thumbnail 640x360 -tile "2x$(((${#NAMES[@]} + 1) / 2))" -geometry +0+28 \
    -background '#18181b' -fill white -pointsize 18 -set label '%t' \
    "$HERE/shots/contact-sheet.jpg"
fi

echo "Open: $HERE/index.html"
