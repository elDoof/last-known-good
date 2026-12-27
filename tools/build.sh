#!/bin/bash
# Exports the game. Usage: tools/build.sh [windows] [macos] [linux]     (no argument builds all three)
# Needs the Godot export templates for the same version. Output goes to builds/<platform>/.
set -u
cd "$(dirname "$0")/.." || exit 1
GODOT="${GODOT:-.tools/godot/Godot.app/Contents/MacOS/Godot}"
LOGS=".tools/logs"
mkdir -p "$LOGS" builds
touch builds/.gdignore  # Godot must not import what it has just exported.

target_for() {
	case "$1" in
		windows) echo "LastKnownGood.exe" ;;
		macos) echo "LastKnownGood.app" ;;
		linux) echo "LastKnownGood.x86_64" ;;
		*) return 1 ;;
	esac
}

export_one() {
	local platform="$1" file folder log
	file="$(target_for "$platform")" || { echo "Unknown platform: $platform" >&2; return 1; }
	folder="builds/$platform"
	log="$LOGS/build_$platform.log"
	mkdir -p "$folder"
	"$GODOT" --headless --path . --export-release "$platform" "$folder/$file" > "$log" 2>&1
	local code=$?
	if [ $code -ne 0 ] || [ ! -e "$folder/$file" ]; then
		echo "FAILED $platform (exit $code), see $log" >&2
		grep -E "ERROR|error" "$log" | head -5 >&2
		return 1
	fi
	# Every name starts with LastKnownGood: an update replaces them, and players unpack into folders with other things.
	local licenses="$folder/LastKnownGood-licenses"
	mkdir -p "$licenses"
	cp -R docs/licenses/. "$licenses/"
	rm -f "$licenses"/*.import "$licenses"/*.translation
	cp docs/PLAYING.md "$folder/LastKnownGood-README.md"
	echo "built $folder/$file ($(du -sh "$folder" | cut -f1))"
}

platforms=("$@")
[ ${#platforms[@]} -eq 0 ] && platforms=(windows macos linux)
"$GODOT" --headless --path . --import > "$LOGS/import.log" 2>&1
failed=0
# One after another: the exports share the import cache.
for platform in "${platforms[@]}"; do
	export_one "$platform" || failed=1
done
exit $failed
