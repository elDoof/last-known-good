#!/bin/bash
# Screenshots of the running game. Usage: tools/shot.sh <fight|screen|cards> <output prefix> [key=value ...]
# RES sets the window size, for example RES=1280x720. Saves go to a scratch profile, never the player's own.
cd "$(dirname "$0")/.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
mkdir -p "$(dirname "$2")"
LKG_SHOT=1 "$GODOT" --path . --windowed --resolution "${RES:-1920x1080}" --audio-driver Dummy --quit-after "${FRAMES:-6000}" \
  res://tests/shot.tscn -- "$@" 2>&1 | grep -vE "^Godot Engine|^Metal|^$|^OpenGL|^Vulkan"
