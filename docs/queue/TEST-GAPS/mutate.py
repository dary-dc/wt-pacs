"""TEST-GAPS: plant each mutant in a work tree, run its suite, put the file back, append a row to rows.tsv.
usage: python3 mutate.py WORKTREE [ID...]   (no ID: every mutant, in the seeded order)"""
import os, random, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mutants import M  # noqa: E402

SEED = 20261222
CARGO = "cargo test --quiet -p "
SUITES = {
    "envelope": [CARGO + "frame-envelope -p fod", CARGO + "series-server"],
    "server": [CARGO + "series-server"],
    "js": [f"bash {HERE}/js_unit.sh ."],
    "ts": ["bash client/transport/ts/build.sh >/dev/null", "node client/transport/ts/test/run.mjs", "bash client/transport/ts/product_test.sh"],
    "ingest": [CARGO + "pacs-receiver -p series-bundle -p study-db -p pacs-verify -p pack-series"],
}
TIMEOUT = 900


def run(tree, cmd):
    t = time.monotonic()
    try:
        r = subprocess.run(cmd, shell=True, cwd=tree, capture_output=True, text=True, timeout=TIMEOUT)
        code, out = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        code, out = "timeout", ""
    return code, round(time.monotonic() - t), out


def outcome(tree, mut):
    path = Path(tree) / mut["file"]
    src = path.read_text()
    if src.count(mut["old"]) != 1:
        return "not-planted", f"old text occurs {src.count(mut['old'])} times", 0
    path.write_text(src.replace(mut["old"], mut["new"]))
    spent = 0
    try:
        for cmd in SUITES[mut["suite"]]:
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
        if mut["suite"] == "ts":
            run(tree, "bash client/transport/ts/build.sh >/dev/null")


def main():
    tree, ids = sys.argv[1], set(sys.argv[2:])
    order = list(M)
    random.Random(SEED).shuffle(order)
    rows = HERE / "rows.tsv"
    if not rows.exists():
        rows.write_text("id\tfocus\tsuite\tfile\toutcome\tseconds\tby\n")
    for mut in order:
        if ids and mut["id"] not in ids:
            continue
        got, by, secs = outcome(tree, mut)
        line = "\t".join([mut["id"], mut["focus"], mut["suite"], mut["file"], got, str(secs), by.replace("\t", " ").replace("\n", " ")])
        with rows.open("a") as f:
            f.write(line + "\n")
        print(mut["id"], got, secs, flush=True)


if __name__ == "__main__":
    main()
