"""Rounds of (arm, cut) in a seeded order: switch-client from a feth address, the cut deleting it.
docs/transport/evidence/native-change-on-apple.md §Protocol; --trigger stall, §The failed send as the word"""
import argparse
import json
import random
import subprocess
import time
from pathlib import Path

WIFI, MOBILE = ("feth0", "10.78.0.2"), ("feth1", "10.78.1.2")
CUT_AT_FRAME = 16
CUT = f"sudo ifconfig {WIFI[0]} inet {WIFI[1]} delete && sudo ifconfig {WIFI[0]} down"
ARMS = ("reconnect", "migrate")


def restore():
    subprocess.run(["sudo", "ifconfig", WIFI[0], "up"], check=True)
    held = subprocess.run(["ifconfig", WIFI[0]], capture_output=True, text=True, check=True).stdout
    if f"inet {WIFI[1]} " not in held:
        subprocess.run(["sudo", "ifconfig", WIFI[0], "inet", f"{WIFI[1]}/24", "alias"], check=True)


def rounds(per_cell, checks, seed):
    cells = [(arm, cut, True) for arm in ARMS for cut in ("none", "loss")] * per_cell
    cells += [(arm, "loss", False) for arm in ARMS] * checks
    random.Random(seed).shuffle(cells)
    return cells


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--url", required=True)
    p.add_argument("--cert-sha256", required=True)
    p.add_argument("--client", required=True)
    p.add_argument("--monitor", required=True)
    p.add_argument("--per-cell", type=int, default=6)
    p.add_argument("--checks", type=int, default=2)
    p.add_argument("--seed", type=int, default=1225)
    p.add_argument("--trigger", choices=("os", "stall"), default="os")
    p.add_argument("--watch", help="a command whose lines the client logs only")
    a = p.parse_args()
    with open(a.out / "rounds.jsonl", "w") as log:
        for order, (arm, cut, counted) in enumerate(rounds(a.per_cell, a.checks, a.seed)):
            stall_check = a.trigger == "stall" and not counted
            heard = counted or stall_check
            trigger = "os" if stall_check else a.trigger
            restore()
            time.sleep(2)
            rows = a.out / f"{order:02}-{arm}-{cut}{'' if counted else '-os' if stall_check else '-dropped'}.tsv"
            line = [a.client, "--url", a.url, "--cert-sha256", a.cert_sha256, "--mode", arm, "--trigger", trigger,
                    "--ask", "pace", "--pace-ms", "100", "--frames", "0-63", "--timeout-s", "40",
                    "--sources", f"{WIFI[1]},{MOBILE[1]}", "--rows", str(rows)]
            if heard:
                line += ["--monitor", a.monitor]
            if a.watch:
                line += ["--watch", a.watch]
            if cut == "loss":
                line += ["--switch", f"first_byte:{CUT_AT_FRAME}={CUT}"]
            done = subprocess.run(line, capture_output=True, text=True)
            row = {"order": order, "arm": arm, "cut": cut, "monitor": heard, "trigger": trigger, "exit": done.returncode,
                   "rows": rows.name, "stderr": done.stderr[-400:]}
            log.write(json.dumps(row) + "\n")
            log.flush()
            print(json.dumps({k: row[k] for k in ("order", "arm", "cut", "monitor", "trigger", "exit")}), flush=True)
    restore()


if __name__ == "__main__":
    main()
