. /tmp/claude-0/round/env
( set -euo pipefail; P=$R/main/lab/av1/.venv/bin/python
cd "$R/main" && git fetch origin claude/us-element claude/hardware-table claude/window-size-trade
git -C "$R/wt-us-element" checkout -q --detach fb73ee025
git -C "$R/wt-hardware-table" checkout -q --detach bff4f67a0
git -C "$R/wt-window-size-trade" checkout -q --detach 72819d6cd
(cd "$R/wt-hardware-table" && $P lab/devices/make_dbt_units.py "$BUILD" "$DATA/dbts_b1")   # G 1 and G 8, full and crop
(cd "$R/wt-us-element" && $P lab/element/range.py "$DATA" "$R/range-forms" && $P lab/element/ramp.py "$R/range-forms")
for w in us-element hardware-table window-size-trade; do git -C "$R/wt-$w" log -1 --format="$w %h"; done
)
echo "exit $?"
