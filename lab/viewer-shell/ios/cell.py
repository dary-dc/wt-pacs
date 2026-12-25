"""The iPhone cell's reader: cell.sh's rows to docs/app/evidence/iphone-cell.md §The table's verdict.

    python3 -I cell.py OUT                 visits.jsonl, reports.jsonl and mem/*.tsv in OUT
    python3 -I cell.py --xctrace TRACE     an Activity Monitor trace to mem's lines: seconds, pid, bytes, name
"""
import json
import re
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

# iphone-cell.md §The table: ms, ms, ms, ms, a ratio.
FREEZE_MS, STALL_MS, PAINT_MS, DECODE_MS = 10_000, 2_000, 20_000, 500
AS_EMULATOR, FAR_ABOVE = 1.05, 1.50
AWAY_MS = 30_000
RATIO_SERIES = "dbts_a1"
WEB = "com.apple.WebKit.WebContent"

# The way each row leads is decision.md §4's: a refutation sends iOS to no page, or to wait for WebKit.
OUTCOMES = {
    1: "a kill of the page kept: K refuted on iOS for this phone; iOS goes to no page, or waits for WebKit",
    2: "a freeze at steps or at the return: K refuted; iOS goes to no page, or waits for WebKit",
    3: "a stall short of a freeze: nothing decided; a second sitting owed",
    4: "painted ≠ decoded: K does not stand on this phone until its cause is named; a fix row",
    5: "too slow on one thread: K refuted; iOS goes to no page, or waits for WebKit (an isolated page)",
    6: "memory far above the emulator's: K refuted; iOS goes to no page, or waits for WebKit",
    7: "as the emulator: K stands on iOS for this phone on every refutation decision.md §4 names",
    8: "between: the phone's ratio replaces the emulator's in decision.md §4; nothing else moves",
}


def lines(path):
    return [json.loads(l) for l in open(path) if l.strip()] if Path(path).exists() else []


def memory(path):
    """The visit's web content peak and its processes' summed peak, in bytes, counting only pids new since the first sample."""
    rows = [l.split(None, 3) for l in open(path)] if Path(path).exists() else []
    rows = [(float(t), int(pid), int(b), name.strip()) for t, pid, b, name in rows]
    if not rows:
        return None
    first = min(t for t, *_ in rows)
    old = {pid for t, pid, *_ in rows if t == first}
    new = [r for r in rows if r[1] not in old]
    web = [r for r in new if WEB in r[3]]
    if not web:
        return {"web": None, "sum": None}
    page = max(web, key=lambda r: r[2])[1]
    at = defaultdict(int)
    for t, _, b, _ in new:
        at[t] += b
    return {"web": max(b for _, p, b, _ in web if p == page), "sum": max(at.values())}


def judged(visit, reports, out):
    """One visit's findings: which of the table's rows 1–4 it holds, and its figures."""
    # A tab Safari restores later says hello again under an old token: only what arrived during the visit counts.
    during = lambda r: "start" not in visit or visit["start"] * 1000 <= r.get("got", visit["start"] * 1000) <= visit["end"] * 1000 + 5000
    mine = [r for r in reports if r.get("token") == visit["token"] and during(r)]
    kinds = defaultdict(list)
    for r in mine:
        kinds[r["kind"]].append(r)
    out = {**visit, "found": set(), "decode": [], "mem": memory(out / visit["memory"])}
    # A kill counts, never void: the shell's note is read before the page's hello.
    if kinds["terminated"]:
        out["found"].add(1)
        return out
    if not kinds["hello"]:
        out["void"] = "the page never said hello"
        return out
    row = (kinds["row"] or [None])[0]
    if len(kinds["hello"]) > 1 or row is None:
        out["found"].add(1)
        return out
    if visit["visit"] == "fill":
        p = row.get("page") or {}
        reads = p.get("readbacks") or []
        n = p.get("n")
        # The page holds a window of decoded frames (iphone-cell.md §Fixtures): a read-back past it never arrived.
        windowed = bool(n) and 0 < (p.get("received") or 0) < n and p.get("fillMs") is not None
        missing = lambda b: windowed and b.get("error") == "never arrived"
        bad = (p.get("inexact") or 0) > 0 or any((b.get("error") and not missing(b)) or (b.get("worst") or 0) > 0 for b in reads)
        whole = n and p.get("exact") == p.get("received") and (windowed or p.get("received") == n) and reads
        if bad or (not p.get("error") and not whole):
            out["found"].add(4)
        elif p.get("error"):
            out["found"].add(2)
        return out
    if row.get("error"):
        out["found"].add(2)
        return out
    back = (kinds["return"] or [None])[0]
    # A step the next one overtook need not be painted; the frame owed when the steps stop must be.
    asks = [row["steps"][-1], row["jump"], *([back["asked"]] if back and back.get("asked") else [])]
    out["skipped"] = sum(s.get("paintedMs") is None for s in row["steps"][:-1])
    if back is None or any(a.get("paintedMs") is None or a["paintedMs"] > PAINT_MS for a in asks) or row["silenceMs"] >= FREEZE_MS:
        out["found"].add(2)
    elif row["silenceMs"] >= STALL_MS:
        out["found"].add(3)
    if back and back.get("error"):
        out["void"] = f"the return: {back['error']}"
    elif back and back.get("awayMs", 0) < AWAY_MS:
        out["void"] = f"away {back['awayMs'] / 1000:.1f} s, under {AWAY_MS / 1000:.0f}"
    untaken = sum(not s.get("taken", True) for s in row["steps"])
    if untaken:
        out["void"] = f"{untaken} step(s) the page did not take"
    out["decode"] = [a["decodeMs"] for a in [*row["steps"], *asks[1:]] if isinstance(a.get("decodeMs"), (int, float))]
    out["silenceMs"] = row["silenceMs"]
    return out


def verdict(visits, phone=True):
    """The table's rows that hold, read on the app arm, and the first of them; Safari's beside it. Rows 5–8 only on a phone."""
    holds = {}
    by_arm = defaultdict(list)
    for v in visits:
        by_arm[v["arm"]].append(v)
    for k in (1, 2, 3, 4):
        app = [v for v in by_arm["app"] if k in v["found"]]
        if app:
            holds[k] = f"{len(app)} visit(s) of the app; Safari {sum(k in v['found'] for v in by_arm['safari'])}"
    app_decode = [d for v in by_arm["app"] for d in v["decode"]]
    if not phone:
        return holds, min(holds) if holds else None, None, app_decode
    if app_decode and statistics.median(app_decode) > DECODE_MS:
        holds[5] = f"median {statistics.median(app_decode):.1f} ms a frame"
    ratios = []
    fills = {(v["series"], v["round"], v["arm"]): v for v in visits if v["visit"] == "fill" and not v["found"] & {1}}
    for (series, rnd, arm), v in fills.items():
        s = fills.get((series, rnd, "safari"))
        if arm == "app" and series == RATIO_SERIES and s and (v["mem"] or {}).get("web") and (s["mem"] or {}).get("web"):
            ratios.append(v["mem"]["web"] / s["mem"]["web"])
    ratio = statistics.median(ratios) if ratios else None
    if ratio is not None:
        k = 6 if ratio > FAR_ABOVE else 7 if ratio <= AS_EMULATOR else 8
        if k != 7 or not holds:
            holds[k] = f"the page kept's web content peak ÷ Safari's, median of {len(ratios)}: {ratio:.2f} ×"
    first = min(holds) if holds else None
    return holds, first, ratio, app_decode


def xctrace(trace):
    """Activity Monitor's process table, whichever of its columns holds the footprint; refs resolved as xctrace writes them."""
    toc = subprocess.run(["xcrun", "xctrace", "export", "--input", trace, "--toc"], capture_output=True, text=True, check=True).stdout
    schema = next(s for s in re.findall(r'schema="([^"]+)"', toc) if "activity-monitor-process" in s)
    xml = subprocess.run(["xcrun", "xctrace", "export", "--input", trace, "--xpath",
                          f'/trace-toc/run[@number="1"]/data/table[@schema="{schema}"]'], capture_output=True, text=True, check=True).stdout
    root = ET.fromstring(xml)
    cols = [c.findtext("mnemonic") for c in root.iter("col")]
    pick = lambda *keys: next(i for k in keys for i, c in enumerate(cols) if k in c)
    t_at, p_at, m_at = pick("start", "time"), pick("process"), pick("footprint", "resident", "memory")
    seen = {}
    for row in root.iter("row"):
        cells = []
        for el in row:
            if "ref" in el.attrib:
                el = seen[el.attrib["ref"]]
            for sub in el.iter():
                if "id" in sub.attrib:
                    seen[sub.attrib["id"]] = sub
            cells.append(el)
        proc = cells[p_at].attrib.get("fmt", "")
        m = re.match(r"(.*) \((\d+)\)$", proc)
        if m and (cells[m_at].text or "").strip().isdigit():
            print(int(cells[t_at].text) / 1e9, m[2], cells[m_at].text.strip(), m[1])


def jetsam(folder):
    """Each JetsamEvent report the phone kept (a header line, then the body): the arms' processes it names with a reason."""
    for path in sorted(Path(folder).glob("JetsamEvent*")) if Path(folder).is_dir() else []:
        body = json.loads(path.read_text().split("\n", 1)[1])
        named = [p for p in body.get("processes", []) if p.get("reason") and re.search(r"WebContent|Shell|MobileSafari", p.get("name", ""))]
        yield path.name, [f"{p['name']} ({p['reason']})" for p in named]


def report(out):
    visits = [judged(v, lines(out / "reports.jsonl"), out) for v in lines(out / "visits.jsonl")]
    phone = all(v["device"] == "phone" for v in visits)
    if not phone:
        print("Not a phone's run: behaviour only; no time or memory below is a phone's.")
    print("| series | round | arm | visit | found | web content peak MB | arm's sum MB | decode ms (median) | longest silence s | void |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    mb = lambda b: f"{b / 1e6:.0f}" if b else "–"
    for v in visits:
        m = v["mem"] or {}
        dec = f"{statistics.median(v['decode']):.1f}" if v["decode"] else "–"
        sil = f"{v['silenceMs'] / 1000:.2f}" if "silenceMs" in v else "–"
        print(f"| {v['series']} | {v['round']} | {v['arm']} | {v['visit']} | {','.join(map(str, sorted(v['found']))) or '–'} "
              f"| {mb(m.get('web'))} | {mb(m.get('sum'))} | {dec} | {sil} | {v.get('void', '')} |")
    for name, killed in jetsam(out / "jetsam"):
        print(f"jetsam report {name}: {', '.join(killed) or 'none of the arms named'}")
    holds, first, ratio, _ = verdict([v for v in visits if "void" not in v or 1 in v["found"]], phone)
    for k in sorted(holds):
        print(f"row {k} holds: {holds[k]}")
    if not phone:
        print("rows 5–8: not a phone's: not read")
    if first:
        print(f"verdict: row {first}, {OUTCOMES[first]}")
    else:
        print("verdict: none reached (no row of the table holds on the counted visits)" if phone else "verdict: none of rows 1–4 reached")


if __name__ == "__main__":
    xctrace(sys.argv[2]) if sys.argv[1] == "--xctrace" else report(Path(sys.argv[1]))
