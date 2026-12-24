"""The viewer's own result off Chrome's open tab by DevTools, or its progress at the deadline: one JSON object on stdout.

  python3 -I browser.py ROOT DEADLINE_S     DevTools forwarded to 9222
"""
import json
import sys
import time

sys.path.insert(0, f"{sys.argv[1]}/lab/phone")
import devtools  # noqa: E402

READ = "globalThis.__viewerResult ? JSON.stringify(globalThis.__viewerResult) : null"
PROGRESS = "JSON.stringify({status: document.getElementById('status')?.textContent, number: document.getElementById('number')?.textContent})"


def main(deadline_s: float) -> dict:
    end = time.monotonic() + deadline_s
    page = None
    while time.monotonic() < end:
        try:
            if page is None:
                tab = next((t for t in devtools.tabs(9222) if "/client/viewer/" in t.get("url", "")), None)
                page = tab and devtools.Page(tab["webSocketDebuggerUrl"])
            got = page and devtools.evaluate(page, READ)
            if got:
                return {"page": json.loads(got)}
        except (OSError, RuntimeError, ValueError):
            page = None
        time.sleep(1)
    try:
        return {"timeout": json.loads(devtools.evaluate(page, PROGRESS)) if page else None}
    except (OSError, RuntimeError, ValueError) as e:
        return {"timeout": None, "error": str(e)}


if __name__ == "__main__":
    print(json.dumps(main(float(sys.argv[2]))))
