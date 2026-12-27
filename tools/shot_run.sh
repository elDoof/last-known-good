#!/bin/bash
# Screenshots of the screens between fights. Usage: tools/shot_run.sh <output prefix> name=map [key=value ...]
# Also: keys=<n> shows the focus after n presses of "down", card=<n> picks a card in the patch window, name=props ids=<a,b> shows desk objects.
cd "$(dirname "$0")/.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
mkdir -p "$(dirname "$1")"
LKG_SHOT=1 "$GODOT" --path . --windowed --resolution "${RES:-1920x1080}" --audio-driver Dummy --quit-after "${FRAMES:-9000}" \
  res://tests/shot_run.tscn -- "$@" 2>&1 | grep -vE "^Godot Engine|^Metal|^$|^OpenGL|^Vulkan|leaked at exit|core/object|still in use|core/io/resource"
