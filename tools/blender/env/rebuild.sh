#!/bin/bash
# Build region sets and import them into Godot. Usage: tools/blender/env/rebuild.sh [region ...]   (none: all)
# Geometry and export only, so it may use the quick lane of bl.sh.
cd "$(dirname "$0")/../../.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
LOG=.tools/logs/env_build.log
mkdir -p .tools/logs
BL_QUICK=1 tools/blender/bl.sh tools/blender/env/build.py -- "$@" > "$LOG" 2>&1
code=$?
grep -E "^REGION|FAILED|Error:|File .*env/" "$LOG" | cut -c1-260
"$GODOT" --headless --path . --import 2>&1 | grep -E "ERROR.*env/|Parse Error"
exit $code
