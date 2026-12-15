#!/usr/bin/env python3
"""Sum one Claude Code session's token usage from its transcript into one status-file line (--json: the full record)."""
import glob, json, os, sys
from datetime import datetime

# USD per million tokens: input, output, cache-read multiplier. platform.claude.com/docs/en/about-claude/pricing, read 2026-12-14.
PRICES = {
    "claude-fable-5-2": (8.0, 40.0, 0.025),
    "claude-opus-5-5": (4.0, 20.0, 0.05),
    "claude-sonnet-5-5": (2.0, 10.0, 0.05),
    "claude-opus-5": (5.0, 25.0, 0.1),
}
HAIKU = "claude-haiku-5-5"  # $0.10/$0.50 up to 100 000 prompt tokens, $0.50/$2.50 above; reads 0.1x
WRITE_5M, WRITE_1H = 1.25, 2.0
IDLE_5M, IDLE_1H = 300, 3600


def find_transcript(arg):
    if arg:
        return arg
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR", os.path.expanduser("~/.claude")), "projects")
    hits = glob.glob(os.path.join(base, "*", f"{sid}.jsonl")) if sid else []
    if not hits:
        hits = sorted(glob.glob(os.path.join(base, "*", "*.jsonl")), key=os.path.getmtime)[-1:]
    if not hits:
        sys.exit("usage.py: no transcript found; pass its path")
    return hits[0]


def requests(path):
    """One record per API request, in order; streamed lines of one request share its id and repeat its usage."""
    by_id, order, compactions = {}, [], []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("type") == "system" and e.get("subtype") == "compact_boundary":
                compactions.append(e.get("timestamp", ""))
            msg = e.get("message") or {}
            u = msg.get("usage")
            if e.get("type") != "assistant" or not u or msg.get("model", "").startswith("<"):
                continue
            key = e.get("requestId") or msg.get("id") or e.get("uuid")
            cc = u.get("cache_creation") or {}
            w1h = cc.get("ephemeral_1h_input_tokens", 0) or 0
            w_all = u.get("cache_creation_input_tokens", 0) or 0
            r = {
                "t": e.get("timestamp", ""), "model": msg.get("model", "?"), "side": bool(e.get("isSidechain")),
                "input": u.get("input_tokens", 0) or 0, "read": u.get("cache_read_input_tokens", 0) or 0,
                "w5m": cc.get("ephemeral_5m_input_tokens", w_all - w1h) or 0, "w1h": w1h,
                "out": u.get("output_tokens", 0) or 0,
            }
            if key in by_id:
                by_id[key]["out"] = max(by_id[key]["out"], r["out"])
            else:
                by_id[key] = r
                order.append(key)
    return [by_id[k] for k in order], compactions


def seconds(a, b):
    try:
        return (datetime.fromisoformat(b.replace("Z", "+00:00")) - datetime.fromisoformat(a.replace("Z", "+00:00"))).total_seconds()
    except ValueError:
        return 0.0


def cost(r):
    prompt = r["input"] + r["read"] + r["w5m"] + r["w1h"]
    if r["model"].startswith(HAIKU):
        pin, pout, rd = (0.10, 0.50, 0.1) if prompt <= 100_000 else (0.50, 2.50, 0.1)
    else:
        p = next((v for k, v in PRICES.items() if r["model"].startswith(k)), None)
        if p is None:
            return None
        pin, pout, rd = p
    return (r["input"] + r["read"] * rd + r["w5m"] * WRITE_5M + r["w1h"] * WRITE_1H) * pin / 1e6 + r["out"] * pout / 1e6


def misses(chain, compactions):
    """A request that re-wrote more than 5 % and at least 2 000 tokens of the prefix the request before it held."""
    out = []
    for prev, cur in zip(chain, chain[1:]):
        if any(prev["t"] < c <= cur["t"] for c in compactions):
            continue
        held = prev["input"] + prev["read"] + prev["w5m"] + prev["w1h"]
        short = held - cur["read"]
        if short > max(2000, 0.05 * held):
            idle = seconds(prev["t"], cur["t"])
            out.append({"t": cur["t"], "rewrote": cur["w5m"] + cur["w1h"], "idle_s": round(idle),
                        "cause": "idle>1h" if idle > IDLE_1H else "idle>5m" if idle > IDLE_5M else "prefix changed"})
    return out


def summarize(paths):
    rows, compactions = [], []
    for p in paths:
        rs, cs = requests(p)
        side = p != paths[0]
        for r in rs:
            r["side"] = r["side"] or side
        rows += rs
        compactions += cs
    main = sorted((r for r in rows if not r["side"]), key=lambda r: r["t"])
    s = {k: sum(r[k] for r in rows) for k in ("input", "read", "w5m", "w1h", "out")}
    costs = [cost(r) for r in rows]
    gaps = [seconds(a["t"], b["t"]) for a, b in zip(main, main[1:])]
    s.update({
        "requests": len(rows), "side_requests": len(rows) - len(main),
        # what the session carried before doing anything: system prompt, tools, CLAUDE.md, the task's prompt
        "start_load": (main[0]["input"] + main[0]["read"] + main[0]["w5m"] + main[0]["w1h"]) if main else 0,
        "peak_context": max((r["input"] + r["read"] + r["w5m"] + r["w1h"] for r in main), default=0),
        "idle_over_5m": sum(g > IDLE_5M for g in gaps), "compactions": len(compactions),
        "misses": misses(main, compactions),
        "usd_list": round(sum(c for c in costs if c is not None), 4),
        "unpriced_requests": sum(c is None for c in costs),
        "models": sorted({r["model"] for r in rows}),
        "first": main[0]["t"] if main else "", "through": main[-1]["t"] if main else "",
    })
    return s


def line(s):
    k = lambda n: f"{n / 1000:.0f}k" if n >= 1000 else str(n)
    m = s["misses"]
    return (f"usage: {s['requests']} requests ({s['side_requests']} subagent), read {k(s['read'])}, "
            f"write {k(s['w5m'])} 5m + {k(s['w1h'])} 1h, input {k(s['input'])}, output {k(s['out'])}, "
            f"start load {k(s['start_load'])}, peak context {k(s['peak_context'])}, {len(m)} misses ({k(sum(x['rewrote'] for x in m))} rewritten), "
            f"{s['idle_over_5m']} waits over 5 min, {s['compactions']} compactions, "
            f"~${s['usd_list']:.2f} at list price{' (some unpriced)' if s['unpriced_requests'] else ''}, "
            f"{'+'.join(s['models'])}, through {s['through'][:16].replace('T', ' ')} UTC")


def with_subagents(path):
    return [path] + sorted(glob.glob(os.path.join(path[:-len(".jsonl")], "subagents", "*.jsonl")))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--json"]
    s = summarize(with_subagents(find_transcript(args[0] if args else None)))
    print(json.dumps(s, indent=1) if "--json" in sys.argv else line(s))
