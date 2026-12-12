#!/usr/bin/env python3
"""lab/host/arms.py: only allowlisted server flags run, arms alternate ABBA on the host's clock, and the deploy is put back."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import arms  # noqa: E402

BASE = {"server": ["--bind", "10.0.0.5", "--websocket"], "exact": ["--bind", "10.0.0.5", "--port", "4434", "--websocket"]}


def fake_docker(d, fail_on_up=0):
    """`docker` on PATH: the deploy's running services and config; each `up` logs the command its override gives
    `server`, and the `fail_on_up`-th one fails."""
    config = json.dumps({"services": {s: {"command": c} for s, c in BASE.items()}})
    Path(d, "docker").write_text(f"""#!/usr/bin/env python3
import json, sys
from pathlib import Path
args = sys.argv[1:]
if "ps" in args and "--services" in args:
    print("server\\nexact\\nweb")
elif "config" in args:
    print({config!r})
elif "up" in args:
    override = args[len(args) - args[::-1].index("-f")]
    calls = Path({str(Path(d, 'ups'))!r})
    ups = calls.read_text().splitlines() if calls.exists() else []
    services = json.loads(Path(override).read_text())["services"]
    ups.append(json.dumps({{"server": services["server"]["command"], "exact": services["exact"]["command"],
                           "up": args[args.index("up"):]}}))
    calls.write_text("\\n".join(ups) + "\\n")
    sys.exit(1 if len(ups) == {fail_on_up} else 0)
""")
    Path(d, "docker").chmod(0o755)


def fake_helper(d, apply_exit=0):
    """The egress helper link-profile.sh calls: each call logged as `<utc ms> <args>`; `apply` takes half a second."""
    Path(d, "helper").write_text(f"""#!/usr/bin/env bash
[[ $1 == apply ]] && sleep 0.5
echo "$(date +%s%3N) $*" >>{str(Path(d, 'helper.log'))!r}
[[ $1 == apply ]] && exit {apply_exit}
exit 0
""")
    Path(d, "helper").chmod(0o755)


def job(args, fail_on_up=0, apply_exit=0):
    """arms.sh run as the runner runs it; its exit, its output, the switch log's rows, each `up`'s commands and each call
    to the egress helper as (utc ms, its words)."""
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as results:
        fake_docker(d, fail_on_up)
        fake_helper(d, apply_exit)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "RESULTS": results, "LAB_SRC": "/src", "EGRESS_PROFILE": str(Path(d, "helper"))}
        r = subprocess.run(["bash", HERE / "arms.sh", *args], capture_output=True, text=True, env=env, timeout=60)
        log = Path(results, "switch.jsonl")
        rows = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        ups = [json.loads(line) for line in Path(d, "ups").read_text().splitlines()] if Path(d, "ups").exists() else []
        calls = Path(d, "helper.log").read_text().splitlines() if Path(d, "helper.log").exists() else []
        r.helper = [(int(c.split()[0]), c.split()[1:]) for c in calls]
        return r, rows, ups


def test_only_the_allowlisted_flags_with_well_formed_values_are_taken():
    assert arms.parsed(["slot_s=60", "blocks=2", "A", "B:initial-window-bytes=38400", "B:congestion=bbr"]) == (
        60, 2, False, None, {"A": [], "B": ["--initial-window-bytes", "38400", "--congestion", "bbr"]})
    assert arms.parsed(["stats", "blocks=1", "slot_s=5", "profile=lte-40", "P", "R:stream-mode=per-frame-asks-first", "W:send-window-follows-cwnd"])[2:] == (
        True, "lte-40", {"P": [], "R": ["--stream-mode", "per-frame-asks-first"], "W": ["--send-window-follows-cwnd"]})
    bad = [
        ["A", "B:root=/etc"], ["A", "B:force-pool-reads"], ["A", "B:send-window-follows-cwnd=1"], ["A", "B:congestion"],
        ["A", "B:initial-window-bytes=1e6"], ["A", "B:congestion=bbr;id"], ["a", "B"], ["A"], ["A", "B", "C", "D", "E"],
        ["A", "B:bbr-delivery-rate=1"],
        ["A", "AAAA"], ["A", "B:--congestion=bbr"], ["profile=lte 40", "A", "B"], ["profile=", "A", "B"], ["profile=../x", "A", "B"],
    ]
    for words in bad:
        try:
            arms.parsed(["slot_s=1", "blocks=1", *words])
        except ValueError:
            continue
        raise AssertionError(f"{words} was taken")
    for words in (["blocks=1", "A", "B"], ["slot_s=0", "blocks=1", "A", "B"], ["slot_s=1", "blocks=x", "A", "B"]):
        try:
            arms.parsed(words)
        except ValueError:
            continue
        raise AssertionError(f"{words} was taken")


def test_four_arms_take_a_balanced_square_and_the_delivery_rate_flag():
    assert arms.parsed(["slot_s=90", "blocks=4", "B", "R:congestion=cubic-restart", "C:congestion=cubic-classify", "AR:bbr-delivery-rate"])[4] == {
        "B": [], "R": ["--congestion", "cubic-restart"], "C": ["--congestion", "cubic-classify"], "AR": ["--bbr-delivery-rate"]}
    slots = arms.schedule(["B", "R", "C", "AR"], 4)
    rows = [[label for b, label in slots if b == block] for block in range(4)]
    for position in range(4):
        assert sorted(row[position] for row in rows) == ["AR", "B", "C", "R"], rows
    after = [(row[i], row[i + 1]) for row in rows for i in range(3)]
    assert len(set(after)) == 12, after


def test_a_slot_keeps_each_session_s_closing_row_and_its_row_of_largest_window():
    rows = [{"session_id": 1, "closed": False, "cwnd": 10}, {"session_id": 2, "closed": False, "cwnd": 50},
            {"session_id": 1, "closed": False, "cwnd": 90}, {"session_id": 1, "closed": False, "cwnd": 30},
            {"session_id": 2, "closed": False, "cwnd": 40}, {"session_id": 1, "closed": True, "cwnd": 20}]
    text = "".join(json.dumps(r) + "\n" for r in rows)
    assert [json.loads(line) for line in arms.kept(text).splitlines()] == [rows[1], rows[2], rows[5]]
    assert arms.kept("") == ""
    with tempfile.TemporaryDirectory() as d:
        Path(d, "path-stats.sh").write_text(f"cat > \"$RESULTS/server.jsonl\" <<'ROWS'\n{text}ROWS\n")
        here, arms.HERE = arms.HERE, Path(d)
        try:
            arms.collect(d, 3, "AR")
        finally:
            arms.HERE = here
        assert Path(d, "slot-003-AR", "server.jsonl").read_text() == arms.kept(text)


def test_two_arms_run_abba_and_three_a_balanced_square():
    assert [label for _, label in arms.schedule(["A", "B"], 4)] == list("ABBAABBA")
    slots = arms.schedule(["P", "R", "W"], 6)
    assert [b for b, _ in slots] == [b for b in range(6) for _ in range(3)]
    rows = [[label for b, label in slots if b == block] for block in range(6)]
    for position in range(3):
        assert sorted(row[position] for row in rows) == sorted("PRW" * 2), rows
    after = [(row[i], row[i + 1]) for row in rows for i in range(2)]
    assert {pair: after.count(pair) for pair in after} == {p: 2 for p in after}, after


def test_a_refused_word_touches_no_server():
    r, rows, ups = job(["slot_s=1", "blocks=1", "A", "B:root=/etc"])
    assert r.returncode == 2 and "only congestion" in r.stdout, r
    assert rows == [] and ups == []


def test_each_slot_recreates_every_server_with_its_arm_s_flags_logs_it_and_the_deploy_is_put_back():
    r, rows, ups = job(["slot_s=1", "blocks=2", "A", "B:initial-window-bytes=38400"])
    assert r.returncode == 0, r
    b = ["--initial-window-bytes", "38400"]
    assert [u["server"] for u in ups] == [BASE["server"], BASE["server"] + b, BASE["server"] + b, BASE["server"], BASE["server"]]
    assert [u["exact"] for u in ups] == [BASE["exact"], BASE["exact"] + b, BASE["exact"] + b, BASE["exact"], BASE["exact"]]
    assert all({"--force-recreate", "--wait", "--no-build", "server", "exact"} <= set(u["up"]) for u in ups), ups
    assert all("web" not in u["up"] for u in ups), ups
    slots, restored = rows[:-1], rows[-1]
    assert [(s["slot"], s["block"], s["arm"]) for s in slots] == [(0, 0, "A"), (1, 0, "B"), (2, 1, "B"), (3, 1, "A")]
    assert all(s["end"] - s["start"] >= 1000 for s in slots), slots
    assert all(a["end"] <= b["start"] for a, b in zip(slots, slots[1:])), slots
    assert set(restored) == {"restored"} and restored["restored"] >= slots[-1]["end"]


def test_a_switch_that_fails_still_puts_the_deploy_back():
    r, rows, ups = job(["slot_s=1", "blocks=1", "A", "B:congestion=bbr"], fail_on_up=2)
    assert r.returncode != 0, r
    assert [u["server"] for u in ups] == [BASE["server"], BASE["server"] + ["--congestion", "bbr"], BASE["server"]]
    assert [row.get("arm") for row in rows] == ["A", None] and "restored" in rows[-1]


def test_the_runner_s_timeout_still_puts_the_deploy_back():
    """SIGTERM, as `timeout` sends it, during a slot: the servers are recreated as deployed and the log says so."""
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as results:
        fake_docker(d)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "RESULTS": results, "LAB_SRC": "/src"}
        job = subprocess.Popen(["timeout", "2", "bash", HERE / "arms.sh", "slot_s=60", "blocks=1", "A", "B:congestion=bbr"], env=env)
        assert job.wait(timeout=30) == 124
        ups = [json.loads(line)["server"] for line in Path(d, "ups").read_text().splitlines()]
        assert ups == [BASE["server"], BASE["server"]], ups
        assert "restored" in json.loads(Path(results, "switch.jsonl").read_text().splitlines()[-1])


def test_a_profile_is_on_for_every_slot_and_taken_off_after_the_deploy_is_put_back():
    """HOST-LINK-PROFILE-REVIEW M1: the profile and the arms in one job, since the runner runs one job at a time."""
    r, rows, ups = job(["slot_s=1", "blocks=1", "profile=lte-40", "A", "B:congestion=bbr"])
    assert r.returncode == 0, r
    assert [words for _, words in r.helper] == [["apply", "lte-40", str(2 * 61 + 60 + 60)], ["show"], ["clear"]], r.helper
    (applied, _), (cleared, _) = r.helper[0], r.helper[-1]
    assert applied <= rows[0]["start"] and cleared >= rows[-1]["restored"], (r.helper, rows)
    assert [u["server"] for u in ups] == [BASE["server"], BASE["server"] + ["--congestion", "bbr"], BASE["server"]]


def test_the_profile_comes_off_when_a_switch_fails_or_the_runner_s_timeout_ends_the_job():
    r, rows, ups = job(["slot_s=1", "blocks=1", "profile=lte-40", "A", "B:congestion=bbr"], fail_on_up=2)
    assert r.returncode != 0 and [w[0] for _, w in r.helper] == ["apply", "show", "clear"], r
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as results:
        fake_docker(d)
        fake_helper(d)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "RESULTS": results, "LAB_SRC": "/src", "EGRESS_PROFILE": str(Path(d, "helper"))}
        job_ = subprocess.Popen(["timeout", "3", "bash", HERE / "arms.sh", "slot_s=60", "blocks=1", "profile=lte-40", "A", "B"], env=env)
        assert job_.wait(timeout=30) == 124
        assert [line.split()[1] for line in Path(d, "helper.log").read_text().splitlines()] == ["apply", "show", "clear"]


def test_a_profile_that_cannot_be_put_on_serves_no_arm():
    r, rows, ups = job(["slot_s=1", "blocks=1", "profile=lte-40", "A", "B:congestion=bbr"], apply_exit=1)
    assert r.returncode != 0 and "before the profile was on" in r.stderr, r
    assert rows == [{"restored": rows[0]["restored"]}] and [u["server"] for u in ups] == [BASE["server"]], (rows, ups)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
