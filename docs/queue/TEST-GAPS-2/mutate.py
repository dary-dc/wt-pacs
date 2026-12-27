"""TEST-GAPS-2: plant each mutant in a work tree, run its suite, put the file back, append a row to rows.tsv.
usage: python3 mutate.py [--stage2] WORKTREE [ID...]   (no ID: every mutant, in the seeded order)"""
import os, random, re, signal, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mutants import M  # noqa: E402

SEED = 20261227
CARGO = "cargo test --quiet -p "
SUITES = {
    "envelope": [CARGO + "frame-envelope -p fod", CARGO + "series-server"],
    "server": [CARGO + "series-server"],
    "js": [f"bash {HERE}/js_unit.sh ."],
    "ts": ["bash client/transport/ts/build.sh >/dev/null", "node client/transport/ts/test/run.mjs", "bash client/transport/ts/product_test.sh"],
    "tel": ["bash client/telemetry/build.sh >/dev/null", "node client/telemetry/test/run.mjs", "node client/telemetry/test/session.mjs"],
    "ingest": [CARGO + "pacs-receiver -p series-bundle -p study-db -p pacs-verify -p pack-series"],
}
BROWSER = ["node client/contract/run.mjs", "bash client/contract/run_browser.sh", "bash client/viewer/run_check.sh", "bash client/contract/run_wire.sh"]
TS_BUILD = "bash client/transport/ts/build.sh >/dev/null"
# Stage 2, survivors only: the gate's further steps that reach the mutant's code (page.md §Method).
SUITES2 = {
    "envelope": [CARGO + "native-client", "cargo test --quiet -p series-server --features telemetry", BROWSER[3]],
    "server": [CARGO + "native-client", "cargo test --quiet -p series-server --features telemetry", BROWSER[3]],
    "js": BROWSER,
    "ts": [TS_BUILD] + BROWSER,
    "tel": [f"bash {HERE}/js_unit.sh ."] + BROWSER,
}
TIMEOUT = 600


def run(tree, cmd):
    t = time.monotonic()
    # Its own process group, so a hung test binary goes with its suite and starves no later mutant.
    p = subprocess.Popen(cmd, shell=True, cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        out, code = p.communicate(timeout=TIMEOUT)[0], p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        code, out = "timeout", ""
    return code, round(time.monotonic() - t), out


def outcome(tree, mut, suites):
    path = Path(tree) / mut["file"]
    src, times = path.read_text(), path.stat()
    if src.count(mut["old"]) != 1:
        return "not-planted", f"old text occurs {src.count(mut['old'])} times", 0
    path.write_text(src.replace(mut["old"], mut["new"]))
    spent = 0
    try:
        for cmd in suites[mut["suite"]]:
            code, secs, out = run(tree, cmd)
            spent += secs
            if code == "timeout":
                return "killed-timeout", cmd, spent
            if code != 0:
                built = "error[E" not in out and "could not compile" not in out
                failed = [l for l in out.splitlines() if re.search(r"FAIL|panicked|failed|Error|not ok", l)][:2]
                return ("killed" if built else "build-error"), cmd + " | " + " / ".join(failed)[:300], spent
        return "survived", "", spent
    finally:
        path.write_text(src)
        # Its old time too: the browser steps refuse a WASM build older than its sources (client/contract/browser_env.sh).
        os.utime(path, ns=(times.st_atime_ns, times.st_mtime_ns))
        if mut["suite"] == "ts":
            run(tree, TS_BUILD)
        if mut["suite"] == "tel":
            run(tree, "bash client/telemetry/build.sh >/dev/null")


def main():
    stage2 = sys.argv[1] == "--stage2"
    tree, ids = sys.argv[1 + stage2], set(sys.argv[2 + stage2:])
    order = list(M)
    random.Random(SEED).shuffle(order)
    rows = HERE / ("rows-stage2.tsv" if stage2 else "rows.tsv")
    if not rows.exists():
        rows.write_text("id\tfocus\tsuite\tfile\toutcome\tseconds\tby\n")
    done = {line.split("\t")[0] for line in rows.read_text().splitlines()[1:]}
    for mut in order:
        if (ids and mut["id"] not in ids) or mut["id"] in done:
            continue
        got, by, secs = outcome(tree, mut, SUITES2 if stage2 else SUITES)
        line = "\t".join([mut["id"], mut["focus"], mut["suite"], mut["file"], got, str(secs), by.replace("\t", " ").replace("\n", " ")])
        with rows.open("a") as f:
            f.write(line + "\n")
        print(mut["id"], got, secs, flush=True)


if __name__ == "__main__":
    main()
