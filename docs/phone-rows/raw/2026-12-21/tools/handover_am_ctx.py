"""handover.py with one change: each round's page opened by `am start` and found in /json/list, because Chrome 158 on
the S23 answers /json/new with 500 "Could not create new page" (2026-12-10); and (2026-12-21, Chrome 159) an evaluate
answered "Cannot find default execution context", the tab listed before its page's context, retried for up to 10 s. Usage: as handover.py."""
import os, runpy, subprocess, sys, time, urllib.request, json
here = "/home/dardev/phone-round-2026-12/wt-migration-official/lab/session-survival"
sys.path.insert(0, os.path.join(here, "..", "phone"))
import devtools  # noqa: E402
ADB = os.path.expanduser("~/opt/platform-tools/adb")

def open_tab(port, url):
    subprocess.run([ADB, "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", f"'{url}'", "com.android.chrome"],
                   check=True, stdout=subprocess.DEVNULL)
    until = time.monotonic() + 20
    while time.monotonic() < until:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=10) as r:
            for t in json.load(r):
                if t.get("type") == "page" and t.get("url") == url and t.get("webSocketDebuggerUrl"):
                    return t
        time.sleep(0.3)
    raise RuntimeError(f"no DevTools target for {url}")

devtools.open_tab = open_tab
_evaluate = devtools.evaluate

def evaluate(page, expression):
    until = time.monotonic() + 10
    while True:
        try:
            return _evaluate(page, expression)
        except RuntimeError as e:
            if "Cannot find default execution context" not in str(e) or time.monotonic() > until:
                raise
            time.sleep(0.2)

devtools.evaluate = evaluate
sys.argv[0] = os.path.join(here, "handover.py")
runpy.run_path(sys.argv[0], run_name="__main__")
