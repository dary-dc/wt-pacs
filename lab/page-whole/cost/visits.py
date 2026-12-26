"""Each visit's arm proved or voided, its cost, and the decision: visits.py OUT SERIES.sbnd > OUT/rows.jsonl, the verdict on stderr.

OUT holds server.log and <round>-<arm>/ as run.sh leaves them. docs/app/evidence/page-whole-phone-cost.md
"""
import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app-client-cost"))
import costs  # noqa: E402

ARMS = ("relay", "own", "chrome", "compose")
NATIVE, WEB = "wt-pacs/1", "h3"
WANTS = {"relay": NATIVE, "own": WEB, "chrome": WEB, "compose": NATIVE}
OTHER_SHARE = 0.05
ANSI = re.compile(r"\x1b\[[0-9;]*m")
OPENED = re.compile(r"^(\S+Z) .*?(WebSocket session opened|session opened)(.*)$")
FIELD = re.compile(r"(\w+)=(\S+)")
RELAY_LINE = re.compile(r"^\d+\.\d+ session \d+ ", re.M)


def sessions(server_log: str) -> list:
    """The server's `session opened` lines: when (Unix seconds), the kind (its ALPN, or `ws`) and the peer's address."""
    found = []
    for line in server_log.splitlines():
        m = OPENED.match(ANSI.sub("", line))
        if not m:
            continue
        fields = dict(FIELD.findall(m.group(3)))
        peer = fields.get("peer") or fields.get("reader") or ""
        host = peer.rpartition(":")[0] if fields.get("peer") else peer
        at = datetime.fromisoformat(m.group(1).replace("Z", "+00:00")).timestamp()
        kind = "ws" if m.group(2).startswith("WebSocket") else fields.get("alpn", "")
        found.append({"at": at, "kind": kind, "peer": host.strip("[]").removeprefix("::ffff:")})
    return found


def netdev(text: str) -> dict:
    """`/proc/net/dev`'s received bytes by interface."""
    got = {}
    for line in text.splitlines():
        name, sep, rest = line.partition(":")
        if sep and rest.split() and rest.split()[0].isdigit():
            got[name.strip()] = int(rest.split()[0])
    return got


def relay_opened(log: str, t0: float, t1: float) -> int:
    """Page sessions the app's own relay carried over QUIC in [t0, t1]: those opened less those sent over WebSocket."""
    def stamped(line):
        head = line.split(" ", 1)[0]
        return head.replace(".", "", 1).isdigit() and t0 <= float(head) <= t1
    lines = [line for line in log.splitlines() if stamped(line)]
    return sum(" opened, " in line for line in lines) - sum("over the server's WebSocket" in line for line in lines)


def read(d: Path, name: str) -> str:
    return (d / name).read_text(errors="replace") if (d / name).exists() else ""


def proof(arm: str, d: Path, all_sessions: list, series_bytes: int, emulator: bool) -> list:
    """The proof's lines the visit fails, each named; none, the visit is the arm it says."""
    visit = json.loads(read(d, "visit.json") or "{}")
    t0, t1 = visit.get("t0", 0), visit.get("t1", 0)
    seen = [s for s in all_sessions if t0 <= s["at"] <= t1]
    kinds = {s["kind"] for s in seen}
    failed = []
    if WANTS[arm] not in kinds:
        failed.append(f"1: no {WANTS[arm]} session at the server")
    if kinds - {WANTS[arm]}:
        failed.append(f"1: other sessions at the server: {sorted(kinds - {WANTS[arm]})}")
    phone = read(d, "wifi-address.txt").strip()
    if not emulator and (not phone or any(s["peer"] != phone for s in seen)):
        failed.append(f"2: a session not from the phone's Wi-Fi address {phone or '(none)'}: {sorted({s['peer'] for s in seen})}")
    before, after = netdev(read(d, "netdev-before.txt")), netdev(read(d, "netdev-after.txt"))
    rx = {i: after[i] - before.get(i, 0) for i in after if i != "lo"}
    wifi = rx.get(visit.get("wifi", "wlan0"), 0)
    if wifi < series_bytes:
        failed.append(f"2: {wifi} B over Wi-Fi, under the series' {series_bytes}")
    for name, got in rx.items():
        if name != visit.get("wifi", "wlan0") and got >= OTHER_SHARE * series_bytes:
            failed.append(f"2: {got} B over {name}")
    for when in ("before", "after"):
        if read(d, f"reverse-{when}.txt").strip():
            failed.append(f"3: adb reverse {when} the visit: {read(d, f'reverse-{when}.txt').strip()}")
        if read(d, f"host-relays-{when}.txt").strip():
            failed.append(f"3: a relay on the laptop {when} the visit")
    if arm in ("relay", "own"):
        listening = json.loads(read(d, "listening.json") or "[]")
        relay_port = [p for p in listening if p != 47200]
        carried = relay_opened(read(d, "relay.log"), t0, t1)
        native = sum(s["kind"] == NATIVE for s in seen)
        if arm == "relay" and (not relay_port or carried < 1 or carried != native):
            failed.append(f"4: the app's relay: ports {relay_port}, {carried} sessions carried, {native} at the server")
        if arm == "own" and (relay_port or RELAY_LINE.search(read(d, "relay.log"))):
            failed.append(f"4: a relay in the app: ports {relay_port}")
    return failed


def udp(text: str) -> dict:
    """The app's UDP sockets its main process holds (`udp.txt`), by remote: connected to a peer, or not connected."""
    held = set(re.findall(r"socket:\[(\d+)\]", text))
    rows = [f for f in (line.split() for line in text.splitlines()) if len(f) > 9 and ":" in f[1] and f[9] in held]
    return {"connected": sum(not f[2].endswith(":0000") for f in rows),
            "unconnected": sum(f[2].endswith(":0000") for f in rows)}


def first_ms(result) -> int | None:
    """The page's own `first picture N ms`, else Compose's `first_ms`."""
    page = (result or {}).get("page") or {}
    m = re.search(r"first picture (\d+) ms", page.get("status") or "")
    return int(m.group(1)) if m else (result or {}).get("first_ms")


def rows(out: Path, series_bytes: int):
    all_sessions = sessions(read(out, "server.out") + read(out, "server.log"))
    emulator = read(out, "device-arms.txt").find("emulator=1") >= 0
    verdicts = {}
    for line in read(out, "compose-verdict.jsonl").splitlines():
        if line.startswith("{"):
            v = json.loads(line)
            verdicts[v.get("visit", "").split("-")[0]] = v.get("pass") is True
    visits = [d for d in out.glob("*-*") if d.name.partition("-")[0].isdigit() and d.name.partition("-")[2] in ARMS]
    for d in sorted(visits, key=lambda d: (int(d.name.partition("-")[0]), d.name)):
        rnd, _, arm = d.name.partition("-")
        before = {p["pid"] for s in costs.read_samples(d / "before.jsonl") for p in s["procs"]}
        samples = costs.arms_own(costs.read_samples(d / "samples.jsonl"), before)
        visit = json.loads(read(d, "visit.json"))
        result = visit.get("result")
        exact = verdicts.get(rnd, False) if arm == "compose" else costs.exact_page(result)
        killed = costs.kills(read(d, "events.txt"), samples, result)
        void = [] if killed else proof(arm, d, all_sessions, series_bytes, emulator) + ([] if exact else ["not exact"])
        yield {"round": int(rnd), "arm": arm, "counted": not void and not killed, "killed": killed, "void": void,
               "first_ms": first_ms(result), "udp": udp(read(d, "udp.txt")), **{k: v for k, v in visit.items() if k != "result"}, **costs.cost(samples)}


def ratios(all_rows: list, over: str) -> dict:
    """Per measure, (a) and the others over `over`, in the rounds where both visits counted: median and range."""
    by = {(r["round"], r["arm"]): r for r in all_rows if r["counted"]}
    found = {}
    for arm in (a for a in ARMS if a != over):
        for m in costs.MEASURES:
            rs = [by[(n, arm)][m] / by[(n, over)][m] for n in sorted({n for n, _ in by})
                  if (n, arm) in by and (n, over) in by and by[(n, over)][m]]
            found[f"{arm}/{over} {m}"] = {"rounds": len(rs), "median": round(statistics.median(rs), 3) if rs else None,
                                         "range": [round(min(rs), 3), round(max(rs), 3)] if rs else None}
    return found


def decision(all_rows: list, by_compose: dict, by_chrome: dict) -> str:
    """§The decision's table, read in its order."""
    if any(r["arm"] == "relay" and r["killed"] for r in all_rows):
        return "refutes: a kill of the page kept over our transport"
    floor = by_compose["relay/compose peak_kb"]["median"]
    browser = [by_chrome[f"relay/chrome {m}"]["median"] for m in ("peak_kb", "cpu_ticks")]
    if floor is None or None in browser:
        return "none: a ratio has no counted round"
    if floor > 2.5:
        return f"refutes: {floor} x Compose's PSS at peak, above 2.5 x"
    if max(browser) > 1.5:
        return f"refutes: {max(browser)} x Chrome's, above 1.5 x"
    return "stands"


def main(out: str, sbnd: str) -> None:
    series_bytes = Path(sbnd).stat().st_size
    all_rows = list(rows(Path(out), series_bytes))
    for r in all_rows:
        print(json.dumps(r))
    by_compose, by_chrome, by_own = (ratios(all_rows, a) for a in ("compose", "chrome", "own"))
    print(json.dumps({
        "void": {f"{r['round']}-{r['arm']}": r["void"] for r in all_rows if r["void"]},
        "killed": [f"{r['round']}-{r['arm']}" for r in all_rows if r["killed"]],
        "decision": decision(all_rows, by_compose, by_chrome),
        "over_compose": by_compose, "over_chrome": by_chrome, "over_own": by_own,
    }, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])
