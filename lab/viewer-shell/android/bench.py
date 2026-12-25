"""Cell 1's static bench's result off the DevTools target whose URL holds NONCE, once the page sets it: JSON on stdout.

  python3 -I bench.py ROOT PORT NONCE DEADLINE_S     DevTools forwarded to PORT
docs/native/evidence/decoders-in-app-shell.md
"""
import json
import sys
import time
import urllib.request

sys.path.insert(0, f"{sys.argv[1]}/lab/phone")
import devtools  # noqa: E402

READ = ("globalThis.staticBench ? JSON.stringify({bench: staticBench, isolated: crossOriginIsolated, "
        "userAgent: navigator.userAgent}) : null")
STATUS = "JSON.stringify({status: document.getElementById('status')?.textContent, isolated: crossOriginIsolated})"


def close(port: int, tab: dict) -> None:
    """Chrome restores its tabs after a stop: the bench's tab goes, so no later load finds it. The WebView has none to close."""
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/json/close/{tab['id']}", timeout=10).close()
    except OSError:
        pass


def main(port: int, nonce: str, deadline_s: float) -> dict:
    end = time.monotonic() + deadline_s
    page = tab = None
    while time.monotonic() < end:
        try:
            if page is None:
                tab = next((t for t in devtools.tabs(port) if nonce in t.get("url", "")), None)
                page = tab and devtools.Page(tab["webSocketDebuggerUrl"])
            got = page and devtools.evaluate(page, READ)
            if got:
                close(port, tab)
                return json.loads(got)
        except (OSError, RuntimeError, ValueError):
            page = None
        time.sleep(5)
    try:
        return {"timeout": json.loads(devtools.evaluate(page, STATUS)) if page else None}
    except (OSError, RuntimeError, ValueError) as e:
        return {"timeout": None, "error": str(e)}


if __name__ == "__main__":
    print(json.dumps(main(int(sys.argv[2]), sys.argv[3], float(sys.argv[4]))))
