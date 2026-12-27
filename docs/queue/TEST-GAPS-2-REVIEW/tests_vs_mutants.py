"""TEST-GAPS-2-REVIEW: each new test on claude/test-gaps-2, clean then with its mutant; rows to tests.tsv.
usage: python3 tests_vs_mutants.py WORKTREE"""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mutants import M
BY = {m["id"]: m for m in M}
TEL = "bash client/telemetry/build.sh >/dev/null && node client/telemetry/test/run.mjs"
TESTS = {
    "I07": "cargo test --quiet -p pacs-receiver an_addition_adding_a_key_is_refused",
    "I03": "cargo test --quiet -p pacs-receiver a_package_with_two_exam_groups_is_refused",
    "S07": "cargo test --quiet -p series-server the_first_exact_entry_keeps_the_fill",
    "S19": "cargo test --quiet -p series-server the_reports_kept_count_toward_the_days_cap",
    "C07": "node client/paint/paint-worker.test.mjs",
    "C11": "node client/transport/downloader.test.mjs",
    "C24": TEL,
}
def run(tree, cmd):
    p = subprocess.run(cmd, shell=True, cwd=tree, capture_output=True, text=True, timeout=1200)
    tail = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()][-1:] or [""]
    return p.returncode, tail[0][:200]
tree = sys.argv[1]
out = HERE / "tests.tsv"
rows = ["id\tclean\tmutant\tmutant's last line"]
for id, cmd in TESTS.items():
    clean = run(tree, cmd)[0]
    m = BY[id]; path = Path(tree) / m["file"]; src = path.read_text()
    assert src.count(m["old"]) == 1, id
    path.write_text(src.replace(m["old"], m["new"]))
    try:
        code, last = run(tree, cmd)
    finally:
        path.write_text(src)
    rows.append(f"{id}\t{'pass' if clean == 0 else 'FAIL'}\t{'fails' if code else 'PASSES'}\t{last}")
    print(rows[-1], flush=True)
run(tree, TEL)
out.write_text("\n".join(rows) + "\n")
