#!/usr/bin/env python3
"""The week's usage report (docs/design/worker-usage.md N1) from the ledger, the token records and an allowance file.

  python3 -I docs/queue/week_report.py --ledger REF --lines REF --since "YYYY-MM-DD HH:MM" --until "YYYY-MM-DD HH:MM"
      [--records REF] [--allowance FILE] [--jobs REF] [--results REF]

Times are UTC. The allowance file holds one JSON object a line, written by a session on the Max account from
`list_events` (kind `rate_limit_event`), one call per record's `remote_session`:
  {"time": "2026-12-12T20:30Z", "session": "cse_…", "seven_day": 0.94, "five_hour": 0.11,
   "resets_at": "2026-12-15T04:00Z", "read": "2026-12-15"}
The script calls no API. It needs `usage.py` beside it only when there are records to price.
"""
import argparse, importlib.util, json, os, re, shlex, statistics, subprocess, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROW = r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+"
CLAIM = re.compile(rf"^({ROW}): claim(?:ed)?(?:$| \(| as )")
CLAIM_LIKE = re.compile(rf"^({ROW}): claim")
ABOUT_ROW = re.compile(rf"^(?:queue: )?({ROW})(?::|$| )")
DONE_LINE = re.compile(r"^(\d{4}-\d\d-\d\d[ T]\d\d:\d\d)(?: UTC|Z) (\S+) (\S+)")
APPEND = re.compile(r"append|-FIX row|appends", re.I)
STALL = timedelta(minutes=60)
LINE_DOC_FLOOR = 10_000  # bytes: smaller line docs are left out of the table
FMT = "%Y-%m-%d %H:%M"

commands = []


def git(*args):
    commands.append(shlex.join(["git", *args]))
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True, env={**os.environ, "TZ": "UTC"}).stdout


def cited(fn):
    """Run fn, returning its result and the 1-based numbers of the commands it ran."""
    first = len(commands)
    out = fn()
    n = len(commands) - first
    return out, "" if n == 0 else str(first + 1) if n == 1 else f"{first + 1}–{len(commands)}"


def utc(text):
    return datetime.strptime(text.replace("T", " ").rstrip("Z")[:16], FMT).replace(tzinfo=timezone.utc)


def short(t):
    return t.strftime("%m-%d %H:%M")


def thousands(n):
    return f"{n:,}".replace(",", " ")


def kind(row):
    if re.search(r"-FIX(-\d+)?-REVIEW$", row):
        return "fix review"
    if row.endswith("-REVIEW"):
        return "review"
    if re.search(r"-FIX(-\d+)?$", row):
        return "fix"
    return "work"


def done_log(ledger, since, until):
    lines = []
    for line in filter(str.strip, git("show", f"{ledger}:docs/queue/DONE.log").splitlines()):
        m = DONE_LINE.match(line)
        if not m:
            sys.exit(f"week_report.py: DONE.log line not read: {line}")
        if since <= utc(m[1]) <= until:
            lines.append((utc(m[1]), m[2], m[3]))
    return lines


def ledger_log(ledger, since, until):
    out = git("log", ledger, f"--since={since:%Y-%m-%d %H:%M}", f"--until={until:%Y-%m-%d %H:%M}",
              "--format=%h|%cd|%s", "--date=format-local:%Y-%m-%d %H:%M")
    return [(utc(d), s) for _, d, s in (line.split("|", 2) for line in out.splitlines())]


def rows_measures(done):
    rows = list(dict.fromkeys(r for _, r, _ in done))
    by_kind = Counter(kind(r) for r in rows)
    work = [r for r in rows if kind(r) == "work"]
    fixes_of = Counter(re.sub(r"-FIX(-\d+)?$", "", r) for r in rows if kind(r) == "fix")
    spread = Counter(fixes_of[r] for r in work)
    words = {0: "no fix", 1: "one", 2: "two", 3: "three"}
    states = Counter(s for _, _, s in done)
    listed = Counter(r for _, r, _ in done)
    repeats = [r for r in rows if listed[r] > 1]
    blocked_then_done = all(
        any(s == "blocked" for _, x, s in done if x == r) and [s for _, x, s in done if x == r][-1] == "done"
        for r in repeats)
    return rows, work, {
        "rows finished (distinct in `DONE.log`)":
            f"{len(rows)}: {by_kind['work']} work, {by_kind['review']} reviews, {by_kind['fix']} fixes, "
            f"{by_kind['fix review']} fix reviews",
        "`DONE.log` lines": f"{len(done)}: {states['done']} done, {states['blocked']} blocked",
        "sessions per work row (rows finished / work rows)": f"{len(rows) / len(work):.1f}" if work else "—",
        "fix rounds per work row":
            (f"{by_kind['fix'] / len(work):.2f} ({by_kind['fix']} / {len(work)}). Of the {len(work)} work rows: "
             + ", ".join(f"{spread[n]} {words.get(n, f'{n} fixes')}" for n in sorted(spread))) if work else "—",
        "rows listed more than once in `DONE.log`":
            f"{len(repeats)}" + (f", {'each blocked and later done' if blocked_then_done else 'not each blocked and later done'}"
                                 f" ({', '.join(repeats)})" if repeats else ""),
    }


def claims(log, done):
    claimed, edits = defaultdict(list), []
    for t, s in log:
        if CLAIM.match(s):
            claimed[CLAIM.match(s)[1]].append(t)
        elif CLAIM_LIKE.match(s):
            edits.append(CLAIM_LIKE.match(s)[1])
    words = {2: "two", 3: "three"}
    again, duplicates = [], 0
    for row, times in sorted(claimed.items(), key=lambda kv: min(kv[1])):
        if len(times) < 2:
            continue
        again.append(f"{row} {words.get(len(times), str(len(times)))}")
        times.sort()
        for before, t in zip(times, times[1:]):
            blocked = any(before <= d <= t and r == row and s == "blocked" for d, r, s in done)
            last = max((c for c, s in log if ABOUT_ROW.match(s) and ABOUT_ROW.match(s)[1] == row and c < t), default=before)
            duplicates += not (blocked or t - last >= STALL)
    text = f"{duplicates}. Rows claimed more than once: {len(again)}"
    if again:
        text += f", each claim after a `blocked` or a stall ({', '.join(again)})" if not duplicates else f" ({', '.join(again)})"
    if edits:
        text += "; " + ", ".join(f"{r}'s" for r in edits) + " second \"claim\" subject is an edit"
    return text


def commits_per_row(log, rows):
    per = Counter()
    for _, s in log:
        m = re.match(rf"^({ROW}):", s)
        if m and m[1] in rows:
            per[m[1]] += 1
    counts = sorted(per[r] for r in rows)
    p90 = counts[max(0, -(-9 * len(counts) // 10) - 1)]
    return (f"median {statistics.median_low(counts)}, p90 {p90}, max {counts[-1]} ({sum(counts)} of the {len(log)}; "
            "the rest are queue edits, host lock and coordination)")


def whole_days(ledger, since, until):
    out = git("log", ledger, f"--since={since:%Y-%m-%d} 00:00", f"--until={until:%Y-%m-%d} 23:59:59",
              "--format=%cd", "--date=format-local:%Y-%m-%d", "--", "docs/queue-*.md", "docs/queue/DONE.log")
    per = Counter(out.split())
    return ", ".join(f"{d[5:]}: {per[d]}" for d in sorted(per)) + " (whole days)"


def gate_logs(ledger, since, until):
    names = sorted(set(git("log", ledger, f"--since={since:%Y-%m-%d} 00:00", f"--until={until:%Y-%m-%d} 23:59",
                           "--diff-filter=A", "--name-only", "--format=", "--", "docs/queue/*gate*").split()))
    sizes = [int(git("cat-file", "-s", f"{ledger}:{n}")) for n in names]
    if not sizes:
        return "0 files"
    return (f"{len(sizes)} files, {thousands(sum(sizes))} bytes, {thousands(sum(sizes) // len(sizes))} on average "
            f"({since:%m-%d} to {until:%m-%d}, whole days)")


def line_docs(lines, ledger):
    sizes = []
    for entry in git("ls-tree", "-l", lines, "docs/lines/").splitlines():
        meta, path = entry.split("\t")
        if path.endswith(".md") and not path.endswith("README.md") and int(meta.split()[3]) >= LINE_DOC_FLOOR:
            sizes.append((int(meta.split()[3]), path.rsplit("/", 1)[1]))
    coordination = int(git("cat-file", "-s", f"{ledger}:docs/lines/coordination.md"))
    return ", ".join(f"`{p}` {thousands(n)}" for n, p in sorted(sizes, reverse=True)) + \
        f"; ledger `coordination.md` {thousands(coordination)}"


def load_records(ref, since, until):
    """Records of the period, split into account max (kept) and the rest (left out, by session id and account)."""
    kept, left_out = [], []
    for path in git("ls-tree", "-r", "--name-only", ref, "sessions/").split():
        record = json.loads(git("show", f"{ref}:{path}"))
        if not since <= utc(record["first"]) <= until:
            continue
        (kept if record.get("account") == "max" else left_out).append(record)
    return kept, left_out


def read_allowance(path, since, until):
    readings = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()] if path else []
    return sorted((r for r in readings if since <= utc(r["time"]) <= until), key=lambda r: r["time"])


def allowance_used(readings):
    if not readings:
        return "no reading in the period"
    last = readings[-2:]
    pct = lambda r, k: f"{round(r[k] * 100)}%"
    text = " and ".join(f"{pct(r, 'seven_day')} at {short(utc(r['time']))}" for r in last) + " UTC, 5-hour " + \
        " and ".join(pct(r, "five_hour") for r in last)
    reads = sorted({r["read"][5:] for r in last if r.get("read")})
    if reads:
        text += f" (`rate_limit_event`s, read {', '.join(reads)})"
    return text + f"; the week reset {short(utc(last[-1]['resets_at']))}"


def allowance_per_work_row(readings, since, work):
    if not readings or not work:
        return "—"
    last = readings[-1]
    if utc(last["resets_at"]) - timedelta(days=7) != since:
        return "— (the period does not start at the weekly reset)"
    return f"{last['seven_day'] * 100 / len(work):.2f}% ({round(last['seven_day'] * 100)}% / {len(work)})"


def sessions_started(kept):
    if not kept:
        return "not in the ledger: the worker task's run history or the hook's records"
    per = Counter(utc(r["first"]).strftime("%m-%d") for r in kept)
    return (f"{len(kept)} with a record: " + ", ".join(f"{d}: {n}" for d, n in sorted(per.items()))
            + "; how each ended is not in the records")


def usage_module():
    spec = importlib.util.spec_from_file_location("usage", Path(__file__).with_name("usage.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def largest_part(record, prices):
    model = record["models"][0] if record.get("models") else ""
    inp, out, read = prices.get(model, (1.0, 5.0, 0.1))
    parts = {"input": record["input"] * inp, "output": record["out"] * out, "read": record["read"] * inp * read,
             "5m write": record["w5m"] * inp * 1.25, "1h write": record["w1h"] * inp * 2.0}
    return max(parts, key=parts.get)


def records_section(kept, left_out, readings):
    out = ["## From the token records", ""]
    if left_out:
        out.append("Left out (account not `max`): " + ", ".join(
            f"`{r['session_id']}` ({r.get('account') or 'none'})" for r in left_out) + ".")
        out.append("")
    if not kept:
        return out + ["No record with `account: \"max\"` in the period.", ""]
    prices = usage_module().PRICES
    by_kind = defaultdict(list)
    for r in kept:
        by_kind[r["models"][0] if r.get("models") else "unknown"].append(r)
    out += ["| kind (model) | sessions | USD at list, median / p90 | requests, median / p90 | start load, median |",
            "| --- | --- | --- | --- | --- |"]
    pick = lambda xs, q: sorted(xs)[max(0, -(-q * len(xs) // 10) - 1)]
    for k, rs in sorted(by_kind.items()):
        usd = [r["usd_list"] for r in rs]
        req = [r["requests"] for r in rs]
        out.append(f"| {k} | {len(rs)} | {statistics.median_low(usd):.2f} / {pick(usd, 9):.2f} | "
                   f"{statistics.median_low(req)} / {pick(req, 9)} | {thousands(statistics.median_low([r['start_load'] for r in rs]))} |")
    misses = defaultdict(lambda: [0, 0])
    for r in kept:
        for m in r.get("misses", []):
            misses[m["cause"]][0] += 1
            misses[m["cause"]][1] += m["rewrote"]
    out += ["", "Misses by cause: " + (", ".join(f"{c} {n} ({thousands(t)} tokens rewritten)"
                                                 for c, (n, t) in sorted(misses.items())) or "none") + ".", ""]
    diagnosed, carried = Counter(), 0
    for r in kept:
        pc = r.get("prompt_cache") or {}
        carried += bool(pc)
        diagnosed.update(pc.get("miss_causes") or {})
    out += [f"Misses by Claude Code's diagnosed cause ({carried} of {len(kept)} records carry the cache figures): "
            + (", ".join(f"{c} {n}" for c, n in sorted(diagnosed.items())) or "none") + ".", ""]
    out += ["Ten most expensive:", "", "| session | USD at list | largest part | branch |", "| --- | --- | --- | --- |"]
    for r in sorted(kept, key=lambda r: -r["usd_list"])[:10]:
        out.append(f"| `{r.get('remote_session') or r['session_id']}` | {r['usd_list']:.2f} | {largest_part(r, prices)} | "
                   f"`{r.get('branch', '')}` |")
    known = {r.get("remote_session") for r in kept}
    missing = sorted({a["session"] for a in readings if a.get("session") and a["session"] not in known})
    out += ["", "Sessions with a reading and no record: " + (", ".join(f"`{s}`" for s in missing) or "none") + ".", ""]
    return out


def series(readings):
    out = ["## The allowance series", "", "| time (UTC) | 7-day | 5-hour | source |", "| --- | --- | --- | --- |"]
    last_of_day = {utc(r["time"]).date(): r for r in readings}
    for _, r in sorted(last_of_day.items()):
        out.append(f"| {utc(r['time']):%Y-%m-%d %H:%M} | {round(r['seven_day'] * 100)}% | {round(r['five_hour'] * 100)}% | "
                   f"`list_events` on `{r.get('session', '?')}` |")
    return out + [""]


def report(a):
    since, until = utc(a.since), utc(a.until)
    ledger, lines = git("rev-parse", "--short=9", a.ledger).strip(), git("rev-parse", "--short=9", a.lines).strip()
    commands.clear()
    table = []

    def measure(name, fn, judges):
        value, cite = cited(fn)
        table.append((name, value, judges, cite))
        return value

    holder = {}

    def rows_block():
        holder["done"] = done_log(ledger, since, until)
        holder["rows"], holder["work"], holder["m"] = rows_measures(holder["done"])

    _, cite = cited(rows_block)
    for name, judges in [("rows finished (distinct in `DONE.log`)", "N2"), ("`DONE.log` lines", "—"),
                         ("sessions per work row (rows finished / work rows)", "N2"), ("fix rounds per work row", "N2"),
                         ("rows listed more than once in `DONE.log`", "—")]:
        table.append((name, holder["m"][name], judges, cite))
    log, log_cite = cited(lambda: ledger_log(ledger, since, until))
    table.append(("duplicate claims (two sessions on one row at once)", claims(log, holder["done"]), "N6", log_cite))
    table.append(("ledger commits", f"{len(log)}, {len(log) / len(holder['rows']):.1f} a row" if holder["rows"] else f"{len(log)}",
                  "N6", log_cite))
    table.append(("ledger commits per finished row, by subject", commits_per_row(log, set(holder["rows"])) if holder["rows"] else "—",
                  "N6", log_cite))
    table.append(("heartbeat commits", f"{sum('heartbeat' in s.lower() for _, s in log)} (by subject)", "N6", log_cite))
    measure("commits changing a queue file or `DONE.log` (each starts a session today)",
            lambda: whole_days(ledger, since, until), "N3")
    kept, left_out = load_records(a.records, since, until) if a.records else ([], [])
    table.append(("sessions started, and ended \"nothing due\"", sessions_started(kept), "N3", f"`{a.records}`" if a.records else ""))
    measure("`HOST-LOCK.md` commits", lambda: str(len(git("log", ledger, f"--since={since:%Y-%m-%d %H:%M}",
            f"--until={until:%Y-%m-%d %H:%M}", "--format=%h", "--", "docs/queue/HOST-LOCK.md").split())), "N6")
    count = lambda ref: git("rev-list", "--count", f"--since={since:%Y-%m-%d %H:%M}", f"--until={until:%Y-%m-%d %H:%M}", ref).strip()
    measure("host jobs / results",
            lambda: f"{count(a.jobs)} / {count(a.results)} commits on `lab-host/jobs` / `lab-host/results`", "N6")
    table.append(("row appends (subjects naming an append)", str(sum(bool(APPEND.search(s)) for _, s in log)), "N6", log_cite))
    measure("gate logs saved", lambda: gate_logs(ledger, since, until), "N7")
    measure("line doc sizes (bytes)", lambda: line_docs(lines, ledger), "N4")
    readings = read_allowance(a.allowance, since, until)
    source = f"`{Path(a.allowance).name}`" if a.allowance else ""
    table.append(("weekly allowance used", allowance_used(readings), "everything", source))
    table.append(("allowance per work row", allowance_per_work_row(readings, since, holder["work"]), "everything",
                  f"{source}, 1" if source else "1"))

    out = [f"# Usage, {since:%Y-%m-%d %H:%M} to {until:%Y-%m-%d %H:%M} UTC", "",
           f"Ledger `{ledger}`, line docs `{lines}`. Fixtures: {len(holder['done'])} `DONE.log` lines, {len(log)} ledger "
           f"commits, {len(kept)} token records with `account: \"max\"` ({len(left_out)} left out), {len(readings)} "
           "allowance readings. Limits: the ledger records rows and commits, not sessions; a claim, an append and a "
           "row's commits are read from commit subjects.", "",
           "## Core measures", "", "| measure | value | judges | commands |", "| --- | --- | --- | --- |"]
    out += [f"| {n} | {v} | {j} | {c} |" for n, v, j, c in table]
    out += [""] + records_section(kept, left_out, readings) + series(readings)
    out += ["## Commands", "", "```bash", "export TZ=UTC"] + [f"{c}  # {i}" for i, c in enumerate(commands, 1)] + ["```", ""]
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--ledger", required=True)
    p.add_argument("--lines", required=True)
    p.add_argument("--since", required=True)
    p.add_argument("--until", required=True)
    p.add_argument("--records")
    p.add_argument("--allowance")
    p.add_argument("--jobs", default="origin/lab-host/jobs")
    p.add_argument("--results", default="origin/lab-host/results")
    print(report(p.parse_args(argv)))


if __name__ == "__main__":
    sys.exit(main())
