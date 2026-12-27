"""handover.py's rounds with the page in this shell's WebView instead of a browser's tab: docs/native/evidence/viewer-without-socket.md.

Run from a tree holding lab/session-survival/handover.py (claude/frames-over-http3-design): its arguments, unchanged.
"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "lab/session-survival"))
import handover  # noqa: E402

devtools = handover.devtools
PKG = "net.wtpacs.viewershell"


def forward(adb, port, package):
    """The shell's WebView socket is named by its process, so it is forwarded at each round's start."""


def open_tab(port, url, adb):
    subprocess.run([adb, "shell", f"am start -S -W -n {PKG}/.MainActivity --es url '{url}' --es visit page"], check=True,
                   stdout=subprocess.DEVNULL)
    pid = subprocess.run([adb, "shell", "pidof", PKG], check=True, capture_output=True, text=True).stdout.split()[0]
    subprocess.run([adb, "forward", f"tcp:{port}", f"localabstract:webview_devtools_remote_{pid}"], check=True,
                   stdout=subprocess.DEVNULL)
    until = time.monotonic() + 30
    while time.monotonic() < until:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as r:
                pages = [t for t in json.load(r) if t.get("type") == "page" and t.get("url", "").startswith("http")]
            if pages:
                return pages[0]
        except OSError:
            pass
        time.sleep(0.5)
    raise RuntimeError("the shell's WebView never listed its page")


class Page(devtools.Page):
    def call(self, method, **params):
        if method == "Page.close":  # a WebView's page is closed with its app, at the next round's start
            return {}
        return super().call(method, **params)


devtools.forward = forward
devtools.open_tab = open_tab
devtools.Page = Page

if __name__ == "__main__":
    handover.main()
