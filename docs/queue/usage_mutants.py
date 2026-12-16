#!/usr/bin/env python3
"""Break the usage and week-report scripts one way at a time, in a copy, and check that their tests fail each time."""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ["usage.py", "usage_hook.py", "statusline_usage.py", "usage_test.py", "usage_hook_test.py", "statusline_usage_test.py",
         "week_report.py", "week_report_test.py"]
TESTS = ["usage_test.py", "usage_hook_test.py", "statusline_usage_test.py", "week_report_test.py"]
MUTANTS = [  # (file, text, replacement)
    ("usage.py", 'by_id[key]["out"] = max(by_id[key]["out"], r["out"])', 'by_id[key + "x"] = r; order.append(key + "x")'),
    ("usage.py", 'or msg.get("model", "").startswith("<")', ''),
    ("usage.py", 'r["side"] = r["side"] or side', 'r["side"] = r["side"]'),
    ("usage.py", '"w5m": cc.get("ephemeral_5m_input_tokens", w_all - w1h) or 0', '"w5m": w_all'),
    ("usage.py", 'if any(prev["t"] < c <= cur["t"] for c in compactions):', 'if False:'),
    ("usage.py", 'short = held - cur["read"]', 'short = cur["w5m"] + cur["w1h"]'),
    ("usage.py", '"start_load": (main[0]["input"]', '"start_load": (main[-1]["input"]'),
    ("usage.py", 'r["read"] * rd', 'r["read"]'),
    ("usage.py", 'r["w1h"] * WRITE_1H', 'r["w1h"] * WRITE_5M'),
    ("usage_hook.py", 'env=dict(os.environ, **AUTHOR)', 'env=None'),
    ("usage_hook.py", 'env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, "index"))', 'env = None'),
    ("usage_hook.py", '> SNAPSHOT_MAX_AGE', '> 10 * SNAPSHOT_MAX_AGE'),
    ("usage_hook.py", 'os.environ.get("USAGE_ACCOUNT", "")', '"max"'),
    ("usage_hook.py", '+ (["-p", parent] if parent else [])', ''),
    ("usage_hook.py", 'rec = record(hook)', 'rec = record(hook); rec["first"] = rec["first"] or "x"'),
    ("statusline_usage.py", 'os.replace(tmp, SNAPSHOT)', 'pass'),
    ("statusline_usage.py", 'if "used_percentage" not in week:', 'if not rl:'),
    ("week_report.py", 'record.get("account") == "max"', 'record.get("account") in ("max", "pro")'),
    ("week_report.py", "(?: UTC|Z)", " UTC"),
    ("week_report.py", 'sys.exit(f"week_report.py: DONE.log line not read: {line}")', "continue"),
    ("week_report.py", 'm = re.match(rf"^({ROW}):", s)', 'm = re.match(rf"^(?:queue: )?({ROW})[: ]", s)'),
    ("week_report.py", 'not (blocked or t - last >= STALL)', 'not blocked'),
    ("week_report.py", 'not (blocked or t - last >= STALL)', 'not t - last >= STALL'),
    ("week_report.py", 'counts[max(0, -(-9 * len(counts) // 10) - 1)]', 'counts[9 * len(counts) // 10]'),
    ("week_report.py", 'f"--until={until:%Y-%m-%d} 23:59:59"', 'f"--until={until:%Y-%m-%d %H:%M}"'),
    ("week_report.py", 'thousands(sum(sizes) // len(sizes))', 'thousands(round(sum(sizes) / len(sizes)))'),
    ("week_report.py", '(?:$| \\(| as )', ''),
    ("week_report.py", 're.sub(r"-FIX(-\\d+)?$", "", r)', 're.sub(r"-FIX$", "", r)'),
    ("week_report.py", '- timedelta(days=7) != since', '- timedelta(days=7) > since'),
    ("week_report.py", 'LINE_DOC_FLOOR = 10_000', 'LINE_DOC_FLOOR = 5_000'),
]


def run(d):
    return all(subprocess.run([sys.executable, "-I", os.path.join(d, t)], capture_output=True).returncode == 0 for t in TESTS)


def main():
    with tempfile.TemporaryDirectory() as d:
        for f in FILES:
            shutil.copy(os.path.join(HERE, f), d)
        shutil.copytree(os.path.join(HERE, "usage_fixture"), os.path.join(d, "usage_fixture"))
        shutil.copytree(os.path.join(HERE, "usage"), os.path.join(d, "usage"))
        assert run(d), "the tests fail before any mutant"
        survived = 0
        for i, (f, old, new) in enumerate(MUTANTS, 1):
            src = open(os.path.join(HERE, f), encoding="utf-8").read()
            assert src.count(old) == 1, f"mutant {i}: {old!r} is not in {f} exactly once"
            open(os.path.join(d, f), "w", encoding="utf-8").write(src.replace(old, new))
            caught = not run(d)
            shutil.copy(os.path.join(HERE, f), d)
            survived += not caught
            print(f"{'caught  ' if caught else 'SURVIVED'} {i:2} {f}: {old[:70]}")
        print(f"{len(MUTANTS) - survived} of {len(MUTANTS)} caught")
        sys.exit(1 if survived else 0)


if __name__ == "__main__":
    main()
