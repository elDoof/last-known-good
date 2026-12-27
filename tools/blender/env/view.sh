#!/bin/bash
# Look at and time region sets in Godot. Usage: tools/blender/env/view.sh <folder> regions=junkyard,cooling foes=popup bench=1
# RES sets the window size. Settings and saves are not touched.
cd "$(dirname "$0")/../../.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
mkdir -p "$1"
LKG_SHOT=1 "$GODOT" --path . --windowed --resolution "${RES:-1920x1080}" --audio-driver Dummy --quit-after 20000 \
  res://tools/blender/env/stage_view.tscn -- "$@" 2>&1 | grep -vE "^Godot Engine|^Metal|^$|^OpenGL|^Vulkan"
