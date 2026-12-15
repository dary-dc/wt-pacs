#!/usr/bin/env python3
"""Status line: prints the plan's 7-day and 5-hour use, and leaves the latest reading where usage_hook.py picks it up.

Claude Code hands every status line the account's rate limits (rate_limits.seven_day / five_hour). Running this costs
no model call. The snapshot goes to $CLAUDE_USAGE_SNAPSHOT (default /tmp/claude-usage-snapshot.json).
"""
import json, os, sys, time

SNAPSHOT = os.environ.get("CLAUDE_USAGE_SNAPSHOT", "/tmp/claude-usage-snapshot.json")


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    rl = data.get("rate_limits") or {}
    week, five = rl.get("seven_day") or {}, rl.get("five_hour") or {}
    if "used_percentage" not in week:
        print("plan limits: n/a")
        return
    snap = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "seven_day_pct": week["used_percentage"], "seven_day_resets_at": week.get("resets_at"),
            "five_hour_pct": five.get("used_percentage"), "five_hour_resets_at": five.get("resets_at")}
    tmp = SNAPSHOT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(snap, f)
    os.replace(tmp, SNAPSHOT)  # a reader never sees half a file
    print(f"7d {week['used_percentage']:.0f}% · 5h {five.get('used_percentage', 0):.0f}%")


if __name__ == "__main__":
    main()
