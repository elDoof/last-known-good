#!/bin/bash
# Writes docs/CONTENT.md from the game data. Run it after changing anything in data/.
cd "$(dirname "$0")/.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
exec "$GODOT" --headless --path . res://tests/content_reference.tscn
