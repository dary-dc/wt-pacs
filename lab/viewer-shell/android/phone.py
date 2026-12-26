"""One part of the step's timing on an Android phone or emulator: docs/native/evidence/paint-under-page.md §The phone.

    python3 -I KIT/phone.py KIT OUT PART     adb on PATH, one device; KIT is the kit as CI made it, this file in it

Checks every file of the kit against SHA256SUMS, installs the APK, runs the part's visits in their pre-registered order, appends each visit
to OUT/rows.jsonl and rewrites OUT/table.json from every row in OUT. Builds nothing.
"""
import hashlib
import json
import math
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
PART_SECONDS = 15 * 60
MOST_VOID_VISITS = 2


def adb(*args, check=True, binary=False):
    r = subprocess.run(["adb", *args], capture_output=True, check=False)
    if check and r.returncode:
        raise SystemExit(f"adb {' '.join(args)}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout if binary else r.stdout.decode(errors="replace").replace("\r", "")


def shell(command, check=True):
    return adb("shell", command, check=check)


def checked_kit(kit):
    """The APK and its digest, once every file SHA256SUMS lists matches it."""
    digests = {}
    for line in (kit / "SHA256SUMS").read_text().splitlines():
        if line.strip():
            want, name = line.split(None, 1)
            name = name.strip().removeprefix("*")
            got = hashlib.sha256((kit / name).read_bytes()).hexdigest()
            if got != want:
                raise SystemExit(f"{kit / name}: sha256 {got} is not SHA256SUMS'")
            digests[name] = got
    if APK not in digests:
        raise SystemExit(f"{kit / 'SHA256SUMS'} does not list {APK}")
    return kit / APK, digests[APK]


def device():
    props = {p: shell(f"getprop {p}").strip() for p in
             ["ro.product.model", "ro.build.fingerprint", "ro.build.version.sdk", "ro.product.cpu.abi"]}
    props["size"] = shell("wm size").strip()
    props["density"] = shell("wm density").strip()
    props["refresh settings"] = {k: shell(f"settings get system {k}").strip() for k in ["peak_refresh_rate", "min_refresh_rate"]}
    props["webview"] = next((line.strip() for line in shell("dumpsys webviewupdate").splitlines()
                             if "current webview package" in line.lower()), None)
    return props


def app_file(name):
    got = adb("exec-out", "run-as", PKG, "cat", f"files/{name}", check=False)
    return json.loads(got) if got.startswith("{") else None


def wait_for(name, seconds, deadline):
    end = min(time.time() + seconds, deadline)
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
    """The finger's moves; returns the display's refresh period in ns read between two of them, the finger down."""
    x, y = width // 2, height // 3
    script = [f"input motionevent DOWN {x} {y}", f"input motionevent MOVE {x} {y + round(SLOP_CSS_PX * dpr)}", "sleep 2"]
    for k in range(1, STEPS + 1):
        if k == STEPS // 2 + 1:
            script.append("echo period $(dumpsys SurfaceFlinger --latency | head -n 1)")
        script.append(f"input motionevent MOVE {x} {y + round((SLOP_CSS_PX + k * SLICE_CSS_PX) * dpr)}")
        script.append("sleep 0.6")
    script.append(f"input motionevent UP {x} {y + round((SLOP_CSS_PX + STEPS * SLICE_CSS_PX) * dpr)}")
    said = re.search(r"^period (\d+)$", shell("; ".join(script)), re.M)
    return int(said.group(1)) if said else None


def visit(part, index, arm, out, deadline):
    row = {"part": part, "visit": index, "arm": arm, "start": time.time()}
    shell(f"am force-stop {PKG}")
    shell(f"run-as {PKG} sh -c 'rm -f files/*'", check=False)
    adb("logcat", "-c", check=False)
    shell(f"am start -W -n {ACTIVITY} --ez timed true --es arm {arm}")
    ready = wait_for("ready.json", 120, deadline)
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
    row["swipe period"] = swipe(width, height, controls["dpr"])
    timed = wait_for("timed.json", 60, deadline)
    row["timed"] = timed
    row["latency"] = {n: latency(n) for n in names}
    row["picture"] = picture_layer(arm, row["latency"])
    (out / "shots").mkdir(exist_ok=True)
    (out / "shots" / f"{part}-{index}-{arm}.png").write_bytes(adb("exec-out", "screencap", "-p", check=False, binary=True))
    shell(f"am force-stop {PKG}")
    row["end"] = time.time()
    return row


def steps(row):
    """Each counted move: its event time to the first and to the last present of the picture's layer before the next move, and why it is void."""
    timed = row.get("timed")
    if not isinstance(timed, dict) or not row.get("picture"):
        return []
    moves = [t[1] for t in timed["native"]["touches"] if t[0] == ACTION_MOVE][1:]
    shows = [t[4] for t in timed["page"]["timeline"]]
    presents = sorted(f[1] for f in row["latency"][row["picture"]]["frames"])
    out = []
    for k, at in enumerate(moves):
        until = moves[k + 1] if k + 1 < len(moves) else at + 10**9
        seen = [p for p in presents if at < p <= until]
        void = None
        if shows.count(k + 2) != 1:
            void = "not one show"
        elif not seen:
            void = "no present"
        elif len(seen) > 2:
            void = f"{len(seen)} presents"
        out.append({"step": k + 1, "first ms": (seen[0] - at) / 1e6 if seen else None,
                    "last ms": (seen[-1] - at) / 1e6 if seen else None, "presents": len(seen), "void": void})
    if len(moves) != STEPS:
        for s in out:
            s["void"] = s["void"] or f"{len(moves)} moves"
    return out


def void_visit(got):
    return not got or sum(1 for s in got if s["void"]) > 2


def p90(ms):
    """The nearest-rank 90th percentile of sorted `ms`."""
    return ms[math.ceil(0.9 * len(ms)) - 1] if ms else None


def counted_parts(rows):
    """The parts the table counts, and why each other part is left out: not its visits all done, or too many void."""
    parts = {}
    for row in rows:
        parts.setdefault(row["part"], []).append(row)
    left_out = {}
    for part, visits in parts.items():
        voided = sum(void_visit(steps(r)) for r in visits)
        if [r["arm"] for r in visits] != ORDER:
            left_out[part] = f"{len(visits)} of {len(ORDER)} visits"
        elif voided > MOST_VOID_VISITS:
            left_out[part] = f"{voided} void visits"
    return [p for p in parts if p not in left_out], left_out


def verdict(gap, refresh):
    """P: the app's median within one refresh of the page's; Q: not."""
    if gap is None or refresh is None:
        return None
    return "P" if gap < refresh else "Q"


def table(out):
    rows = [json.loads(line) for line in (out / "rows.jsonl").read_text().splitlines() if line.strip()]
    parts, left_out = counted_parts(rows)
    arms = {}
    for row in (r for r in rows if r["part"] in parts):
        a = arms.setdefault(row["arm"], {"visits": 0, "void visits": 0, "first": [], "last": [], "two presents": 0, "void steps": {}, "periods": set()})
        a["visits"] += 1
        got = steps(row)
        if void_visit(got):
            a["void visits"] += 1
            continue
        for s in got:
            if s["void"]:
                a["void steps"][s["void"]] = a["void steps"].get(s["void"], 0) + 1
            else:
                a["first"].append(s["first ms"])
                a["last"].append(s["last ms"])
                a["two presents"] += s["presents"] == 2
        if row.get("swipe period"):
            a["periods"].add(round(row["swipe period"] / 1e6, 2))
    summary = {"parts counted": parts, "parts left out": left_out}
    for arm, a in arms.items():
        first, last = sorted(a["first"]), sorted(a["last"])
        summary[arm] = {"visits": a["visits"], "void visits": a["void visits"], "counted steps": len(last), "of them two presents": a["two presents"],
                        "void steps": a["void steps"],
                        "from the first present, median / p90 (nearest rank) ms": [statistics.median(first), p90(first)] if first else None,
                        "from the last present, median / p90 (nearest rank) ms": [statistics.median(last), p90(last)] if last else None,
                        "refresh ms, read in the swipe": sorted(a["periods"])}
    app, page = arms.get("app"), arms.get("page")
    if app and page:
        refresh = max(page["periods"], default=None)
        under = {}
        for read in ("first", "last"):
            gap = statistics.median(app[read]) - statistics.median(page[read]) if app[read] and page[read] else None
            summary[f"app less page, median ms, from the {read} present"] = gap
            under[read] = verdict(gap, refresh)
        summary["the verdict's refresh ms"] = refresh
        summary["verdict"] = under["first"] if under["first"] == under["last"] else None
    (out / "table.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def main():
    kit, out, part = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    apk, digest = checked_kit(kit)
    adb("install", "-r", str(apk))
    shell("settings put secure immersive_mode_confirmations confirmed", check=False)
    begun = time.time()
    deadline = begun + PART_SECONDS
    with open(out / "rows.jsonl", "a") as rows:
        for index, arm in enumerate(ORDER, 1):
            if time.time() >= deadline:
                print(f"part {part}: stopped at {PART_SECONDS // 60} min before visit {index}, not counted")
                break
            row = visit(part, index, arm, out, deadline)
            row.update(apk=digest, device=device() if index == 1 else None)
            rows.write(json.dumps(row) + "\n")
            rows.flush()
            got = steps(row)
            print(f"part {part} visit {index} {arm}: {sum(1 for s in got if not s['void'])} of {STEPS} steps counted")
    print(f"part {part}: {(time.time() - begun) / 60:.1f} min")
    print(json.dumps(table(out), indent=1))


if __name__ == "__main__":
    main()
