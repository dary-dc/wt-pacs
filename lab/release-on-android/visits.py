#!/usr/bin/env python3
"""The product's viewer driven over DevTools through the visits of docs/client/evidence/release-on-an-android-emulator.md:
a cold open, a jump and a scroll in each preset, the fallback with UDP dropped and back, Wi-Fi lost and back. Each visit
is one JSON row of what the page showed, and each check a pass or a fail; behaviour only, no time is read. Standard library only.

  visits.py plan --seed S --rounds R --arms A,B[,C] [--desktop-arm C]   the units in their seeded order, one JSON a line
  visits.py unit --port P --origin URL --unit JSON --out rows.jsonl [--adb ADB] [--udp-off CMD --udp-on CMD --ws-count CMD]
  visits.py read rows.jsonl                                              each check's passes by arm and scenario
"""
import argparse
import json
import random
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phone"))
import devtools  # noqa: E402

PRESETS = ("on-demand", "nearby", "wider", "whole-series")
SCENARIOS = ("cold", *(f"jump-scroll:{p}" for p in PRESETS), "fallback", "wifi:nearby", "wifi:on-demand")
EMULATOR_ONLY = ("wifi:nearby", "wifi:on-demand")
OPEN_S, FILL_S, PROBE_S = 120, 300, 60
SCROLL_STEPS, SCROLL_MS = 40, 106
WIFI_SLICE_MS, WIFI_SLICES = 400, 150
# Seconds after the scroll starts, Wi-Fi off and on twice: network-change §7's schedule, repeated.
WIFI_SWITCH = ((8, "disable"), (20, "enable"), (32, "disable"), (44, "enable"))

SEEN = r"""(() => {
  const seen = (globalThis.__visit = { painted: [], errors: [], scrolled: null });
  addEventListener("error", (e) => seen.errors.push(`uncaught: ${e.message}`));
  addEventListener("unhandledrejection", (e) => seen.errors.push(`unhandled: ${e.reason?.message ?? e.reason}`));
  document.addEventListener("readystatechange", () => {
    const number = document.getElementById("number");
    if (!number || seen.watching) return;
    seen.watching = true;
    // client/viewer/screen.js numberOf: " · …" until the frame under the hand is painted.
    new MutationObserver(() => {
      const m = /^(\d+) \/ \d+$/.exec(number.textContent);
      if (m && seen.painted.at(-1) !== Number(m[1]) - 1) seen.painted.push(Number(m[1]) - 1);
    }).observe(number, { childList: true, characterData: true, subtree: true });
  });
})()"""

STATE_JS = r"""(() => {
  const t = (id) => document.getElementById(id)?.textContent ?? null;
  const slider = document.getElementById("slice");
  return { number: t("number"), status: t("status"), mark: document.getElementById("mark")?.className ?? null, markText: t("mark"),
           n: slider ? Number(slider.max) + 1 : null, painted: __visit.painted, errors: __visit.errors, scrolled: __visit.scrolled };
})()"""

SCROLL_JS = r"""((slices, everyMs) => {
  const slider = document.getElementById("slice");
  __visit.scrolled = false;
  (async () => {
    const t0 = performance.now();
    for (const [k, i] of slices.entries()) {
      const wait = t0 + k * everyMs - performance.now();
      if (wait > 0) await new Promise((r) => setTimeout(r, wait));
      slider.value = String(i);
      slider.dispatchEvent(new Event("input"));
    }
    __visit.scrolled = true;
  })();
  return true;
})(%s, %d)"""

HOSTS_JS = r"""new Promise((resolve) => {
  const open = indexedDB.open("wt-pacs.over-websocket");
  open.onerror = () => resolve({ error: String(open.error) });
  open.onsuccess = () => {
    const db = open.result;
    if (!db.objectStoreNames.contains("hosts")) return resolve({});
    const all = {}, store = db.transaction("hosts").objectStore("hosts"), cursor = store.openCursor();
    cursor.onsuccess = () => { const c = cursor.result; if (!c) return resolve(all); all[c.key] = true; c.continue(); };
    cursor.onerror = () => resolve({ error: String(cursor.error) });
  };
})"""


def plan(seed, rounds, arms, desktop_arms=(), scenarios=SCENARIOS):
    """Every arm's scenarios once a round, the round's units shuffled by `seed`; a desktop arm has no Wi-Fi to lose."""
    out = []
    for r in range(rounds):
        units = [{"round": r, "arm": a, "scenario": s} for a in arms for s in scenarios
                 if not (a in desktop_arms and s in EMULATOR_ONLY)]
        random.Random(f"{seed}:{r}").shuffle(units)
        out += units
    return out


def parse_status(text):
    """The status line's counts: client/viewer/viewer.js status()."""
    counts = re.search(r"received (\d+), exact (\d+), not exact (\d+), no digest (\d+)", text or "")
    out = {"received": None, "exact": None, "inexact": None, "unchecked": None, "filled": bool(re.search(r"· fill \d+ ms", text or "")),
           "error": None}
    if counts:
        out.update(zip(("received", "exact", "inexact", "unchecked"), map(int, counts.groups())))
    if text and "error: " in text:
        out["error"] = text[text.index("error: "):]
    return out


def exact_all(s):
    return s["received"] is not None and s["received"] > 0 and s["exact"] == s["received"] and s["inexact"] == 0 and s["unchecked"] == 0


class Tab:
    """One visit's tab: opened blank, the watch installed, then navigated, so the watch runs before the page's scripts."""

    def __init__(self, port, adb):
        self.port, self.adb = port, adb
        for t in devtools.tabs(port):
            close(port, t["id"])
        target = devtools.open_tab(port, "about:blank", adb)
        self.id = target["id"]
        self.page = devtools.Page(target["webSocketDebuggerUrl"])
        self.page.call("Runtime.enable")
        self.page.call("Page.enable")
        self.page.call("Page.addScriptToEvaluateOnNewDocument", source=SEEN)

    def go(self, url):
        self.page.call("Page.navigate", url=url)

    def eval(self, expr, patience_s=10.0):
        until = time.monotonic() + patience_s
        while True:
            try:
                return devtools.evaluate(self.page, expr)
            except RuntimeError as e:
                if time.monotonic() > until:
                    raise
                if "__visit" not in str(e) and "context" not in str(e):
                    raise
                time.sleep(0.3)

    def state(self):
        return self.eval(STATE_JS)

    def until(self, done, seconds):
        """The page's state once `done(state)` holds, polled every half second; None at `seconds`."""
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            s = self.state()
            if s and done(s):
                return s
            time.sleep(0.5)
        return None

    def console_errors(self):
        out = []
        for m in self.page.events:
            p = m.get("params", {})
            if m.get("method") == "Runtime.exceptionThrown":
                d = p.get("exceptionDetails", {})
                out.append(d.get("exception", {}).get("description", d.get("text", "")))
            elif m.get("method") == "Runtime.consoleAPICalled" and p.get("type") == "error":
                out.append(" ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", [])))
        return [e[:400] for e in out]

    def close(self):
        close(self.port, self.id)


def close(port, target):
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/json/close/{target}", timeout=10).read()
    except OSError:
        pass


def wipe(port, adb, origin):
    """The origin's storage and the browser's HTTP cache gone, so the next open is cold."""
    tab = Tab(port, adb)
    tab.page.call("Storage.clearDataForOrigin", origin=origin, storageTypes="all")
    tab.page.call("Network.clearBrowserCache")
    tab.close()


def painted(i):
    return lambda s: s["number"] == f"{i + 1} / {s['n']}"


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120).stdout.strip()


def finish(tab, row, fill_wanted):
    """The fill's end awaited where the preset fills, then the page's last state and its checks."""
    s = tab.until(lambda s: parse_status(s["status"])["filled"], FILL_S) if fill_wanted else None
    s = s or tab.state()
    st = parse_status(s["status"])
    row.update(status=s["status"], painted=s["painted"], page_errors=s["errors"], console_errors=tab.console_errors(), counts=st)
    row["checks"].update({"exact_all": exact_all(st), "no_error": st["error"] is None and not s["errors"]})
    if fill_wanted:
        row["checks"]["fill_ended"] = st["filled"]
    return s


def open_visit(port, adb, url, row):
    tab = Tab(port, adb)
    tab.go(url)
    first = tab.until(lambda s: s["n"] and painted(0)(s), OPEN_S)
    row["checks"]["first_picture"] = first is not None
    return tab, first


def visit_cold(a, row):
    tab, first = open_visit(a.port, a.adb, f"{a.origin}/", row)
    finish(tab, row, fill_wanted=True)
    tab.close()


def visit_jump_scroll(a, row, preset):
    tab, first = open_visit(a.port, a.adb, f"{a.origin}/?preset={preset}", row)
    if first:
        n = first["n"]
        j = 3 * n // 4
        tab.eval(SCROLL_JS % (json.dumps([j]), 0))
        row["checks"]["jump_painted"] = tab.until(painted(j), OPEN_S) is not None
        slices = list(range(j - 1, j - 1 - SCROLL_STEPS, -1))
        tab.eval(SCROLL_JS % (json.dumps(slices), SCROLL_MS))
        tab.until(lambda s: s["scrolled"], OPEN_S)
        row["checks"]["scroll_end_painted"] = tab.until(painted(slices[-1]), OPEN_S) is not None
        row["jump"], row["scroll"] = j, [slices[0], slices[-1]]
    finish(tab, row, fill_wanted=preset != "on-demand")
    tab.close()


def visit_wifi(a, row, preset):
    before = int(sh(a.ws_count) or 0)
    tab, first = open_visit(a.port, a.adb, f"{a.origin}/?preset={preset}", row)
    row["switches"] = []
    if first:
        slices = list(range(1, min(first["n"], WIFI_SLICES + 1)))
        tab.eval(SCROLL_JS % (json.dumps(slices), WIFI_SLICE_MS))
        t0 = time.monotonic()
        for at, what in WIFI_SWITCH:
            time.sleep(max(0.0, t0 + at - time.monotonic()))
            subprocess.run([a.adb, "shell", "svc", "wifi", what], check=True, timeout=60)
            row["switches"].append(what)
        tab.until(lambda s: s["scrolled"], OPEN_S)
        row["checks"]["scroll_end_painted"] = tab.until(painted(slices[-1]), OPEN_S) is not None
        row["scroll"] = [slices[0], slices[-1]]
    row["wifi_after"] = sh(f"{a.adb} shell cmd wifi status | head -1")
    finish(tab, row, fill_wanted=preset != "on-demand")
    tab.close()
    row["websocket_sessions"] = settled(lambda: int(sh(a.ws_count) or 0)) - before
    row["checks"]["over_webtransport"] = row["websocket_sessions"] == 0


def visit_fallback(a, rows, base):
    """Three visits, storage kept between them: UDP dropped, then back twice; the host remembered, then forgotten."""
    for k, udp in enumerate(("dropped", "back", "back")):
        sh(a.udp_off if udp == "dropped" else a.udp_on)
        row = {**base, "visit": k + 1, "udp": udp, "checks": {}}
        before = int(sh(a.ws_count) or 0)
        tab, first = open_visit(a.port, a.adb, f"{a.origin}/", row)
        finish(tab, row, fill_wanted=True)
        # Both writes are left unawaited by the downloader: client/transport/downloader.js dialEither, probe.
        hosts = wait_hosts(tab, (bool, lambda h: h == {}, lambda h: True)[k], PROBE_S)
        row["remembered"] = sorted(hosts) if isinstance(hosts, dict) else hosts
        tab.close()
        row["websocket_sessions"] = settled(lambda: int(sh(a.ws_count) or 0)) - before
        row["checks"].update({1: {"over_websocket": row["websocket_sessions"] > 0, "remembered": bool(hosts) and "error" not in hosts},
                              2: {"forgotten": hosts == {}},
                              3: {"over_webtransport": row["websocket_sessions"] == 0}}[k + 1])
        rows.append(row)
    sh(a.udp_on)


def settled(read, every_s=2.0, most_s=20.0):
    """nginx logs a WebSocket when it closes, so the count is read once the closed tab's line has landed."""
    end, last = time.monotonic() + most_s, None
    while True:
        time.sleep(every_s)
        now = read()
        if now == last or time.monotonic() > end:
            return now
        last = now


def wait_hosts(tab, done, seconds):
    end = time.monotonic() + seconds
    while True:
        h = tab.eval(HOSTS_JS)
        if done(h) or time.monotonic() > end:
            return h
        time.sleep(1)


def unit(a):
    u = json.loads(a.unit)
    base = {**u, "browser": "emulator" if a.adb else "desktop"}
    wipe(a.port, a.adb, a.origin)
    rows = []
    try:
        s = u["scenario"]
        if s == "fallback":
            visit_fallback(a, rows, base)
        else:
            row = {**base, "visit": 1, "checks": {}}
            rows.append(row)
            kind, _, preset = s.partition(":")
            {"cold": lambda: visit_cold(a, row), "jump-scroll": lambda: visit_jump_scroll(a, row, preset),
             "wifi": lambda: visit_wifi(a, row, preset)}[kind]()
    except Exception as e:  # a unit the driver could not finish is void, reported, not rerun
        rows.append({**base, "void": f"{type(e).__name__}: {e}"[:500]})
        if a.adb:
            sh(f"{a.adb} shell svc wifi enable")
        if a.udp_on:
            sh(a.udp_on)
    with open(a.out, "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    for r in rows:
        bad = [k for k, v in r.get("checks", {}).items() if not v]
        print(f"{r['round']} {r['arm']} {r['scenario']} v{r.get('visit', '-')}: "
              f"{r.get('void') or ('pass' if not bad else 'FAIL ' + ','.join(bad))}", flush=True)


def read(path):
    """Per arm, scenario and check: passes of runs; then every fail and void named."""
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    table, notes = {}, []
    for r in rows:
        if "void" in r:
            notes.append(f"void: round {r['round']} {r['arm']} {r['scenario']}: {r['void']}")
            continue
        for check, ok in r["checks"].items():
            k = (r["arm"], r["scenario"], r.get("visit", 1), check)
            p, t = table.get(k, (0, 0))
            table[k] = (p + bool(ok), t + 1)
            if not ok:
                notes.append(f"fail: round {r['round']} {r['arm']} {r['scenario']} visit {r.get('visit', 1)} {check}: "
                             f"{(r.get('counts') or {}).get('error') or r.get('page_errors') or r.get('status', '')[:160]}")
    for (arm, scen, v, check), (p, t) in sorted(table.items(), key=lambda kv: tuple(map(str, kv[0]))):
        print(f"{arm:16} {scen:24} v{v} {check:20} {p}/{t}")
    print("\n".join(notes))


def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("plan")
    pl.add_argument("--seed", required=True)
    pl.add_argument("--rounds", type=int, default=3)
    pl.add_argument("--arms", required=True)
    pl.add_argument("--desktop-arm", action="append", default=[])
    pl.add_argument("--scenario", action="append", choices=SCENARIOS, help="these only; default every one")
    un = sub.add_parser("unit")
    un.add_argument("--port", type=int, required=True)
    un.add_argument("--origin", required=True)
    un.add_argument("--unit", required=True)
    un.add_argument("--out", required=True)
    un.add_argument("--adb")
    un.add_argument("--udp-off", default="")
    un.add_argument("--udp-on", default="")
    un.add_argument("--ws-count", default="echo 0")
    rd = sub.add_parser("read")
    rd.add_argument("rows")
    a = p.parse_args(argv)
    if a.cmd == "plan":
        for u in plan(a.seed, a.rounds, a.arms.split(","), a.desktop_arm, a.scenario or SCENARIOS):
            print(json.dumps(u))
    elif a.cmd == "unit":
        if a.origin != urllib.parse.urlsplit(a.origin)._replace(path="", query="", fragment="").geturl():
            raise SystemExit(f"--origin {a.origin}: scheme://host[:port] only")
        unit(a)
    else:
        read(a.rows)


if __name__ == "__main__":
    main()
