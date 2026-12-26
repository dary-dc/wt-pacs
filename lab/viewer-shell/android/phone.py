"""One part of the step's timing on an Android phone or emulator: docs/native/evidence/paint-under-page.md §The phone.

    python3 -I lab/viewer-shell/android/phone.py KIT OUT PART     adb on PATH, one device; KIT holds the APK and SHA256SUMS

Checks the APK against SHA256SUMS, installs it, runs the part's visits in their pre-registered order, appends each visit
to OUT/rows.jsonl and rewrites OUT/table.json from every row in OUT. Builds nothing.
"""
import hashlib
import json
import re
import shlex
import statistics
import subprocess
import sys
import time
from pathlib import Path

PKG = "net.wtpacs.viewershell"
ACTIVITY = f"{PKG}/.UnderActivity"
APK = "viewer-shell.apk"
STEPS = 24
SLICE_CSS_PX = 8
SLOP_CSS_PX = 40
ORDER = ["app", "page", "page", "app"] * 2
STALE = 9223372036854775807
ACTION_MOVE = 2


def adb(*args, check=True, binary=False):
    r = subprocess.run(["adb", *args], capture_output=True, check=False)
    if check and r.returncode:
        raise SystemExit(f"adb {' '.join(args)}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout if binary else r.stdout.decode(errors="replace").replace("\r", "")


def shell(command, check=True):
    return adb("shell", command, check=check)


def checked_apk(kit):
    sums = dict(reversed(line.split(None, 1)) for line in (kit / "SHA256SUMS").read_text().splitlines() if line.strip())
    apk = kit / APK
    got = hashlib.sha256(apk.read_bytes()).hexdigest()
    if sums.get(APK, "").strip() != got and sums.get(f"*{APK}", "").strip() != got:
        raise SystemExit(f"{apk}: sha256 {got} is not SHA256SUMS'")
    return apk, got


def device():
    props = {p: shell(f"getprop {p}").strip() for p in
             ["ro.product.model", "ro.build.fingerprint", "ro.build.version.sdk", "ro.product.cpu.abi"]}
    props["size"] = shell("wm size").strip()
    props["density"] = shell("wm density").strip()
    props["webview"] = next((line.strip() for line in shell("dumpsys webviewupdate").splitlines()
                             if "current webview package" in line.lower()), None)
    return props


def app_file(name):
    got = adb("exec-out", "run-as", PKG, "cat", f"files/{name}", check=False)
    return json.loads(got) if got.startswith("{") else None


def wait_for(name, seconds):
    end = time.time() + seconds
    while time.time() < end:
        got = app_file(name)
        if got is not None:
            return got
        if not shell(f"pidof {PKG}", check=False).strip():
            return "ended"
        time.sleep(1)
    return "timeout"


def layers():
    """The app's layers by the name `--latency` matches: Android 16 lists them as `RequestedLayerState{<name> parentId=…}`."""
    names = []
    for line in shell("dumpsys SurfaceFlinger --list").splitlines():
        name = re.sub(r" (parentId|relativeParentId|z)=.*$", "", line.strip().removeprefix("RequestedLayerState{")).removesuffix("}")
        if "UnderActivity" in name:
            names.append(name)
    return names


def latency(layer):
    """SurfaceFlinger's last frames of `layer`: the refresh period, then (desired, actual present, ready), ns of CLOCK_MONOTONIC."""
    lines = shell(f"dumpsys SurfaceFlinger --latency {shlex.quote(layer)}").split("\n")
    rows = [[int(v) for v in line.split()] for line in lines[1:] if len(line.split()) == 3]
    return {"period": int(lines[0]) if lines and lines[0].strip().isdigit() else None,
            "frames": [r for r in rows if r[1] and r[1] != STALE]}


def picture_layer(arm, stats):
    """The layer holding the picture: the SurfaceView's buffer under the page; else the one other layer that presented."""
    if arm == "app":
        found = [n for n in stats if "SurfaceView[" in n and "(BLAST)" in n]
    else:
        found = [n for n, s in stats.items() if "SurfaceView" not in n and s["frames"]]
    return found[0] if len(found) == 1 else None


def swipe(width, height, dpr):
    x, y = width // 2, height // 3
    script = [f"input motionevent DOWN {x} {y}", f"input motionevent MOVE {x} {y + round(SLOP_CSS_PX * dpr)}", "sleep 0.5"]
    for k in range(1, STEPS + 1):
        script.append(f"input motionevent MOVE {x} {y + round((SLOP_CSS_PX + k * SLICE_CSS_PX) * dpr)}")
        script.append("sleep 0.2")
    script.append(f"input motionevent UP {x} {y + round((SLOP_CSS_PX + STEPS * SLICE_CSS_PX) * dpr)}")
    shell("; ".join(script))


def visit(part, index, arm, out):
    row = {"part": part, "visit": index, "arm": arm, "start": time.time()}
    shell(f"am force-stop {PKG}")
    shell(f"run-as {PKG} sh -c 'rm -f files/*'", check=False)
    adb("logcat", "-c", check=False)
    shell(f"am start -W -n {ACTIVITY} --ez timed true --es arm {arm}")
    ready = wait_for("ready.json", 120)
    row["ready"] = ready
    if not isinstance(ready, dict) or ready["page"].get("error"):
        row["logcat"] = adb("logcat", "-d", "-t", "300", check=False)[-20000:]
        return row
    names = layers()
    row["layers"] = names
    for n in names:
        shell(f"dumpsys SurfaceFlinger --latency-clear {shlex.quote(n)}", check=False)
    controls = ready["page"]["controls"]
    width, height = (int(v) for v in shell("wm size").split(":")[-1].split("x"))
    swipe(width, height, controls["dpr"])
    timed = wait_for("timed.json", 60)
    row["timed"] = timed
    row["latency"] = {n: latency(n) for n in names}
    row["picture"] = picture_layer(arm, row["latency"])
    (out / "shots").mkdir(exist_ok=True)
    (out / "shots" / f"{part}-{index}-{arm}.png").write_bytes(adb("exec-out", "screencap", "-p", check=False, binary=True))
    shell(f"am force-stop {PKG}")
    row["end"] = time.time()
    return row


def steps(row):
    """Each counted move: its event time, the first present of the picture's layer after it, and why it is void."""
    timed = row.get("timed")
    if not isinstance(timed, dict) or not row.get("picture"):
        return []
    native = timed["native"]
    moves = [t[1] for t in native["touches"] if t[0] == ACTION_MOVE][1:]
    shows = sorted(s[1] for s in native["shown"]) if row["arm"] == "app" else None
    presents = sorted(f[1] for f in row["latency"][row["picture"]]["frames"])
    out = []
    for k, at in enumerate(moves):
        until = moves[k + 1] if k + 1 < len(moves) else at + 10**9
        seen = [p for p in presents if at < p <= until]
        void = None
        if not seen:
            void = "no present"
        elif len(seen) > 1:
            void = f"{len(seen)} presents"
        elif shows is not None and len([s for s in shows if at < s <= until]) != 1:
            void = "not one show"
        out.append({"step": k + 1, "ms": (seen[0] - at) / 1e6 if seen else None, "void": void})
    shown = len(timed["page"]["timeline"]) - 1
    whole = None if len(moves) == STEPS else f"{len(moves)} moves"
    whole = whole or (None if shown == STEPS + SLOP_CSS_PX // SLICE_CSS_PX else f"{shown} shows")
    for s in out:
        s["void"] = s["void"] or whole
    return out


def table(out):
    rows = [json.loads(line) for line in (out / "rows.jsonl").read_text().splitlines() if line.strip()]
    arms = {}
    for row in rows:
        a = arms.setdefault(row["arm"], {"visits": 0, "void visits": 0, "steps": [], "void steps": {}, "period ms": set()})
        a["visits"] += 1
        got = steps(row)
        if not got or sum(1 for s in got if s["void"]) > 2:
            a["void visits"] += 1
            continue
        for s in got:
            if s["void"]:
                a["void steps"][s["void"]] = a["void steps"].get(s["void"], 0) + 1
            else:
                a["steps"].append(s["ms"])
        period = row["latency"][row["picture"]]["period"]
        if period:
            a["period ms"].add(round(period / 1e6, 2))
    summary = {}
    for arm, a in arms.items():
        ms = sorted(a["steps"])
        summary[arm] = {"visits": a["visits"], "void visits": a["void visits"], "counted steps": len(ms), "void steps": a["void steps"],
                        "median ms": statistics.median(ms) if ms else None,
                        "p90 ms": ms[int(0.9 * (len(ms) - 1))] if ms else None, "refresh ms": sorted(a["period ms"])}
    if all(summary.get(arm, {}).get("median ms") is not None for arm in ("app", "page")):
        refresh = max(summary["page"]["refresh ms"] or [None]) if summary["page"]["refresh ms"] else None
        gap = summary["app"]["median ms"] - summary["page"]["median ms"]
        summary["app less page, median ms"] = gap
        summary["within a refresh"] = None if refresh is None else gap < refresh
    (out / "table.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def main():
    kit, out, part = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    apk, digest = checked_apk(kit)
    adb("install", "-r", str(apk))
    shell("settings put secure immersive_mode_confirmations confirmed", check=False)
    begun = time.time()
    with open(out / "rows.jsonl", "a") as rows:
        for index, arm in enumerate(ORDER, 1):
            row = visit(part, index, arm, out)
            row.update(apk=digest, device=device() if index == 1 else None)
            rows.write(json.dumps(row) + "\n")
            rows.flush()
            got = steps(row)
            print(f"part {part} visit {index} {arm}: {sum(1 for s in got if not s['void'])} of {STEPS} steps counted")
    print(f"part {part}: {(time.time() - begun) / 60:.1f} min")
    print(json.dumps(table(out), indent=1))


if __name__ == "__main__":
    main()
