#!/usr/bin/env python3
"""The network cells: each coded cell packed as its own series and filled cold, from the dial to the last frame
(window-harness's cold_fill over WebTransport, every frame byte-checked), behind lab/scripts/link_impair.py at
lab/links/forms.json's LTE form and unshaped. Each round a set's cells with its base twice (the A/A) in a Williams
order; a fresh server and relay a visit. README.md §Network.

usage: network.py WORK OUT.jsonl CODED.jsonl ... [--rounds 8] [--first-round 0] [--forms lte,none] [--layout 400]
"""
import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lab/scripts"))
from order import order  # noqa: E402

# lab/links/forms.json's "lte" on claude/cell-profiles at 5004e821a, verbatim.
LTE = ["--delay-ms", "19", "--rate-kbit", "50000", "--rate-up-kbit", "19000", "--queue-ms", "800", "--loss", "0.06"]
SERVER_CORE, RELAY_CORE, CLIENT_CORES = "0", "3", "1-2"


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def cert(work):
    key, pem = work / "key.pem", work / "cert.pem"
    if not pem.exists():
        subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
                        "-keyout", key, "-out", pem, "-days", "2", "-nodes", "-subj", "/CN=localhost",
                        "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], check=True, capture_output=True)
    der = subprocess.run(["openssl", "x509", "-in", pem, "-outform", "DER"], check=True, capture_output=True).stdout
    return key, pem, subprocess.run(["openssl", "dgst", "-sha256", "-r"], input=der, check=True,
                                    capture_output=True).stdout.split()[0].decode()


def pack(work, tag):
    out = work / f"{tag}.sbnd"
    if not out.exists():
        subprocess.run([ROOT / "target/release/pack-series", "--metadata", work / tag / "metadata.json",
                        "--frames", work / tag, "--output", out], check=True, capture_output=True)
    return out


def visit(series, form, key, pem, sha, seed):
    srv = free_port()
    server = subprocess.Popen(["taskset", "-c", SERVER_CORE, ROOT / "target/release/series-server", "--port", str(srv),
                               "--bind", "127.0.0.1", "--series", series, "--cert-pem", pem, "--key-pem", key],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    relay, port, log = None, srv, ""
    try:
        if form == "lte":
            port = free_port()
            relay = subprocess.Popen(["taskset", "-c", RELAY_CORE, sys.executable, ROOT / "lab/scripts/link_impair.py",
                                      "--udp", f"{port}:{srv}", "--seed", str(seed), *LTE, "--self-timing"],
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            assert "READY" in relay.stdout.readline()
        time.sleep(0.3)
        r = subprocess.run(["taskset", "-c", CLIENT_CORES, ROOT / "lab/target/release/cold_fill", "--arm", "webtransport",
                            "--url", f"https://127.0.0.1:{port}/", "--cert-sha256", sha, "--bundle", series],
                           capture_output=True, text=True, timeout=600)
        got = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else {"error": r.stderr.strip()[-300:]}
    finally:
        if relay:
            relay.terminate()
            log = relay.communicate(timeout=30)[0]
        server.terminate()
        server.wait()
    late = re.findall(r"self-timing packets \d+ late p50 [\d.]+ p99 ([\d.]+)", log)
    return dict(got, relay_p99=float(late[-1]) if late else None, void=bool(relay) and (not late or "VOID" in log))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("coded", nargs="+", type=Path)
    ap.add_argument("--rounds", type=int, default=8)
    ap.add_argument("--first-round", type=int, default=0)
    ap.add_argument("--forms", default="lte,none")
    ap.add_argument("--layout", default="400")
    a = ap.parse_args()
    work = a.work.resolve()
    key, pem, sha = cert(work)
    cells = {}
    for p in a.coded:
        for r in map(json.loads, open(p)):
            if r["kind"] == "cell" and r["layout"] == a.layout:
                cells.setdefault(r["set"], []).append(f'{r["set"]}-q{r["q"]}-g{r["g"]}-{r["layout"]}')
    sets = sorted(cells)
    for rnd in range(a.first_round, a.first_round + a.rounds):
        for form in order(a.forms.split(","), rnd):
            for s in order(sets, rnd):
                base = f"{s}-q8-g{1 if s.startswith('dbts') else 8}-{a.layout}"
                units = [(t, False) for t in cells[s]] + [(base, True)]
                prev = None
                for tag, aa in order(units, rnd):
                    row = dict(round=rnd, form=form, set=s, cell=tag, aa=aa, prev=prev, bytes=pack(work, tag).stat().st_size,
                               **visit(pack(work, tag), form, key, pem, sha, 1000 + rnd))
                    with open(a.out, "a") as fh:
                        fh.write(json.dumps(row) + "\n")
                    print(rnd, form, tag, "A/A" if aa else "", row.get("last_ms"), row.get("error", ""),
                          "VOID" if row["void"] else "", flush=True)
                    prev = tag


if __name__ == "__main__":
    main()
