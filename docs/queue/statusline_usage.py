#!/usr/bin/env python3
"""Status line: the plan's 7-day and 5-hour use, the context and the prompt cache; leaves the readings for usage_hook.py.

Claude Code hands every status line the account's rate limits, the context window and the prompt cache's statistics
(code.claude.com/docs/en/statusline). Running this costs no model call. The plan's reading goes to $CLAUDE_USAGE_SNAPSHOT
(default /tmp/claude-usage-snapshot.json); the session's, with its start load, beside it with the session id in the name.
"""
import json, os, re, sys, time

SNAPSHOT = os.environ.get("CLAUDE_USAGE_SNAPSHOT", "/tmp/claude-usage-snapshot.json")


def session_snapshot(sid):
    base, ext = os.path.splitext(SNAPSHOT)
    return f"{base}-{re.sub(r'[^A-Za-z0-9_-]', '_', sid)}{ext}"


def write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f)
    os.replace(tmp, path)  # a reader never sees half a file


def start_load(transcript):
    """The main conversation's first request's prompt, counted as usage.py's start_load; None before it."""
    try:
        with open(transcript, encoding="utf-8") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                msg = e.get("message") or {}
                u = msg.get("usage")
                if e.get("type") == "assistant" and u and not e.get("isSidechain") and not msg.get("model", "").startswith("<"):
                    return sum(u.get(k, 0) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    except (OSError, TypeError):
        pass
    return None


def tokens(n):
    return f"{n / 1e6:g}M" if n >= 1_000_000 else f"{n / 1000:.0f}k" if n >= 1000 else str(n)


def plan(rl):
    week, five = rl.get("seven_day") or {}, rl.get("five_hour") or {}
    if "used_percentage" not in week:
        return "plan limits: n/a"
    write(SNAPSHOT, {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                     "seven_day_pct": week["used_percentage"], "seven_day_resets_at": week.get("resets_at"),
                     "five_hour_pct": five.get("used_percentage"), "five_hour_resets_at": five.get("resets_at")})
    now = time.time()
    return (f"7d {week['used_percentage']:.0f}%{into_week(week.get('resets_at'), now)} · "
            f"5h {five.get('used_percentage') or 0:.0f}%{into_five_hours(five.get('resets_at'), now)}")


def seconds_into(window_s, resets_at, now):
    if not resets_at or resets_at <= now:
        return None
    return max(0, window_s - (resets_at - now))


def into_week(resets_at, now):
    s = seconds_into(7 * 86400, resets_at, now)
    return "" if s is None else f" (day {min(7, int(s // 86400) + 1)}/7)"


def into_five_hours(resets_at, now):
    s = seconds_into(5 * 3600, resets_at, now)
    if s is None:
        return ""
    m = int(s // 60)
    return f" ({m // 60}h{m % 60:02d}m/5h)"


def context(cw, start):
    total, size = cw.get("total_input_tokens"), cw.get("context_window_size")
    if not total:
        return None
    return f"ctx {tokens(total)}" + (f"/{tokens(size)}" if size else "") + (f" (start {tokens(start)})" if start else "")


def cache(pc):
    if not pc:
        return None
    if not pc.get("warm"):
        state = "cold"
    elif pc.get("expires_at"):
        state = f"warm {max(0, round((pc['expires_at'] - time.time()) / 60))}m"
    else:
        state = "warm"
    parts = [f"cache {state}"]
    if pc.get("hit_ratio") is not None:
        parts.append(f"{pc['hit_ratio'] * 100:.0f}%")
    if pc.get("misses") is not None:
        parts.append(f"{pc['misses']} miss" + ("" if pc["misses"] == 1 else "es"))
    return ", ".join(parts)


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    sid, pc = data.get("session_id"), data.get("prompt_cache")
    kept = {}
    if sid:
        try:
            with open(session_snapshot(sid), encoding="utf-8") as f:
                kept = json.load(f)
        except (OSError, ValueError):
            pass
    start = kept.get("start_load") or start_load(data.get("transcript_path"))
    if sid and (start or pc):
        write(session_snapshot(sid), {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "session_id": sid,
                                      "start_load": start, "prompt_cache": pc})
    parts = [plan(data.get("rate_limits") or {}), context(data.get("context_window") or {}, start), cache(pc)]
    print(" · ".join(p for p in parts if p))


if __name__ == "__main__":
    main()
