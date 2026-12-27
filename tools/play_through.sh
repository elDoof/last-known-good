#!/bin/bash
# Plays runs through the real interface without a window, several seeds at a time, and reports crashes and dead ends.
# Usage: tools/play_through.sh "<seeds>" [key=value ...]      e.g. tools/play_through.sh "1 2 3" char=spool hp=900 reload=0.1
# With WINDOW=1 it opens the game, which is needed for snaps=<prefix>.
cd "$(dirname "$0")/.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
SEEDS="${1:?Give a list of seeds, for example \"1 2 3\"}"
shift
DISPLAY_ARGS=(--headless)
[ -n "${WINDOW:-}" ] && DISPLAY_ARGS=(--windowed --resolution "${RES:-1920x1080}")
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
for seed in $SEEDS; do
  while [ "$(jobs -rp | wc -l)" -ge "${JOBS:-3}" ]; do sleep 0.3; done
  LKG_SHOT=1 nice -n 10 "$GODOT" "${DISPLAY_ARGS[@]}" --path . --audio-driver Dummy --quit-after 60000 res://tests/play_through.tscn -- "seed=$seed" "$@" > "$OUT/$seed.log" 2>&1 &
done
# A script that does not load leaves an empty scene running forever, so look for that instead of waiting for it.
while [ "$(jobs -rp | wc -l)" -gt 0 ]; do
  sleep 0.5
  if grep -q 'Failed to load script "res://tests/play_through.gd"' "$OUT"/*.log; then
    kill $(jobs -rp) 2>/dev/null
  fi
done
wait 2>/dev/null
for seed in $SEEDS; do
  echo "seed $seed: $(grep -E "^(DONE|STUCK|TIME UP|SAVE LOST)" "$OUT/$seed.log" || echo "ENDED EARLY")"
  grep -E "^  (state|windows|can be clicked|presses|note)" "$OUT/$seed.log" | cut -c1-700
done
echo "--- script errors over all seeds"
grep -hA2 "SCRIPT ERROR\|^ERROR\|Parse Error" "$OUT"/*.log | grep -vE "^--|leaked at exit|still in use|core/io/resource|core/object" | sort | uniq -c | sort -rn | cut -c1-220 | head -24
