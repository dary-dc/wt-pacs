#!/usr/bin/env python3
"""Every load of the probe's Run on a booted Android emulator, each button tapped at its place, each row pulled.

Behaviour only: no time from an emulator is a phone's. README.md §Emulator
"""
import argparse
import json
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ACTIVITY = "net.wtpacs.appshellprobe.MainActivity"
ALLOWED = "net.wtpacs.appshellprobe"
DEFAULT = "net.wtpacs.appshellprobe.cleartextdefault"
FLAGS_FILE = "/data/local/tmp/webview-command-line"
TYPED_URL_FLAGS = "_ --ignore-certificate-errors"
INDEX_WAIT_S = 600
LINKS_WAIT_S = 3600
LINKS_BUTTON = "Local links, timed (about 25 min)"
LOG_TAGS = ("chromium", "cr_", "AndroidRuntime", "appshellprobe", "WebView")


def loads(typed_url, links):
    """(name, package, button, typed URL) in the README's Run order."""
    out = [
        ("coop", ALLOWED, "App page, the client's headers", None),
        ("dip", ALLOWED, "App page, + Document-Isolation-Policy", None),
        ("dip-empty-allowlist", ALLOWED, "App page, + Document-Isolation-Policy, empty allowlist", None),
        ("dip-cleartext-default", DEFAULT, "App page, + Document-Isolation-Policy", None),
        ("url", ALLOWED, "Page from this URL", typed_url),
    ]
    timed = [("links", ALLOWED, LINKS_BUTTON, None), ("links-cleartext-default", DEFAULT, LINKS_BUTTON, None)]
    return out + (timed if links else [])


def adb(*args, check=True):
    return subprocess.run(["adb", *args], capture_output=True, text=True, check=check).stdout


def rows(package):
    return set(adb("shell", f"ls /sdcard/Android/data/{package}/files/rows/ 2>/dev/null", check=False).split())


def screen():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", check=False)
    try:
        return list(ET.fromstring(adb("shell", "cat", "/sdcard/ui.xml")).iter("node"))
    except ET.ParseError:
        return []


def tap_middle(node):
    left, top, right, bottom = map(int, node.get("bounds").replace("][", ",").strip("[]").split(","))
    adb("shell", "input", "tap", str((left + right) // 2), str((top + bottom) // 2))


def tap(match):
    """At the middle of the matching view, as a finger presses it: anything drawn over it takes the tap instead.
    A system "isn't responding" dialog (a booting emulator's System UI, run 51257331073) is waited out first."""
    for _ in range(30):
        nodes = screen()
        for node in (n for n in nodes if n.get("resource-id") == "android:id/aerr_wait"):
            print("a system 'isn't responding' dialog: Wait pressed", flush=True)
            tap_middle(node)
        for node in filter(match, nodes):
            tap_middle(node)
            return node.get("bounds")
        time.sleep(1)
    raise RuntimeError("not on screen")


def wait_for_system():
    for _ in range(60):
        if ": found" in adb("shell", "service", "check", "activity", check=False):
            return
        time.sleep(2)
    raise RuntimeError("the activity service is gone")


def listening(port, path):
    """The echo's listening sockets as /proc/net/tcp and tcp6 list them (local address, state 0A)."""
    tables = {t: adb("shell", "cat", f"/proc/net/{t}", check=False).splitlines() for t in ("tcp", "tcp6")}
    hits = [f"{t}: {line.strip()}" for t, lines in tables.items() for line in lines if f":{port:04X} " in line]
    path.write_text("\n".join([f"echo port {port}"] + hits) + "\n")


def run_load(name, package, button, typed_url, out):
    wait_for_system()
    adb("shell", "rm", "-f", FLAGS_FILE)
    if typed_url:
        adb("shell", f"echo '{TYPED_URL_FLAGS}' > {FLAGS_FILE}")
    adb("shell", "am", "force-stop", package)
    adb("logcat", "-c", check=False)
    before = rows(package)
    adb("shell", "am", "start", "-W", "-n", f"{package}/{ACTIVITY}")
    if typed_url:
        tap(lambda n: n.get("class") == "android.widget.EditText")
        adb("shell", "input", "text", typed_url)
    (out / f"{name}-tap.txt").write_text(f"{button} at {tap(lambda n: n.get('text') == button)}\n")
    deadline = time.monotonic() + (LINKS_WAIT_S if name.startswith("links") else INDEX_WAIT_S)
    while time.monotonic() < deadline:
        new = sorted(rows(package) - before)
        if new:
            time.sleep(2)
            adb("pull", f"/sdcard/Android/data/{package}/files/rows/{new[-1]}", str(out / f"{name}.json"))
            port = (json.loads((out / f"{name}.json").read_text()).get("app") or {}).get("echoPort")
            if port:
                listening(port, out / f"{name}-echo-listen.txt")
            return "row"
        time.sleep(5)
    subprocess.run(f"adb exec-out screencap -p > {out / (name + '-timeout.png')}", shell=True, check=False)
    return "timeout"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("--typed-url", required=True)
    parser.add_argument("--no-links", action="store_true", help="skip the timed local links (a setup run)")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    adb("shell", "svc", "power", "stayon", "true")
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "wm", "dismiss-keyguard", check=False)
    outcome = {}
    for name, package, button, typed_url in loads(args.typed_url, not args.no_links):
        started = time.time()
        try:
            outcome[name] = run_load(name, package, button, typed_url, args.out)
        except (RuntimeError, subprocess.CalledProcessError) as e:
            outcome[name] = f"failed: {e}"
        log = adb("logcat", "-d", check=False).splitlines()
        (args.out / f"{name}-logcat.txt").write_text("\n".join(l for l in log if any(t in l for t in LOG_TAGS)) + "\n")
        print(f"{name}: {outcome[name]} in {time.time() - started:.0f} s", flush=True)
    adb("shell", "rm", "-f", FLAGS_FILE)
    (args.out / "loads.json").write_text(json.dumps(outcome, indent=1))
    sys.exit(0 if all(v == "row" for v in outcome.values()) else 1)


if __name__ == "__main__":
    main()
