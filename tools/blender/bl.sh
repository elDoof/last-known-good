#!/bin/bash
# Runs Blender in the background, but never more than SLOTS copies at once across all shells.
# Usage: tools/blender/bl.sh tools/blender/build.py -- popup --draft --preview --out DIR
# BL_QUICK=1 takes a lane of its own, for jobs that only build and export geometry. Never use it for anything that renders.
# A slot is a folder holding the owner's process id. A slot whose owner has gone is taken over.
set -u

SLOTS="${BL_SLOTS:-3}"
THREADS="${BL_THREADS:-3}"
LANE="blender"
if [ -n "${BL_QUICK:-}" ]; then
	LANE="quick"
	SLOTS=1
	THREADS=2
fi
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
LOCKS="$ROOT/.tools/locks"
slot=""

release() {
	if [ -n "$slot" ]; then
		rm -f "$slot/pid"
		rmdir "$slot" 2>/dev/null
		slot=""
	fi
}

take_slot() {
	local n dir owner
	for n in $(seq 1 "$SLOTS"); do
		dir="$LOCKS/${LANE}_$n"
		if mkdir "$dir" 2>/dev/null; then
			echo $$ > "$dir/pid"
			slot="$dir"
			return 0
		fi
		owner="$(cat "$dir/pid" 2>/dev/null)"
		if [ -n "$owner" ] && ! kill -0 "$owner" 2>/dev/null; then
			rm -f "$dir/pid"
			rmdir "$dir" 2>/dev/null
		fi
	done
	return 1
}

if [ ! -x "$BLENDER" ]; then
	echo "Blender not found at $BLENDER (set BLENDER to its path)" >&2
	exit 1
fi
mkdir -p "$LOCKS"
trap release EXIT
trap 'exit 130' INT TERM
until take_slot; do
	sleep 1
done
"$BLENDER" -b -t "$THREADS" -P "$@"
