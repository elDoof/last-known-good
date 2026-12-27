#!/bin/bash
# Runs all test groups side by side: one line for each, then what failed. Usage: tools/test_all.sh [group ...]
# JOBS sets how many run at once (default 8). Exits with 1 if any group failed or did not finish.
cd "$(dirname "$0")/.." || exit 1
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

groups=("$@")
if [ ${#groups[@]} -eq 0 ]; then
	for file in tests/test_*.gd; do
		name="$(basename "$file" .gd)"
		[ "$name" != "test_case" ] && groups+=("$name")
	done
fi

run_group() {
	local log="$OUT/$1.log" code total
	tools/test.sh "$1" > "$log" 2>&1
	code=$?
	total="$(grep -E '^[0-9]+ checks, [0-9]+ failures' "$log" | tail -1)"
	echo "$1: ${total:-did not finish}"
	if [ $code -ne 0 ] || [[ ! "$total" =~ ^[1-9][0-9]*\ checks,\ 0\ failures ]]; then
		touch "$OUT/failed"
		grep -E "FAIL|SCRIPT ERROR|Parse" "$log" | cut -c1-260 | sort | uniq -c | head -20
	fi
}

for name in "${groups[@]}"; do
	while [ "$(jobs -rp | wc -l)" -ge "${JOBS:-8}" ]; do sleep 0.2; done
	run_group "$name" &
done
wait
[ ! -e "$OUT/failed" ]
