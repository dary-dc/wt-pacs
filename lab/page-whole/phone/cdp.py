"""One arm's page by DevTools, the web view's socket or the browser's alike: one JSON object on stdout.

  python3 -I cdp.py ROOT SOCKET PACKAGE package           the package that answers on SOCKET (Android-Package)
  python3 -I cdp.py ROOT SOCKET PACKAGE read EXPR SECONDS EXPR's value once it is not null, else {"timeout": ...}
  python3 -I cdp.py ROOT SOCKET PACKAGE view              the page's viewport and its canvas, in device pixels
  python3 -I cdp.py ROOT SOCKET PACKAGE clear ORIGIN      the origin's storage and the cache emptied, then the tab closed
SOCKET is the device's abstract socket (webview_devtools_remote_<pid>, or the kit's own name for the browser), forwarded
to PORT. Every call first asks who answers, and refuses (exit 3) unless it is PACKAGE.
"""
import json
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, f"{sys.argv[1]}/lab/phone")
import devtools  # noqa: E402

PORT = 9223
VIEW = ("JSON.stringify({w: innerWidth, h: innerHeight, dpr: devicePixelRatio, screen: [screen.width, screen.height],"
        " canvas: [...document.querySelectorAll('canvas')].map((c) => [c.width, c.height])})")


def page():
    tab = next(t for t in devtools.tabs(PORT) if t.get("type") == "page")
    return tab, devtools.Page(tab["webSocketDebuggerUrl"])


def read(expr: str, seconds: float) -> dict:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            got = devtools.evaluate(page()[1], expr)
            if got:
                return json.loads(got)
        except (OSError, RuntimeError, ValueError, StopIteration):
            pass
        time.sleep(1)
    return {"timeout": seconds}


def answering(seconds: float = 30) -> dict:
    """/json/version once the socket answers, waited for as a browser just started needs; {} if it never does."""
    end = time.monotonic() + seconds
    while True:
        try:
            return json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/version", timeout=10))
        except (OSError, ValueError):
            if time.monotonic() > end:
                return {}
            time.sleep(1)


def main(socket: str, package: str, what: str, *args: str) -> dict:
    subprocess.run(["adb", "forward", f"tcp:{PORT}", f"localabstract:{socket}"], check=True, capture_output=True)
    version = answering()
    if version.get("Android-Package") != package:
        print(json.dumps({"refused": package, "answered": version.get("Android-Package")}))
        raise SystemExit(3)
    if what == "package":
        return {"package": version.get("Android-Package"), "browser": version.get("Browser")}
    if what == "read":
        return read(args[0], float(args[1]))
    if what == "view":
        return read(VIEW, 10)
    if what == "clear":
        tab, p = page()
        p.call("Storage.clearDataForOrigin", origin=args[0], storageTypes="all")
        p.call("Network.clearBrowserCache")
        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/close/{tab['id']}", timeout=10).read()
        return {"cleared": args[0]}
    raise SystemExit(f"cdp.py: no {what}")


if __name__ == "__main__":
    print(json.dumps(main(*sys.argv[2:])))
