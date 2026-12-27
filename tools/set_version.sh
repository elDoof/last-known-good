#!/bin/bash
# Writes a version into the project and the export presets. Usage: tools/set_version.sh 1.2.0
set -eu
cd "$(dirname "$0")/.."
[[ "${1:-}" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Give a version like 1.2.0" >&2; exit 1; }
sed -i.tmp -E "s|^(config/version=).*|\1\"$1\"|" project.godot
sed -i.tmp -E "s|^(application/(file\|product)_version=).*|\1\"$1.0\"|; s|^(application/(short_)?version=).*|\1\"$1\"|" export_presets.cfg
rm -f project.godot.tmp export_presets.cfg.tmp
grep -hE "^(config|application)/.*version=" project.godot export_presets.cfg
