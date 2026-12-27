#!/bin/bash
# Runs the headless test suite. Usage: tools/test.sh [filter]
cd "$(dirname "$0")/.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
exec "$GODOT" --headless --path . res://tests/run_tests.tscn -- "$@"
