#!/bin/bash
# Waits for a moment when no Blender render is using the graphics chip, then runs the given command. Gives up waiting after WAIT seconds.
end=$((SECONDS + ${WAIT:-240}))
while pgrep -qf "Blender -b" && [ $SECONDS -lt $end ]; do sleep 1; done
pgrep -qf "Blender -b" && echo "(still busy: timings are inflated)"
exec "$@"
