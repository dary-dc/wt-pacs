"""A reader's visit to the viewer in one browser, step by step, each step a pass or a fail by name: one JSON row a visit.
The browser through its WebDriver, Chrome's DevTools or WebKit's inspector; behaviour only, no time read as a reader's.
docs/queue/DEPLOY-BROWSERS/page.md on claude/work-ledger holds the steps and what each claims.

  reader.py --arm NAME --driver webdriver:chrome|webdriver:firefox|webdriver:safari|devtools:PORT|webkit:UDID
            --page URL --ws-page URL --drop CMD --restore CMD --out rows.jsonl
            [--ws-before CMD --ws-after CMD] [--kept CMD] [--lab] [--candidate] [--frames 40]
  --kept: a command printing how many visit reports the server keeps; the report steps run only with it.
  --lab: the page's own check (?check=1) as well, where the host serves lab/.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phone"))
import devtools  # noqa: E402

SHOWN_S = 45
CHECK_S = 180
AWAY_S = 10
STATE = """(() => { const el = (id) => document.getElementById(id); return {
  number: el("number")?.textContent ?? null, status: el("status")?.textContent ?? null, quality: el("quality")?.textContent ?? null,
  lossless: el("lossless") ? !el("lossless").hidden : null, ask: el("ask") ? !el("ask").hidden : null,
  notice: el("notice")?.textContent ?? null, path: location.pathname + location.search,
  listed: [...document.querySelectorAll("a[href*='series=']")].map((a) => a.getAttribute("href")),
  webTransport: typeof WebTransport, ua: navigator.userAgent, visibility: document.visibilityState }; })()"""
# What a visit leaves on the origin, wiped before the next: a first-time reader's state on a reused profile.
WIPE = """(async () => { localStorage.clear(); sessionStorage.clear();
  for (const d of (await indexedDB.databases?.()) ?? []) indexedDB.deleteDatabase(d.name);
  const root = await navigator.storage?.getDirectory?.().catch(() => null);
  if (root) for await (const name of root.keys()) await root.removeEntry(name, { recursive: true }).catch(() => {});
  globalThis.__wiped = true; })()"""
# The page's beacons counted where they leave: a server keeps no report from a WebDriver visit, by design
# (`from: automated`, server/src/transport/reports.rs `wanted`).
# Firefox's WebDriver scripts may not reach the page's own `navigator`: the browser's resource timing of beacons too.
BEACONS = """(() => { if (!globalThis.__beacons) { globalThis.__beacons = [];
  const send = navigator.sendBeacon.bind(navigator);
  navigator.sendBeacon = (to, body) => (globalThis.__beacons.push(String(to)), send(to, body)); }
  const timed = performance.getEntriesByType("resource").filter((e) => e.initiatorType === "beacon" || e.name.endsWith("/visit-report")).length;
  return Math.max(globalThis.__beacons.length, timed); })()"""
KEY = 'dispatchEvent(new KeyboardEvent("keydown", { key: %s, bubbles: true, cancelable: true }))'


def http_json(method, url, body=None, timeout=240):
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {url}: {e.code} {e.read().decode()[:300]}") from None


class WebDriver:
    """macOS's Chrome, Firefox or Safari through a W3C WebDriver already listening on PORT."""
    PORTS = {"chrome": 4444, "firefox": 4446, "safari": 4445}

    def __init__(self, browser, spki):
        self.base = f"http://127.0.0.1:{self.PORTS[browser]}"
        caps = {"safari": {"browserName": "safari"},
                "firefox": {"browserName": "firefox", "moz:firefoxOptions": {"prefs": {"security.enterprise_roots.enabled": True}}},
                "chrome": {"browserName": "chrome", "goog:chromeOptions": {"args": [
                    f"--ignore-certificate-errors-spki-list={spki}", "--no-first-run", "--no-default-browser-check"]}}}[browser]
        v = http_json("POST", f"{self.base}/session", {"capabilities": {"alwaysMatch": caps}})["value"]
        self.sid, self.version = v["sessionId"], f"{browser} {v['capabilities'].get('browserVersion')}"

    def do(self, method, path, body=None):
        return http_json(method, f"{self.base}/session/{self.sid}{path}", body)["value"]

    def go(self, url):
        self.do("POST", "/url", {"url": url})

    def js(self, expr):
        return self.do("POST", "/execute/sync", {"script": f"return {expr};", "args": []})

    def hide(self, seconds):
        mine = self.do("GET", "/window")
        other = self.do("POST", "/window/new", {"type": "tab"})["handle"]
        self.do("POST", "/window", {"handle": other})
        self.go("about:blank")
        time.sleep(seconds)
        self.do("DELETE", "/window")
        self.do("POST", "/window", {"handle": mine})

    def close(self):
        self.do("DELETE", "")


class DevTools:
    """Chrome on the Android emulator through adb's DevTools forward on PORT; hidden by the home screen."""

    def __init__(self, port):
        self.port = port
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=10) as r:
            self.version = json.load(r).get("Browser")
        self.target = devtools.open_tab(port, "about:blank", "adb")
        self.page = devtools.Page(self.target["webSocketDebuggerUrl"])
        self.page.call("Page.enable")

    def navigations(self):
        """The top frame's loads since the last call, by URL: a load the reader did not ask for is a reload."""
        seen = [e["params"]["frame"]["url"] for e in self.page.events
                if e.get("method") == "Page.frameNavigated" and not e["params"]["frame"].get("parentId")]
        self.page.events.clear()
        return seen

    def go(self, url):
        self.page.call("Page.navigate", url=url)

    def js(self, expr):
        return devtools.evaluate(self.page, expr)

    def hide(self, seconds):
        if not os.environ.get("ANDROID_SERIAL") and "Android" not in (self.version or "") and "Mobile" not in (self.js("navigator.userAgent") or ""):
            other = devtools.open_tab(self.port, "about:blank")
            time.sleep(seconds)
            urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/close/{other['id']}", timeout=10).close()
            urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/activate/{self.target['id']}", timeout=10).close()
            return
        subprocess.run(["adb", "shell", "input", "keyevent", "KEYCODE_HOME"], check=True)
        time.sleep(seconds)
        subprocess.run(["adb", "shell", "am", "start", "-n", "com.android.chrome/com.google.android.apps.chrome.Main"],
                       check=True, stdout=subprocess.DEVNULL)
        time.sleep(1)

    def close(self):
        urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/close/{self.target['id']}", timeout=10).close()


class WebKit:
    """Safari on a booted iOS simulator through ios_webkit_debug_proxy (its device on 9222), one tab navigated in
    place; hidden by another app. Since iOS 13 the inspector speaks to a page's target: each message is wrapped in
    Target.sendMessageToTarget, and a navigation may give the page a new target."""

    def __init__(self, udid):
        self.udid, self.version, self.ws, self.origin = udid, f"safari {os.environ.get('IOS_SAFARI', '?')}", None, None
        self.target, self.n, self.want = None, 0, None

    def _attach(self, within_s=60):
        until = time.monotonic() + within_s
        exact_until = time.monotonic() + 20
        while time.monotonic() < until:
            try:
                with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=5) as r:
                    pages = [p for p in json.load(r) if p.get("webSocketDebuggerUrl")]
            except (OSError, ValueError):
                pages = []
            # A relaunched Safari restores the tabs of earlier visits: the page asked for first, then its origin's.
            page = next((p for p in pages if p.get("url") == self.want), None)
            if page is None and time.monotonic() > exact_until:
                page = next((p for p in pages if self.origin and p.get("url", "").startswith(self.origin)), pages[0] if pages else None)
            if page:
                ws = page["webSocketDebuggerUrl"]
                if self.ws:
                    self.ws.sock.close()
                self.ws = devtools.WebSocket(ws if ws.startswith("ws") else f"ws://{ws}")
                self.target, self.n = None, 0
                self._target(5)
                return
            time.sleep(1)
        raise RuntimeError(f"no inspectable page in {within_s} s")

    def _target(self, within_s):
        self.ws.settimeout(1)
        until = time.monotonic() + within_s
        while self.target is None and time.monotonic() < until:
            try:
                m = json.loads(self.ws.recv())
            except (OSError, TimeoutError):
                continue
            if m.get("method") == "Target.targetCreated":
                self.target = m["params"]["targetInfo"]["targetId"]

    def _call(self, method, params, within_s=30):
        self.n += 1
        inner = json.dumps({"id": self.n, "method": method, "params": params})
        msg = {"id": self.n, "method": "Target.sendMessageToTarget", "params": {"targetId": self.target, "message": inner}} \
            if self.target else json.loads(inner)
        self.ws.settimeout(within_s)
        self.ws.send(json.dumps(msg))
        until = time.monotonic() + within_s
        while time.monotonic() < until:
            m = json.loads(self.ws.recv())
            if m.get("method") == "Target.targetCreated":
                self.target = m["params"]["targetInfo"]["targetId"]
            if m.get("id") == self.n and "error" in m:
                raise RuntimeError(f"{method}: {m['error']}")
            wrapped = m.get("method") == "Target.dispatchMessageFromTarget"
            if wrapped:
                m = json.loads(m["params"]["message"])
            # Under a target the outer message's own answer carries the same id and nothing else: only the inner one counts.
            if m.get("id") == self.n and "method" not in m and (wrapped or not self.target):
                if "error" in m:
                    raise RuntimeError(f"{method}: {m['error']}")
                return m.get("result", {})
        raise RuntimeError(f"{method}: no answer in {within_s} s")

    def _evaluate(self, expr):
        r = self._call("Runtime.evaluate", {"expression": f"JSON.stringify({expr})", "returnByValue": True})
        if r.get("wasThrown"):
            raise RuntimeError(f"evaluate: {r['result'].get('description')}")
        v = r.get("result", {}).get("value")
        return None if v is None else json.loads(v)

    def go(self, url):
        self.origin, self.want = "/".join(url.split("/")[:3]), url
        if self.ws is None:
            subprocess.run(["xcrun", "simctl", "terminate", self.udid, "com.apple.mobilesafari"], check=False)
            subprocess.run(["xcrun", "simctl", "openurl", self.udid, url], check=True)
            self._attach()
            return
        try:
            self._evaluate(f"location.assign({json.dumps(url)})")
        except (OSError, RuntimeError, TimeoutError):
            pass
        time.sleep(2)
        self._attach()

    def js(self, expr):
        if self.ws is None:
            return None
        try:
            return self._evaluate(expr)
        except (OSError, RuntimeError, TimeoutError, ValueError, KeyError):
            self._attach()
            return self._evaluate(expr)

    def hide(self, seconds):
        subprocess.run(["xcrun", "simctl", "launch", self.udid, "com.apple.Preferences"], check=True, stdout=subprocess.DEVNULL)
        time.sleep(seconds)
        subprocess.run(["xcrun", "simctl", "launch", self.udid, "com.apple.mobilesafari"], check=True, stdout=subprocess.DEVNULL)
        time.sleep(1)

    def close(self):
        subprocess.run(["xcrun", "simctl", "terminate", self.udid, "com.apple.mobilesafari"], check=False)


def tab_for(driver, spki):
    kind, _, what = driver.partition(":")
    return {"webdriver": lambda: WebDriver(what, spki), "devtools": lambda: DevTools(int(what)), "webkit": lambda: WebKit(what)}[kind]()


class Visit:
    def __init__(self, tab, frames, kept, row):
        self.tab, self.n, self.kept_cmd, self.row = tab, frames, kept, row
        self.steps = row.setdefault("steps", {})
        self.base = 0
        self.base = self.kept() if kept else 0

    def state(self):
        return self.tab.js(STATE)

    def until(self, test, seconds):
        deadline, s = time.monotonic() + seconds, None
        while time.monotonic() < deadline:
            try:
                s = self.state()
            except Exception as e:  # a page between documents answers nothing for a moment
                s = {"error": str(e)[:200]}
            if s and "error" not in s and test(s):
                return True, s
            time.sleep(0.3)
        return False, s

    def shown(self, k, seconds=SHOWN_S):
        return self.until(lambda s: s.get("number") == f"{k} / {self.n}", seconds)

    def key(self, k):
        self.tab.js(KEY % json.dumps(k))

    def kept(self):
        return int(subprocess.run(self.kept_cmd, shell=True, capture_output=True, text=True).stdout.strip() or 0) - self.base

    def step(self, name, fn):
        try:
            fails, seen = fn()
        except Exception as e:  # a step that throws is a failed step, named
            fails, seen = [f"threw: {str(e)[:300]}"], None
        self.steps[name] = {"pass": not fails, "fails": fails, "seen": seen}
        if hasattr(self.tab, "navigations"):
            self.steps[name]["loads"] = self.tab.navigations()
        print(f"  {name}: {'pass' if not fails else 'FAIL ' + '; '.join(fails)[:300]}", flush=True)
        return not fails


def judged(r, over_websocket=None):
    """The page's own check (lab/viewer/check-page.js) as client/viewer/check.mjs reads it."""
    if r is None:
        return [f"no result in {CHECK_S} s"]
    if r.get("error"):
        return [f"the page's check: {r['error']}"]
    want = r["asked"] if r.get("preset") == "on-demand" else r.get("fill") or r["n"]
    fails = []
    if r["received"] != want or r["errors"]:
        fails.append(f"received {r['received']} of {want}, errors {json.dumps(r['errors'])[:300]}")
    if r["exact"] != want:
        fails.append(f"exact {r['exact']}, not {r['inexact']}, unchecked {r['unchecked']} of {want}")
    for b in r.get("readbacks") or []:
        if b.get("error") is None and b.get("worst") != 0:
            fails.append(f"readback of frame {b.get('i')}: worst |d| {b.get('worst')}")
    # f893d7743's check does not report its carrier: None is unchecked, not a fail.
    if over_websocket is not None and r.get("overWebSocket") is (not over_websocket):
        fails.append(f"over the WebSocket: {r.get('overWebSocket')}, not {over_websocket}")
    return fails


def counts(status):
    """The status line's counts: client/viewer/viewer.js status()."""
    m = re.search(r"received (\d+), exact (\d+), not exact (\d+), no digest (\d+)", status or "")
    return dict(zip(("received", "exact", "inexact", "unchecked"), map(int, m.groups()))) if m else None


def filled(v, url):
    """Every frame received and exact by its digest, as the status line counts them, and the fill ended without an error."""
    v.tab.go(url)
    ok, s = v.until(lambda s: re.search(r"· fill \d+ ms", s.get("status") or "") is not None, CHECK_S)
    c = counts((s or {}).get("status"))
    fails = [] if ok else [f"no fill's end in {CHECK_S} s"]
    if c != {"received": v.n, "exact": v.n, "inexact": 0, "unchecked": 0}:
        fails.append(f"counts {c}, not {v.n} received and exact")
    if "error: " in ((s or {}).get("status") or ""):
        fails.append(s["status"][s["status"].index("error: "):][:300])
    return fails, s


def page_check(v, url, over_websocket=None):
    v.tab.go(url)
    deadline = time.monotonic() + CHECK_S
    r = None
    while time.monotonic() < deadline:
        try:
            r = v.tab.js("globalThis.__viewerResult ?? null")
        except Exception:
            r = None
        if r is not None:
            break
        time.sleep(0.5)
    keep = r and {k: r.get(k) for k in ("n", "preset", "fill", "received", "exact", "inexact", "unchecked", "errors", "renderer", "status", "readbacks", "routes", "overWebSocket")}
    unread = [b.get("i") for b in (r or {}).get("readbacks") or [] if b.get("error") is not None]
    return judged(r, over_websocket), {"result": keep, "readbacks unreadable": unread}


def wipe(tab, origin):
    """The origin's stores emptied from a page that opens none, so that no frame is read from an earlier visit's."""
    tab.go(f"{origin}/client/viewer/list.html")
    tab.js(WIPE)
    deadline = time.monotonic() + 10
    while not tab.js("globalThis.__wiped === true") and time.monotonic() < deadline:
        time.sleep(0.2)


def visit(a, tab, row):
    v = Visit(tab, a.frames, a.kept, row)
    engine = a.driver.split(":")[-1] if a.driver.startswith("webdriver") else "chrome" if a.driver.startswith("devtools") else "safari"
    reports = a.candidate and a.kept is not None
    automated = a.driver.startswith("webdriver")
    wipe(tab, a.page)
    v.step("exact", lambda: filled(v, f"{a.page}/?series=exact"))
    if a.lab:
        v.step("readbacks", lambda: page_check(v, f"{a.page}/?check=1&series=exact"))

    def open_():
        tab.go(f"{a.page}/?series=view")
        ok, s = v.shown(1)
        fails = [] if ok else [f"1 / {v.n} not shown in {SHOWN_S} s: {s}"]
        if ok and "client " not in (s.get("status") or ""):
            fails.append(f"the status line names no client: {s.get('status')}")
        if a.candidate and (s or {}).get("notice") is None and engine != "chrome":
            fails.append("no notice in a browser not built on Chromium")
        if a.candidate and (s or {}).get("notice") is not None and engine == "chrome":
            fails.append(f"a notice in Chrome: {s['notice']}")
        tab.js(BEACONS)
        return fails, s
    if not v.step("open", open_):
        return

    def gone():
        return {"kept": v.kept(), "beacons": tab.js(BEACONS)}

    def offered():
        ok, s = v.until(lambda s: s.get("ask"), 20)
        g = gone()
        return ([] if ok else ["the ask was not shown in 20 s"]) + ([f"before a yes: {g}"] if any(g.values()) else []), {**s, **g}
    if reports:
        v.step("report offered", offered)

    def scroll():
        for _ in range(3):
            tab.js('document.getElementById("view").dispatchEvent(new WheelEvent("wheel", { deltaY: 100, bubbles: true, cancelable: true }))')
        ok, s = v.shown(4)
        fails = [] if ok else [f"three wheel steps: not 4 / {v.n}: {s and s.get('number')}"]
        tab.js('(() => { const e = document.getElementById("slice"); e.value = "9"; e.dispatchEvent(new Event("input", { bubbles: true })); })()')
        ok, s = v.shown(10)
        return fails + ([] if ok else [f"the slider at 9: not 10 / {v.n}: {s and s.get('number')}"]), s
    v.step("scroll", scroll)

    def jump():
        v.key("End")
        ok, s = v.shown(v.n)
        return [] if ok else [f"End: not {v.n} / {v.n}: {s and s.get('number')}"], s
    v.step("jump", jump)

    def lossless():
        ok, s = v.until(lambda s: s.get("lossless"), SHOWN_S)
        if not ok:
            return [f"no lossless button in {SHOWN_S} s: {s and s.get('quality')}"], s
        tab.js('document.getElementById("lossless").click()')
        ok, s = v.until(lambda s: s.get("quality") == "✓ Lossless", SHOWN_S)
        return [] if ok else [f"not lossless in {SHOWN_S} s: {s and s.get('quality')}, {s and s.get('status')}"], s
    v.step("lossless", lossless)

    def hidden():
        tab.hide(AWAY_S)
        v.key("Home")
        ok, s = v.shown(1)
        v.key("ArrowRight")
        ok2, s = v.shown(2)
        fails = ([] if ok else ["Home after the hide not shown"]) + ([] if ok2 else [f"a step after the hide not shown: {s and s.get('number')}"])
        if reports and any((g := gone()).values()):
            fails.append(f"before a yes: {g}")
        return fails, s
    v.step("hidden and shown", hidden)

    def list_and_back():
        tab.js('document.getElementById("list").click()')
        ok, s = v.until(lambda s: len(s.get("listed") or []) >= 2 and "series=" not in s.get("path", "x"), 30)
        fails = [] if ok else [f"the list not shown in 30 s: {s and s.get('path')}"]
        tab.js("history.back()")
        # A page restored from the back-forward cache reloads itself (viewer.js `pageshow`): its reload is awaited too.
        time.sleep(3)
        ok, s = v.until(lambda s: re.fullmatch(rf"\d+ / {v.n}", s.get("number") or "") is not None, SHOWN_S)
        return fails + ([] if ok else [f"back: no frame shown in {SHOWN_S} s: {s}"]), s
    v.step("list and back", list_and_back)

    def dropped():
        subprocess.run(a.drop, shell=True, check=True)
        time.sleep(AWAY_S)
        subprocess.run(a.restore, shell=True, check=True)
        tab.js('(() => { const e = document.getElementById("slice"); e.value = "19"; e.dispatchEvent(new Event("input", { bubbles: true })); })()')
        ok, s = v.shown(20)
        fails = [] if ok else [f"20 / {v.n} not shown after the network came back: {s and s.get('number')}"]
        ok, s = v.until(lambda s: s.get("lossless") or s.get("quality") == "✓ Lossless", SHOWN_S)
        if ok and s.get("quality") != "✓ Lossless":
            tab.js('document.getElementById("lossless").click()')
        ok, s = v.until(lambda s: s.get("quality") == "✓ Lossless", SHOWN_S)
        return fails + ([] if ok else [f"frame 20 not lossless after the network came back: {s and s.get('quality')}, {s and s.get('status')}"]), s
    v.step("network dropped and back", dropped)

    def sent():
        before = v.kept()
        tab.js(BEACONS)
        tab.js('document.getElementById("ask-send").click()')
        tab.hide(3)
        deadline = time.monotonic() + 20
        while v.kept() == before and time.monotonic() < deadline and not (automated and tab.js(BEACONS)):
            time.sleep(0.5)
        g = gone()
        if automated:
            return [] if g["beacons"] else ["no beacon to the reports' address in 20 s after a yes and a hide"], {**g, "automated": True}
        return [] if g["kept"] > before else ["no report kept in 20 s after a yes and a hide"], g
    if reports:
        v.step("report sent after a yes", sent)

    def websocket():
        if a.ws_before:
            subprocess.run(a.ws_before, shell=True, check=True)
        try:
            wipe(tab, a.ws_page)
            fails, s = filled(v, f"{a.ws_page}/?series=exact")
            v.key("End")
            ok, s2 = v.shown(v.n)
            return fails + ([] if ok else [f"End over the WebSocket: not {v.n} / {v.n}"]), s2 or s
        finally:
            if a.ws_after:
                subprocess.run(a.ws_after, shell=True, check=True)
    v.step("websocket", websocket)
    if a.lab:
        v.step("websocket, the page's check", lambda: (wipe(tab, a.ws_page), page_check(v, f"{a.ws_page}/?check=1&series=exact", over_websocket=True))[1])


def main():
    p = argparse.ArgumentParser()
    for k in ("--arm", "--driver", "--page", "--ws-page", "--drop", "--restore"):
        p.add_argument(k, required=True)
    for k in ("--ws-before", "--ws-after", "--kept"):
        p.add_argument(k)
    p.add_argument("--lab", action="store_true")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--frames", type=int, default=40)
    p.add_argument("--round", type=int, default=0)
    p.add_argument("--spki", default=os.environ.get("SPKI", ""))
    p.add_argument("--candidate", action="store_true", help="the commit with the notice and the visit reports")
    a = p.parse_args()
    row = {"arm": a.arm, "round": a.round, "driver": a.driver}
    print(f"{a.arm} round {a.round} ({a.driver})", flush=True)
    try:
        tab = tab_for(a.driver, a.spki)
        row["version"] = tab.version
        try:
            row["ua"] = (tab.js(STATE) or {}).get("ua")
            visit(a, tab, row)
        finally:
            tab.close()
    except Exception as e:  # a driver that fails is a row too, never a lost visit
        row["driver failed"] = str(e)[:400]
    row["pass"] = "driver failed" not in row and all(s["pass"] for s in row.get("steps", {}).values())
    with a.out.open("a") as f:
        f.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **row}) + "\n")
    print(f"{a.arm} round {a.round}: {'pass' if row['pass'] else 'FAIL'}", flush=True)


if __name__ == "__main__":
    main()
