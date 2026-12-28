"""The sitting's visits read into rows, one a visit on stdout, and the table on stderr: docs/app/evidence/links-on-a-phone.md
§What is read.

  python3 -I read.py OUT METADATA.json
"""
import json
import statistics
import sys
from pathlib import Path

CLK_TCK = 100
PAGE_KIB = 4
GIB = 2 ** 30
# The web view's GPU work runs in the app's process; the browser's in its own: §Painting.
PAINT_THREADS = ("RenderThread", "VizWebView", "Chrome_InProcGp", "VizCompositorTh", "CrGpuMain", "Compositor", "CrRendererMain")


def ticks(stat: str) -> tuple[int, str, int, int]:
    """(id, name, utime + stime, rss pages) of one /proc stat line."""
    head, _, rest = stat.rpartition(")")
    pid, _, name = head.partition(" (")
    f = rest.split()
    return int(pid), name, int(f[11]) + int(f[12]), int(f[21])


def samples(text: str) -> list[dict]:
    """sample.sh's lines as samples: epoch ms, uptime s, processes {pid: name, ticks, rss, threads {tid: (name, ticks)}}."""
    out, proc = [], None
    for line in text.splitlines():
        kind, _, rest = line.partition(" ")
        if kind == "D":
            ms, _, up = rest.partition(" ")
            out.append({"ms": int(ms), "up": float(up or 0), "procs": {}, "softirq": None})
        elif kind == "P" and out:
            pid, _, name = rest.partition(" ")
            proc = out[-1]["procs"].setdefault(int(pid), {"name": name.strip(), "ticks": 0, "rss": 0, "threads": {}})
            proc["main"] = None
        elif kind == "M" and out:
            out[-1]["sampler_ticks"] = sum(int(x) for x in rest.rpartition(")")[2].split()[13:15])
        elif kind == "C" and out:
            out[-1]["softirq"] = int(rest.split()[7])
        elif proc is not None and line[:1].isdigit() and ")" in line:
            tid, name, t, rss = ticks(line)
            if proc["main"] is None:
                proc.update(main=tid, ticks=t, rss=rss)
            else:
                proc["threads"][tid] = (name, t)
    return out


def at(series: list[tuple[int, float]], ms: float) -> float:
    """A cumulative count at `ms`, linear between samples; 0 before a process's first sample (it started after), its
    last after its end."""
    if not series or ms <= series[0][0]:
        return 0.0 if not series or ms < series[0][0] else series[0][1]
    for (t0, v0), (t1, v1) in zip(series, series[1:]):
        if ms <= t1:
            return v0 + (v1 - v0) * (ms - t0) / (t1 - t0)
    return series[-1][1]


def processor(ss: list[dict], start: float, end: float, group) -> dict:
    """Processor seconds in [start, end] by group: `group(name)` names a process's group, or None to leave it out."""
    by = {}
    pids = {pid: p["name"] for s in ss for pid, p in s["procs"].items()}
    for pid, name in pids.items():
        g = group(name)
        if g is None:
            continue
        series = [(s["ms"], s["procs"][pid]["ticks"]) for s in ss if pid in s["procs"]]
        by[g] = by.get(g, 0) + (at(series, end) - at(series, start)) / CLK_TCK
    return {k: round(v, 3) for k, v in by.items()}


def threads(ss: list[dict], start: float, end: float, names=PAINT_THREADS) -> dict:
    """Processor seconds in [start, end] of the threads whose name begins as one of `names`, summed by that name."""
    series = {}
    for s in ss:
        for p in s["procs"].values():
            for tid, (name, t) in p["threads"].items():
                key = next((n for n in names if name.startswith(n[:15])), None)
                if key:
                    series.setdefault((key, tid), []).append((s["ms"], t))
    by = {}
    for (key, _), sr in series.items():
        by[key] = by.get(key, 0) + (at(sr, end) - at(sr, start)) / CLK_TCK
    return {k: round(v, 3) for k, v in by.items() if v}


def peak_rss_mib(ss: list[dict], start: float, end: float, group) -> float:
    inside = [sum(p["rss"] for p in s["procs"].values() if group(p["name"])) for s in ss if start <= s["ms"] <= end]
    return round(max(inside, default=0) * PAGE_KIB / 1024, 1)


def softirq_s(ss: list[dict], start: float, end: float) -> float:
    sr = [(s["ms"], s["softirq"]) for s in ss if s["softirq"] is not None]
    return round((at(sr, end) - at(sr, start)) / CLK_TCK, 3) if sr else None


def own_renderers(ss: list[dict], app: str) -> set[str]:
    """The web view renderers whose name ends `:<host pid>_<n>` with the app's pid in the same sample."""
    own = set()
    for s in ss:
        hosts = {str(pid) for pid, p in s["procs"].items() if p["name"] == app}
        own |= {p["name"] for p in s["procs"].values()
                if ":sandboxed_process" in p["name"] and p["name"].rpartition(":")[2].partition("_")[0] in hosts}
    return own


def grouping(arm: str, app: str, browser: str, renderers: set[str] = frozenset()):
    """The arm's processes by role: the app (its GPU work in it) and its own web view renderer; the browser's main, GPU, renderer."""
    if arm == "browser":
        def g(name):
            if not name.startswith(browser):
                return None
            return "gpu" if ":privileged_process" in name else "renderer" if ":sandboxed_process" in name else "browser" if name == browser else "other"
    else:
        def g(name):
            return "app" if name == app else "renderer" if name in renderers else "other" if name.startswith(app) else None
    return g


def proved(arm: str, carried: dict, relay: list[str], page: dict, answered: str | None, browser: str) -> bool:
    """What carried the bytes, read on the app's side, against the arm's label: §Every visit proves its arm."""
    if arm == "browser":
        return answered == browser and not page.get("overWebSocket")
    c = carried or {}
    ring = c.get("ringCounts") or {}
    relayed = any("opened" in line for line in relay)
    if arm in ("journal", "burn", "debug"):
        return c.get("link") == "journal" and ring.get("written", 0) > 0
    if arm == "port":
        return c.get("link") == "messages" and not ring and c.get("postedArrays", 0) > 0
    if arm == "ws":
        return c.get("asked") == "ws" and relayed and not c.get("postedArrays")
    if arm == "wt":
        return c.get("asked") == "wt" and not relayed and not c.get("postedArrays") and not ring and not page.get("overWebSocket")
    return False


def all_exact(checked: dict | None, at_least: int) -> bool:
    """The client's exact counts by codec ({"htj2k": {"true": 56, "false": 0, "unchecked": 0}}): none false or unchecked."""
    counts = [c for c in (checked or {}).values() if isinstance(c, dict)]
    return bool(counts) and sum(c.get("true", 0) for c in counts) >= at_least and not any(c.get("false") or c.get("unchecked") for c in counts)


def on_the_wire(arm: str, alpn: dict) -> bool:
    """The server's capture: the app's links offer the raw QUIC's ALPN, the page's own WebTransport h3 alone."""
    return "h3" in alpn and "wt-pacs/1" not in alpn if arm in ("wt", "browser") else "wt-pacs/1" in alpn


def load(path: Path, default=None):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def boot_to_epoch(ss: list[dict]) -> float:
    return statistics.median(s["ms"] - s["up"] * 1000 for s in ss if s["up"])


def visit_row(d: Path, n: int, app: str, browser: str) -> dict:
    round_, arm, visit = d.name.split("-", 2)
    ss = samples((d / "samples.txt").read_text()) if (d / "samples.txt").exists() else []
    g = grouping(arm, app, browser, own_renderers(ss, app))
    t0 = next((int(line.split()[1]) for line in (d / "launch.txt").read_text().splitlines() if line.startswith("T0 ")), None)
    row = {"round": int(round_), "arm": arm, "visit": visit, "counted": int(round_) > 0, "misses": [], "state": load(d / "state.json", {})}
    if not ss or t0 is None:
        return {**row, "misses": ["no samples or no launch time"]}
    end = ss[-1]["ms"]
    row["sampler_s"] = ss[-1].get("sampler_ticks", 0) / CLK_TCK
    carried = (load(d / "carried.json", {}) or {}).get("carried", {})
    relay = (d / "relay.log").read_text().splitlines() if (d / "relay.log").exists() else []
    answered = None
    if visit == "whole":
        body = (load(d.parent / "posted" / d.name / "result.json", {}) or {}).get("body") or {}
        cine = body.get("cine") or {}
        exact = not body.get("failures") and all_exact(body.get("checked"), n)
        # Without ?origin, issuedAt is the controller's own, from which fillMs counts.
        first = body.get("firstShown")
        fill_end = body["issuedAt"] + body["fillMs"] if body.get("fillMs") is not None and body.get("issuedAt") else None
        parts = {"start": (t0, first), "fill": (first, fill_end), "scroll": (fill_end, cine.get("t0", 0) - 500),
                 "cine": (cine.get("t0"), cine.get("t0", 0) + cine.get("ms", 0)), "idle": (cine.get("t0", 0) + cine.get("ms", 0) + 1000, end)}
        row.update(exact=exact, first_ms=None if first is None else round(first - t0), trace=(body.get("trace") or {}).get("forwardMs"))
        due = round(cine.get("ms", 0) / cine["period"]) if cine.get("period") else 0
        draws = cine.get("draws") or []
        row["cine_page"] = {"due": due, "painted": len(draws), "late": sum(1 for x in draws if x["end"] - x["tick"] > cine["period"])}
        shown = load(d / "frames.json")
        if shown and ss:
            off = boot_to_epoch(ss)
            for part in ("scroll", "cine"):
                a, b = parts[part]
                inside = [f for f in shown["shown"] if a is not None and b is not None and a <= f[0] / 1e6 + off <= b]
                missed = [f[1] for f in shown.get("not_shown", []) if a is not None and b is not None and a <= f[0] / 1e6 + off <= b]
                row[f"{part}_shown"] = {"frames": len(inside),
                                        "late": sum(1 for f in inside if f[1] not in ("On-time Present", "Untimed Present")),
                                        "dropped": missed.count("Dropped Frame"),
                                        "no_display": missed.count("No display frame"),
                                        "untimed": sum(1 for f in inside if f[1] == "Untimed Present")}
            row["layers"] = shown.get("layers")
        page = body
    else:
        page = load(d / "result.json", {}) or {}
        page = page["page"] if isinstance(page.get("page"), dict) else page
        exact = not page.get("error") and not page.get("failed") and all_exact(page.get("exact"), 1)
        parts = {"fill": (page.get("startedAt"), page.get("endedAt"))}
        row.update(exact=exact, gib=round(page.get("bytes", 0) / GIB, 3))
    if arm == "browser":
        answered = (load(d / "package.json", {}) or {}).get("package")
    row["proved"] = proved(arm, carried, relay, page, answered, browser)
    alpn = load(d / "alpn.json")
    if alpn is not None:
        row["alpn"] = alpn
        row["proved"] = row["proved"] and on_the_wire(arm, alpn)
    row["burned_ms"] = carried.get("burnedMs")
    for part, (a, b) in parts.items():
        if a is None or b is None or b <= a:
            row["misses"].append(f"no {part} window")
            continue
        row[part] = {"s": round((b - a) / 1000, 3), "processor": processor(ss, a, b, g), "paint_threads": threads(ss, a, b),
                     "burn": threads(ss, a, b, ("lab-burn",)).get("lab-burn", 0), "peak_rss_mib": peak_rss_mib(ss, a, b, g),
                     "softirq_s": softirq_s(ss, a, b)}
    if visit == "cost" and "fill" in row and row.get("gib"):
        row["fill"]["processor_per_gib"] = round(sum(row["fill"]["processor"].values()) / row["gib"], 3)
    pss = [json.loads(line) for line in (d / "pss.jsonl").read_text().splitlines()] if (d / "pss.jsonl").exists() else []
    row["peak_pss_mib"] = round(max((sum(p.get("pss_kb", 0) for p in s.get("procs", []) if g(p.get("name", ""))) for s in pss), default=0) / 1024, 1)
    row["view"] = load(d / "view.json", {})
    if not exact:
        row["misses"].append("not exact")
    if not row["proved"]:
        row["misses"].append("arm not proved")
    if str((row["state"].get("before") or {}).get("status", "0")) not in ("0", "", "None"):
        row["misses"].append(f"thermal status {row['state']['before']['status']}")
    return row


def total(row: dict, part: str, key: str = "processor") -> float | None:
    p = row.get(part)
    if not p:
        return None
    return p.get("processor_per_gib") if key == "per_gib" else p["peak_rss_mib"] if key == "rss" else round(sum(p["processor"].values()), 3)


# s a GiB of processor, `port` − `journal` in the fill: links-on-a-phone.md §Predicted.
PORT_JOURNAL_GAP = 2.8
MEASURES = [("start", "processor", "start s"), ("fill", "per_gib", "fill s a GiB"), ("fill", "rss", "fill peak RSS MiB"),
            ("scroll", "processor", "scroll s"), ("cine", "processor", "cine s"), ("idle", "processor", "idle s")]


def table(rows: list[dict]) -> list[str]:
    """Each measure's median (range) by arm, and each arm's paired difference from journal by round, with the sensitivity's error."""
    counted = [r for r in rows if r["counted"] and not r["misses"]]
    arms = sorted({r["arm"] for r in counted})
    by = {(r["round"], r["arm"], r["visit"]): r for r in counted}
    lines = ["| measure | " + " | ".join(arms) + " |", "| --- |" + " --- |" * len(arms)]
    diffs = {}  # (label, arm): {round: arm − journal}
    for part, key, label in MEASURES:
        visit = "cost" if part == "fill" else "whole"
        cells = []
        for arm in arms:
            v = [total(r, part, key) for r in counted if r["arm"] == arm and r["visit"] == visit]
            v = [x for x in v if x is not None]
            cells.append(f"{statistics.median(v):.3f} ({min(v):.3f}–{max(v):.3f})" if v else "—")
            for r in counted:
                if r["arm"] == arm and r["visit"] == visit and (r["round"], "journal", visit) in by and arm != "journal":
                    a, b = total(r, part, key), total(by[(r["round"], "journal", visit)], part, key)
                    if a is not None and b is not None:
                        diffs.setdefault((label, arm), {})[r["round"]] = a - b
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    lines.append("")
    for (label, arm), by_round in sorted(diffs.items()):
        v = list(by_round.values())
        lines.append(f"{arm} − journal, {label}: {statistics.median(v):+.3f} ({min(v):+.3f} to {max(v):+.3f}), {len(v)} rounds")
    for part, key, label in MEASURES:
        burns = [r for r in counted if r["arm"] == "burn" and r["visit"] == ("cost" if part == "fill" else "whole")]
        if key == "rss":
            known = {r["round"]: 64.0 for r in burns}
        elif key == "per_gib":
            known = {r["round"]: r["fill"]["burn"] / r["gib"] for r in burns if r.get("fill") and r.get("gib")}
        else:
            known = {r["round"]: (r.get(part) or {}).get("burn", 0) for r in burns}
        seen = diffs.get((label, "burn"), {})
        rounds = sorted(known.keys() & seen.keys())
        if not rounds:
            continue
        delta = max(abs(seen[n] - known[n]) for n in rounds)
        lines.append(f"sensitivity, {label}: known {statistics.median(known[n] for n in rounds):.3f}, "
                     f"seen {statistics.median(seen[n] for n in rounds):.3f}; "
                     f"largest error {delta:.3f}: the smallest difference resolved")
        if key == "per_gib":
            lines.append(f"the decision's first row, port against journal, {label}: {'resolved' if delta < PORT_JOURNAL_GAP else 'not resolved at this size'} "
                         f"(δ {delta:.3f} against the predicted gap {PORT_JOURNAL_GAP})")
    return lines


def main(out: str, metadata: str) -> None:
    root = Path(out)
    n = json.loads(Path(metadata).read_text())["frameCount"]
    device = (root / "device.txt").read_text() if (root / "device.txt").exists() else ""
    browser = next((line.split("=", 1)[1].split()[0] for line in device.splitlines() if line.startswith("browser=")), "com.chrome.beta")
    rows = [visit_row(d, n, "net.wtpacs.pagewhole", browser) for d in sorted(root.iterdir()) if d.is_dir() and d.name[:1].isdigit()]
    for r in rows:
        print(json.dumps(r))
    print("\n".join(table(rows)), file=sys.stderr)
    misses = [f"{r['round']}-{r['arm']}-{r['visit']}: {', '.join(r['misses'])}" for r in rows if r["counted"] and r["misses"]]
    print(f"\n{len([r for r in rows if r['counted']]) - len(misses)} of {len([r for r in rows if r['counted']])} counted visits whole; misses: {misses}", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
