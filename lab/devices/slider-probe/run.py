#!/usr/bin/env python3
"""Protocol 6's loads, three arms on two booted emulators in a seeded order: run.py OUT PREVIEW_SERIAL API36_SERIAL
docs/app/evidence/features-by-route/probe.md §Protocol 6. Reads the page's rows from OUT/rows.jsonl (serve.py);
writes OUT/loads.jsonl, one line a load, and OUT/table.md. Behaviour only: no time from an emulator is a phone's."""
import json
import random
import subprocess
import sys
import time
from pathlib import Path

OUT, PREVIEW, API36 = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
ROWS = OUT / "rows.jsonl"
ROUNDS = 3
SEED = 20261225
HOST = "https://10.0.2.2:8443"
APP = "net.wtpacs.appshellprobe"
ARMS = {"wv120": (PREVIEW, None), "wv133": (API36, "com.google.android.webview"), "wv162": (API36, "com.android.webview")}


def adb(serial, *args):
    return subprocess.run(["adb", "-s", serial, "shell", *args], capture_output=True, text=True, timeout=120).stdout


def shot(serial, name):
    with open(OUT / f"{name}.png", "wb") as f:
        subprocess.run(["adb", "-s", serial, "exec-out", "screencap", "-p"], stdout=f, timeout=120)


def latest(token, ok=lambda r: True, wait_s=0.0):
    end = time.monotonic() + wait_s
    while True:
        rows = [r for r in map(json.loads, ROWS.read_text().splitlines()) if r.get("token") == token and ok(r)]
        if rows or time.monotonic() >= end:
            return rows[-1] if rows else None
        time.sleep(0.5)


def launch(serial, token, edge):
    adb(serial, "am", "force-stop", APP)
    url = f"{HOST}/client/viewer/index.html?preset=on-demand&token={token}&report={HOST}"
    adb(serial, "am", "start", "-W", "-n", f"{APP}/.MainActivity", "--es", "url", f"'{url}'", "--ez", "edge", str(edge).lower())
    return latest(token, lambda r: r["slider"] and r["max"] > 0, 240)


def tap_centre(serial, token):
    w, h = map(int, adb(serial, "wm", "size").split()[-1].split("x"))
    adb(serial, "input", "tap", str(w // 2), str(h // 2))
    r = latest(token, lambda r: r["down"], 20)
    if r is None:
        return None, None
    return r, lambda x, y: (round(x * r["dpr"] + w / 2 - r["down"]["x"] * r["dpr"]), round(y * r["dpr"] + h / 2 - r["down"]["y"] * r["dpr"]))


def swipe(serial, screen, x, y0, y1, token):
    (sx, sy0), (_, sy1) = screen(x, y0), screen(x, y1)
    adb(serial, "input", "swipe", str(sx), str(sy0), str(sx), str(sy1), "600")
    time.sleep(2)
    return latest(token)["value"]


def load(arm, rnd):
    serial, provider = ARMS[arm]
    token = f"{arm}-{rnd}"
    row = {"arm": arm, "round": rnd, "token": token}
    if provider:
        adb(serial, "cmd", "webviewupdate", "set-webview-implementation", provider)
    row["provider"] = next((l.strip() for l in adb(serial, "dumpsys", "webviewupdate").splitlines() if "Current WebView package" in l), None)
    ready = launch(serial, token, edge=False)
    if ready is None:
        shot(serial, f"{token}-timeout")
        return {**row, "missed": "ready"}
    time.sleep(3)
    r, screen = tap_centre(serial, token)
    if r is None:
        shot(serial, f"{token}-timeout")
        return {**row, "missed": "tap"}
    shot(serial, f"{token}-1-before")
    s = r["slider"]
    row.update(ua=r["ua"], dpr=r["dpr"], iw=r["iw"], ih=r["ih"], slider=s, max=r["max"], writingMode=r["writingMode"], v0=r["value"])
    cx = s["x"] + s["w"] / 2
    row["v90"] = swipe(serial, screen, cx, s["y"] + 0.1 * s["h"], s["y"] + 0.9 * s["h"], token)
    row["v30"] = swipe(serial, screen, cx, s["y"] + 0.1 * s["h"], s["y"] + 0.3 * s["h"], token)
    shot(serial, f"{token}-2-slider")
    row["vp"] = swipe(serial, screen, 0.4 * r["iw"], 0.35 * r["ih"], 0.55 * r["ih"], token)
    shot(serial, f"{token}-3-picture")
    edge = f"{token}-edge"
    if launch(serial, edge, edge=True) is None:
        shot(serial, f"{edge}-timeout")
        return {**row, "missed": "edge ready"}
    time.sleep(3)
    tap_centre(serial, edge)
    e = latest(edge, lambda r: r["bar"], 20)
    shot(serial, f"{token}-4-edge")
    if e is None:
        return {**row, "missed": "edge bar"}
    return {**row, "edge": {k: e[k] for k in ("ih", "inset", "bar", "ua")}}


def cells(r):
    if "missed" in r:
        return f"missed: {r['missed']}"
    drags = abs(r["v90"] - r["v30"]) >= 0.4 * r["max"]
    steps = abs(r["vp"] - r["v30"]) >= 5
    e = r["edge"]
    bottom = e["bar"]["y"] + e["bar"]["h"]
    return (f"{r['writingMode']} | {r['slider']['w']:.0f}×{r['slider']['h']:.0f} | {r['v0']}→{r['v90']}→{r['v30']} of {r['max']} | "
            f"{'drags' if drags else 'does not drag'} | →{r['vp']} {'steps' if steps else 'does not step'} | "
            f"{e['inset']:g} | {bottom:.1f} of {e['ih']} | {'read' if e['inset'] > 0 else 'not read'}")


for serial in (PREVIEW, API36):
    adb(serial, "echo '_ --ignore-certificate-errors' > /data/local/tmp/webview-command-line")
loads = []
with open(OUT / "loads.jsonl", "a") as f:
    for rnd in range(1, ROUNDS + 1):
        order = list(ARMS)
        random.Random(SEED + rnd).shuffle(order)
        for arm in order:
            loads.append(load(arm, rnd))
            f.write(json.dumps(loads[-1]) + "\n")
            f.flush()
            print(arm, rnd, cells(loads[-1]), flush=True)
table = ["| arm | round | provider | `writing-mode` | slider (CSS px) | value: start → 90 % → 30 % | slider | picture | inset | bar's bottom | inset edge to edge |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
table += [f"| {r['arm']} | {r['round']} | {r['provider']} | {cells(r)} |" for r in sorted(loads, key=lambda r: (r["arm"], r["round"]))]
(OUT / "table.md").write_text("\n".join(table) + "\n")
print("\n".join(table))
