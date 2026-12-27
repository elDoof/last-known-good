#!/bin/bash
# Bot runs for every character in parallel, then a summary. Usage: tools/balance.sh [runs per character] [level] [first seed]
cd "$(dirname "$0")/.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
RUNS="${1:-30}"; LEVEL="${2:-0}"; FIRST="${3:-1}"
OUT="$(mktemp -d)"
for c in redline spool mildew solder afterimage rev0; do
  BALANCE_OUT="$OUT/$c.jsonl" nice -n 15 "$GODOT" --headless --path . res://tools/sim/balance.tscn -- "$c" "$FIRST" "$RUNS" "$LEVEL" > "$OUT/$c.log" 2>&1 &
done
wait
grep -h -A2 "SCRIPT ERROR\|^ERROR" "$OUT"/*.log | grep -v "^--" | sort | uniq -c | sort -rn | head -20
python3 -I tools/sim/summary.py "$OUT"/*.jsonl
