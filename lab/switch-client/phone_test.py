#!/usr/bin/env python3
"""phone.py's claims against a fake adb that keeps a phone's state (Wi-Fi, the setting, its networks) in a file: the
schedule's blocks and orders, the networks read from `dumpsys connectivity`'s format, each arm's binding and switches, the
settle against a cellular network that lags the setting, Wi-Fi back after every cycle and a cycle without it skipped, the
fill's rerun, and the phone's settings restored on a normal end, on a hung adb and on SIGTERM.
Run: python3 lab/switch-client/phone_test.py"""

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import first_version  # noqa: E402
import phone  # noqa: E402

FAKE_ADB = r'''#!/usr/bin/env python3
import json, shlex, sys, time
from pathlib import Path
home = Path(__file__).parent
state = json.loads((home / "state.json").read_text())
def save():
    (home / "state.tmp").write_text(json.dumps(state))
    (home / "state.tmp").replace(home / "state.json")
argv = sys.argv[1:]
if argv[0] != "shell":
    sys.exit(0)
cmd = shlex.split(" ".join(argv[1:]))
with (home / "calls").open("a") as f:
    f.write(json.dumps(cmd) + "\n")
def wifi(cmd):
    state["wifi_on"] = "1" if cmd == "enable" else "0"
    save()
def take(key):
    if state.get(key, 0) > 0:
        state[key] -= 1; save()
        return True
    return False
if cmd[0] == "date":
    print(f"{time.time():.9f}")
elif cmd[:2] == ["settings", "get"]:
    print(state.get(cmd[3], "null"))
elif cmd[:2] == ["settings", "put"]:
    if cmd[3] == "mobile_data_always_on":
        state.setdefault("always_on_shown", state.get(cmd[3])); state["lag_left"] = state.get("cell_lag", 0)
    state[cmd[3]] = cmd[4]; save()
elif cmd[:2] == ["settings", "delete"]:
    state.pop(cmd[3], None); save()
elif cmd[:2] == ["svc", "wifi"]:
    if not (cmd[2] == "enable" and take("enable_ignored")):
        wifi(cmd[2])
elif cmd[0] == "dumpsys":
    state["dumpsys"] = state.get("dumpsys", 0) + 1; save()
    if state["dumpsys"] > state.get("hang_after", 1 << 30):
        time.sleep(5)
    on = state["wifi_on"] == "1"
    if not take("lag_left"):
        state["always_on_shown"] = state.get("mobile_data_always_on"); save()
    cell = state.get("always_on_shown", state.get("mobile_data_always_on")) == "1" or not on
    print("Active default network: " + ("100" if on else "101" if cell else "none"))
    print("Current Networks:")
    if on:
        print("  NetworkAgentInfo{network{100}  handle{429513}  ni{WIFI CONNECTED extra: } created=x  lp{}  nc{[ Transports: WIFI Capabilities: INTERNET]}  factorySerialNumber=1}")
    if cell:
        print("  NetworkAgentInfo{network{101}  handle{433808}  ni{MOBILE CONNECTED extra: } created=x  lp{}  nc{[ Transports: CELLULAR Capabilities: INTERNET]}  factorySerialNumber=2}")
elif cmd[0].endswith("switch-client"):
    flags = cmd[1:]
    switches = [flags[i + 1] for i, f in enumerate(flags) if f == "--switch"]
    a, b = (int(x) for x in flags[flags.index("--frames") + 1].split("-"))
    rows = ["t_us\tevent\tframe\tbytes\tnote"]
    t = 1000
    late = state.get("no_straddle", 0) > 0
    early = any(not s.startswith("first_byte:") for s in switches) and take("pace_ends_early")
    for when, command in (s.split("=", 1) for s in switches):
        if not when.startswith("first_byte:") and not (early and command.endswith("enable")):
            rows.append(f"{int(when) * 1000}\tswitch\t-\t-\t{command}")
            wifi(command.split()[-1])
    for frame in range(a, b + 1):
        rows.append(f"{t}\tfirst_byte\t{frame}\t-\t-")
        for when, command in (s.split("=", 1) for s in switches):
            if when == f"first_byte:{frame}" and not late:
                rows.append(f"{t + 1}\tswitch\t{frame}\t-\t{command}")
                wifi(command.split()[-1])
        rows.append(f"{t + 500}\tlast_byte\t{frame}\t9\t-")
        t += 1000
    if late:
        state["no_straddle"] -= 1; save()
        rows.append(f"{t}\tswitch\t-\t-\tsvc wifi disable")
        wifi("disable")
    if state["wifi_on"] == "0":
        time.sleep(state.get("client_s", 0))
    rows.append(f"{t + 1}\tend\t-\t-\tdone")
    print("\n".join(rows))
'''
failed = 0


def check(ok, what):
    global failed
    print(("ok: " if ok else "FAIL: ") + what)
    failed += not ok


def fake(tmp: Path, **state) -> Path:
    adb = tmp / "adb"
    adb.write_text(FAKE_ADB)
    adb.chmod(0o755)
    (tmp / "state.json").write_text(json.dumps({"wifi_on": "1", **state}))
    return adb


def state(tmp: Path) -> dict:
    return json.loads((tmp / "state.json").read_text())


def calls(tmp: Path) -> list:
    return [json.loads(l) for l in (tmp / "calls").read_text().splitlines()]


def args(tmp: Path, adb: Path, rounds=1) -> list:
    return ["--out", str(tmp / "out"), "--url", "https://h:4433/", "--cert-sha256", "ab", "--pace-frames", "0-31",
            "--fill-frames", "0-15", "--seed", "7", "--rounds", str(rounds), "--adb", str(adb)]


def rows(tmp: Path) -> list:
    return [json.loads(l) for l in (tmp / "out" / "rounds.jsonl").read_text().splitlines()]


def flag(flags: list, name: str):
    return flags[flags.index(name) + 1] if name in flags else None


def fast():
    phone.SETTLE_MAX_S, phone.SETTLE_EXTRA_S, phone.WIFI_BACK_MAX_S, phone.POLL_S = 2.0, 0.0, 2.0, 0.01


def the_schedule():
    """Each block holds every condition once, each round runs every arm, and the seed alone fixes both orders."""
    plan = phone.schedule(7, 12)
    blocks = [{(e["ask"], e["always_on"]) for e in plan if e["block"] == b} for b in range(12)]
    check(len(plan) == 48 and all(b == set(phone.CONDITIONS) for b in blocks), "12 blocks of the four conditions, 48 rounds")
    check(all(sorted(e["arms"]) == sorted(phone.ARMS) for e in plan), "each round runs each arm once")
    check(plan == phone.schedule(7, 12) and plan != phone.schedule(8, 12), "the seed fixes the order, and another seed changes it")
    check(len({tuple(e["arms"]) for e in plan}) > 1, "the arms' order varies by round")


def the_first_version_arms():
    """D1 and E-os run the switch client as the first version's emulated trial runs its make-before-break and its move
    (docs/native/evidence/first-version.md §5), on the OS's signal, so the phone reads the version that would ship;
    E-os-ka is E-os and its keep-alive only, bound to the phone's networks as E-os is."""
    os_signal = ["--trigger", "os"]
    check(phone.ARMS["D1"] == first_version.ARMS["make-before-break"] + os_signal, f"D1 is make-before-break ({phone.ARMS['D1']})")
    check(phone.ARMS["E-os"] == first_version.ARMS["move"] + os_signal, f"E-os is the move ({phone.ARMS['E-os']})")
    keep_alive = ["--keep-alive-ms", str(phone.KEEP_ALIVE_MS)]
    check(phone.ARMS["E-os-ka"] == phone.ARMS["E-os"] + keep_alive, f"E-os-ka is E-os and the keep-alive ({phone.ARMS['E-os-ka']})")
    check(0 < phone.KEEP_ALIVE_MS < 30_000 and phone.PACE_MS < phone.KEEP_ALIVE_MS, "the keep-alive above the pace (the round trip on top is not checked), under the idle timeout")
    check("E-os-ka" in phone.BOUND and "E-os" in phone.BOUND, "E-os-ka bound as E-os is")


def a_cut_schedule():
    """--conditions and --arms keep only the conditions and arms named, every block still holding each named condition once."""
    plan = phone.schedule(7, 6, phone.conditions("pace-1,fill-1,pace-0"), phone.arms("D1,E-os"))
    blocks = [{(e["ask"], e["always_on"]) for e in plan if e["block"] == b} for b in range(6)]
    check(len(plan) == 18 and all(b == {("pace", 1), ("fill", 1), ("pace", 0)} for b in blocks), "6 blocks of the three conditions")
    check(all(sorted(e["arms"]) == ["D1", "E-os"] for e in plan), "each round runs the two arms named, once each")
    for bad, parse in (("fill-2", phone.conditions), ("walk-1", phone.conditions), ("D2", phone.arms)):
        try:
            parse(bad)
            check(False, f"{bad} refused")
        except phone.argparse.ArgumentTypeError:
            pass


def fill_rounds_arms():
    """--fill-arms gives the fill rounds their own arms and leaves the pace rounds' as --arms names them, so C0 runs on the
    fill only (docs/native/evidence/c0-fill-moves.md); without it a fill round runs --arms, the schedule unchanged."""
    cut = phone.conditions("pace-1,fill-1,pace-0"), phone.arms("D1,E-os")
    plan = phone.schedule(7, 6, *cut, phone.arms("D1,E-os,C0"))
    check(all(sorted(e["arms"]) == (["C0", "D1", "E-os"] if e["ask"] == "fill" else ["D1", "E-os"]) for e in plan),
          "fill rounds run C0, D1 and E-os; pace rounds D1 and E-os")
    check(sum(len(e["arms"]) for e in plan) == 6 * 7, "6 blocks of 2 + 3 + 2 cycles")
    check(phone.schedule(7, 6, *cut) == phone.schedule(7, 6, *cut, None), "no --fill-arms: the schedule as before")


def the_networks():
    """The default network and the cellular one are read from AOSP's `NetworkAgentInfo` lines; `none` is no default."""
    text = ("Active default network: 100\n\nCurrent Networks:\n"
            "  NetworkAgentInfo{network{100}  handle{1}  ni{WIFI CONNECTED} created=x  lp{}  nc{[ Transports: WIFI Capabilities: X]}  f=1}\n"
            "  NetworkAgentInfo{network{101}  handle{2}  ni{MOBILE} created=x  lp{}  nc{[ Transports: CELLULAR Capabilities: X]}  f=2}\n")
    n = phone.networks(text)
    check((n["default"], n["wifi_default"], n["cellular"]) == (100, True, 101), f"Wi-Fi default and cellular up ({n})")
    n = phone.networks("Active default network: none\n")
    check((n["default"], n["wifi_default"], n["cellular"]) == (None, False, None), f"no default, no network ({n})")


def a_whole_run():
    """One block on a phone whose setting was unset: every arm's cycle, bound arms on the Wi-Fi netId with the cellular
    one as standby only while it is up, the pace's two timed switches and the fill's at its middle frame, a settle per
    setting change, one fill run again when its frames do not straddle the switch, and the setting unset again."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        adb = fake(tmp, no_straddle=1)
        phone.SETTLE_EXTRA_S = 0.3
        code = phone.main(args(tmp, adb))
        phone.SETTLE_EXTRA_S = 0.0
        out, after, clients = rows(tmp), state(tmp), [c for c in calls(tmp) if c[0].endswith("switch-client")]
    cycles = [r for r in out if r["event"] == "cycle"]
    each = len(phone.CONDITIONS) * len(phone.ARMS)
    check(code == 0 and len(clients) == each + 1 == len(cycles), f"{each} cycles and one rerun ({len(clients)} client runs)")
    reruns = [r for r in cycles if r["attempt"] == 2]
    check(len(reruns) == 1 and reruns[0]["ask"] == "fill" and reruns[0]["straddles"], f"the fill that missed ran once more and counted ({reruns})")
    flags = {(r["arm"], r["ask"], r["always_on"]): r["flags"] for r in cycles}
    for arm in phone.BOUND:
        check(all(flag(f, "--network") == "100" for (a, _, _), f in flags.items() if a == arm), f"{arm} bound to Wi-Fi's netId")
    check(all(("--standby" in f) == (k[2] == 1) for k, f in flags.items() if k[0] != "C0"), "the standby is the cellular netId while it is up")
    check(all("--network" not in f and "--standby" not in f for (arm, _, _), f in flags.items() if arm == "C0"), "C0 is bound to nothing")
    pace = [f for (_, ask, _), f in flags.items() if ask == "pace"]
    check(all("8000=svc wifi disable" in f and "20000=svc wifi enable" in f and "937" in f for f in pace), "pace: Wi-Fi off at 8 s, on at 20 s, asks every 937 ms")
    fill = [f for (_, ask, _), f in flags.items() if ask == "fill"]
    check(all("first_byte:7=svc wifi disable" in f for f in fill), "fill: Wi-Fi off at the middle frame's first byte")
    settles = [r for r in out if r["event"] == "settle"]
    changes = sum(1 for a, b in zip([None] + [e["always_on"] for e in phone.schedule(7, 1)], [e["always_on"] for e in phone.schedule(7, 1)]) if a != b)
    check(len(settles) == changes and all(r["held"] for r in settles), f"one settle per setting change, each held ({len(settles)} of {changes})")
    gaps = [out[out.index(r) + 1]["host_ms"] - r["host_ms"] for r in settles]
    check(all(g >= 300 for g in gaps), f"each settle waits its extra time before the next cycle ({gaps} ms)")
    check(all(r["wifi_default_before"] for r in cycles), "each cycle starts with Wi-Fi the default")
    check("mobile_data_always_on" not in after and after["wifi_on"] == "1", f"the setting unset again, Wi-Fi on ({after})")
    check(out[-1]["event"] == "restored", "the restore is the last row")


def a_cut_run():
    """The command line's --conditions and --arms reach the run: one block of pace-1 and D1 runs that one cycle alone;
    --fill-arms too: a block of pace-1 and fill-1 runs D1 at pace and C0 on the fill."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        code = phone.main(args(tmp, fake(tmp)) + ["--conditions", "pace-1", "--arms", "D1"])
        cycles = [r for r in rows(tmp) if r["event"] == "cycle"]
    check(code == 0 and [(r["arm"], r["ask"], r["always_on"]) for r in cycles] == [("D1", "pace", 1)], f"one cycle, D1 at pace-1 ({len(cycles)})")
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        code = phone.main(args(tmp, fake(tmp)) + ["--conditions", "pace-1,fill-1", "--arms", "D1", "--fill-arms", "C0"])
        cycles = sorted((r["arm"], r["ask"]) for r in rows(tmp) if r["event"] == "cycle")
    check(code == 0 and cycles == [("C0", "fill"), ("D1", "pace")], f"--fill-arms reaches the run: C0 on the fill, D1 at pace ({cycles})")


def a_settle_that_waits_for_cellular():
    """Cellular shows the setting's change only some polls later: each settle waits for it, so every bound arm's first
    cycle after a change has the standby exactly when the setting is 1."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        code = phone.main(args(tmp, fake(tmp, cell_lag=4)))
        out = rows(tmp)
    settles = [r for r in out if r["event"] == "settle"]
    check(code == 0 and settles and all(r["held"] and r["settle_s"] > 0 for r in settles), f"each settle waited and held ({settles and [r['settle_s'] for r in settles]})")
    cycles = [r for r in out if r["event"] == "cycle" and r["arm"] in phone.BOUND]
    check(len(cycles) >= 12 and all((flag(r["flags"], "--standby") == "101") == (r["always_on"] == 1) for r in cycles),
          "every bound arm's standby follows the setting")


def wifi_back_after_a_pace_that_ends_early():
    """A pace client that ends before it turns Wi-Fi on again leaves no later cycle waiting for Wi-Fi: the harness turns it
    on after every cycle."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        code = phone.main(args(tmp, fake(tmp, pace_ends_early=1)))
        out = rows(tmp)
    cycles = [r for r in out if r["event"] == "cycle"]
    check(code == 0 and len(cycles) >= 16 and all(r["wifi_default_before"] for r in cycles), "every cycle starts with Wi-Fi the default")
    check(not [r for r in out if r["event"] == "skipped"], "no cycle skipped")


def a_cycle_without_wifi_is_skipped():
    """When Wi-Fi does not come back, that cycle is a `skipped` row and no client runs; the next cycle runs."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        adb = fake(tmp, pace_ends_early=1, enable_ignored=1)
        code = phone.main(args(tmp, adb))
        out, clients = rows(tmp), [c for c in calls(tmp) if c[0].endswith("switch-client")]
    skipped, cycles = [r for r in out if r["event"] == "skipped"], [r for r in out if r["event"] == "cycle"]
    check(code == 0 and len(skipped) == 1 and not skipped[0]["networks"]["wifi_default"], f"one cycle skipped, Wi-Fi not the default ({skipped})")
    check(len(clients) == len(cycles) and all(r["wifi_default_before"] for r in cycles), "no client ran without Wi-Fi the default")
    check(bool(skipped) and out.index(skipped[0]) < out.index(cycles[-1]), "the cycles after it ran")


def a_hung_adb():
    """An adb that hangs mid-run ends the harness with the phone's setting put back as it was."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        adb = fake(tmp, mobile_data_always_on="0", hang_after=6)
        phone.ADB_TIMEOUT_S, saved = 0.5, phone.ADB_TIMEOUT_S
        try:
            phone.main(args(tmp, adb))
            ended = None
        except subprocess.TimeoutExpired as e:
            ended = e
        phone.ADB_TIMEOUT_S = saved
        after, put = state(tmp), [c for c in calls(tmp) if c[:2] == ["settings", "put"]]
    check(ended is not None and len(put) >= 2, f"the hang ended the run after the setting changed ({put})")
    check(after.get("mobile_data_always_on") == "0" and after["wifi_on"] == "1", f"the setting back to 0 ({after})")


def a_sigterm_with_wifi_off():
    """SIGTERM while a fill's client holds Wi-Fi off: the harness turns Wi-Fi back on and puts the setting back."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        adb = fake(tmp, mobile_data_always_on="1", client_s=30)
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        code = "import sys, phone; phone.SETTLE_MAX_S = phone.SETTLE_EXTRA_S = 0.0; phone.POLL_S = 0.01; sys.exit(phone.main(sys.argv[1:]))"
        p = subprocess.Popen([sys.executable, "-c", code, *args(tmp, adb)], cwd=HERE, env=env, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + 20
        while state(tmp)["wifi_on"] == "1" and time.monotonic() < deadline:
            time.sleep(0.05)
        off = state(tmp)["wifi_on"] == "0"
        p.send_signal(signal.SIGTERM)
        p.wait(timeout=20)
        after = state(tmp)
    check(off, "Wi-Fi was off when the signal came")
    check(after["wifi_on"] == "1" and after.get("mobile_data_always_on") == "1", f"Wi-Fi on and the setting as it was ({after})")
    check(p.returncode == 128 + signal.SIGTERM, f"the exit says the signal ({p.returncode})")


def main():
    fast()
    the_schedule()
    a_cut_schedule()
    fill_rounds_arms()
    the_first_version_arms()
    the_networks()
    a_whole_run()
    a_cut_run()
    a_settle_that_waits_for_cellular()
    wifi_back_after_a_pace_that_ends_early()
    a_cycle_without_wifi_is_skipped()
    a_hung_adb()
    a_sigterm_with_wifi_off()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
