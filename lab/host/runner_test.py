#!/usr/bin/env python3
"""lab/host/runner.py: only an allowed script of a wt-pacs branch runs, and nothing that names the host is pushed."""
import atexit
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runner  # noqa: E402

ENV = {
    "LAB_PUBLIC_ADDR": "8.8.4.4",
    "LAB_PRIVATE_ADDR": "10.0.0.5",
    "LAB_NAME": "lab.example-owner.net",
    "LAB_PROVIDER": "ExampleCloud",
    "LAB_KERNEL_FLAVOUR": "excloud",
    "LAB_SRC": "/nowhere",
}
MACHINE = {"vm-1vcpu-plan": "<host>", "10.0.0.5": "<addr>", "172.17.0.1": "<addr>", "2001:db8::5": "<addr>",
           "c.example-dc.internal": "<host>"}
HIDDEN = runner.hidden_values(ENV, MACHINE)
GOOD = {"commit": "a" * 40, "script": "kernel.sh", "args": ["x=1", "a/b:c.d-e_f"], "timeout_s": 900}


def test_a_well_formed_job_passes_and_every_field_outside_the_allowlist_is_refused():
    assert runner.refusal(GOOD) is None
    bad = [
        {**GOOD, "script": "../runner.py"}, {**GOOD, "script": "x/kernel.sh"}, {**GOOD, "script": "Kernel.sh"},
        {**GOOD, "script": "kernel"}, {**GOOD, "script": "kernel.sh\n"}, {**GOOD, "args": ["a b"]},
        {**GOOD, "args": ["$(id)"]}, {**GOOD, "args": ["a;b"]}, {**GOOD, "args": ["x" * 129]}, {**GOOD, "args": "x"},
        {**GOOD, "args": [1]}, {**GOOD, "timeout_s": 0}, {**GOOD, "timeout_s": 3601}, {**GOOD, "timeout_s": True},
        {**GOOD, "timeout_s": "900"}, {**GOOD, "commit": "a" * 39}, {**GOOD, "commit": "A" * 40},
        {**GOOD, "commit": "main"}, {**GOOD, "env": {}}, {k: v for k, v in GOOD.items() if k != "args"}, None, [],
    ]
    for job in bad:
        assert runner.refusal(job), job
    assert runner.refusal({**GOOD, "args": ["x" * 128], "timeout_s": 3600}) is None


def test_every_host_value_is_replaced_whatever_its_case_and_an_address_only_whole():
    line = ("LAB.Example-Owner.NET at 8.8.4.4 and 10.0.0.5. via 172.17.0.1 on ExampleCloud, kernel 6.8.0-1012-EXCLOUD, "
            "host vm-1vcpu-plan.c.example-dc.internal; 10.0.0.50 and 8.8.4.44 are others")
    out = runner.scrub(line, HIDDEN)
    assert out == ("<name> at <addr> and <addr>. via <addr> on <provider>, kernel 6.8.0-1012-<provider>, "
                   "host <host>.<host>; 10.0.0.50 and 8.8.4.44 are others"), out


def test_the_name_s_parent_domain_is_hidden_as_a_wildcard_certificate_names_it():
    assert runner.scrub("subject: *.example-owner.net", HIDDEN) == "subject: *.<name>"


def test_an_address_as_reverse_dns_names_spell_it_dashed_or_reversed_is_replaced_and_refused_by_the_second_pass():
    """`dig -x`, `getent hosts`, `traceroute` and `ss -r` print these forms; the dotted rules match none of them."""
    v6 = "5.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.8.b.d.0.1.0.0.2.ip6.arpa"
    line = f"ip-8-8-4-4.pool 10-0-0-5.internal 4.4.8.8.IN-ADDR.ARPA 5.0.0.10.in-addr.arpa {v6}"
    assert runner.scrub(line, HIDDEN) == "ip-<addr>.pool <addr>.internal <addr> <addr> <addr>", runner.scrub(line, HIDDEN)
    for text in ["dashed=ip-8-8-4-4.provider-pool", "ptr 5.0.0.10.in-addr.arpa", v6.upper()]:
        assert runner.leak(text, HIDDEN) == "a host value (<addr>)", (text, runner.leak(text, HIDDEN))


def test_the_second_pass_refuses_what_the_first_does_not_replace():
    for text, kind in [
        ("peer 8.8.8.8 answered", "a global address"), ("connect to 8.8.8.8.", "a global address"),
        ("peer 2606:4700:4700::1111", "a global address"), ("github_pat_other", "a token's prefix"), ("-----BEGIN PRIVATE KEY-----", "a key block"),
        ("on hostexamplecloudx", "a host value (<provider>)"), ("from 10.0.0.5", "a host value (<addr>)"),
    ]:
        assert runner.leak(text, HIDDEN) == kind, (text, runner.leak(text, HIDDEN))


def test_the_second_pass_lets_private_reserved_and_version_strings_through():
    text = ("0.0.0.0 127.0.0.1 10.9.9.9 172.20.0.2 192.168.1.1 169.254.169.254 100.64.0.1 192.0.2.1 "
            "198.51.100.2 203.0.113.3 chromium 120.0.6099.109 rmem_max=4194304 udp_mem=18966 25288 37932")
    assert runner.leak(text, HIDDEN) is None


def test_the_machine_s_own_names_addresses_and_search_domains_are_hidden():
    with tempfile.TemporaryDirectory() as d:
        resolv = Path(d, "resolv.conf")
        resolv.write_text("nameserver 127.0.0.53\nsearch c.example-dc.internal plan.example.\noptions edns0\n")
        found = runner.machine(resolv)
    assert found["c.example-dc.internal"] == found["plan.example"] == found[socket.gethostname()] == "<host>", found
    assert "127.0.0.53" not in found and socket.getfqdn() in found
    assert all(found[a] == "<addr>" for a in subprocess.run(["hostname", "-I"], capture_output=True, text=True).stdout.split())


def sh(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def commit(repo, files, message):
    for name, text in files.items():
        Path(repo, name).parent.mkdir(parents=True, exist_ok=True)
        Path(repo, name).write_text(text)
    sh("git", "-C", repo, "add", "-A")
    sh("git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", message)
    return sh("git", "-C", repo, "rev-parse", "HEAD")


def lab_with(jobs, scripts, extra_branch=None):
    """A wt-pacs origin with `scripts` in lab/host/ on main, `jobs` on lab-host/jobs and an orphan lab-host/results,
    cloned as the setup clones them; `orphan` is a commit on a branch deleted before the runner's fetch."""
    root = Path(tempfile.mkdtemp())
    atexit.register(shutil.rmtree, root, True)
    work = root / "work"
    sh("git", "init", "-q", "-b", "main", work)
    good = commit(work, {f"lab/host/{n}": t for n, t in scripts.items()}, "scripts")
    orphan = commit(work, {"lab/host/gone.sh": "echo gone\n"}, "on a deleted branch")
    sh("git", "-C", work, "branch", "doomed", orphan)
    sh("git", "-C", work, "reset", "-q", "--hard", good)
    sh("git", "clone", "-q", work, root / "src")
    sh("git", "-C", work, "branch", "-D", "doomed")
    sh("git", "-C", work, "checkout", "-q", "--orphan", "lab-host/jobs")
    sh("git", "-C", work, "rm", "-rqf", ".")
    commit(work, {f"jobs/{i}.json": json.dumps(j) if not isinstance(j, str) else j for i, j in jobs(good, orphan).items()}, "jobs")
    sh("git", "-C", work, "checkout", "-q", "--orphan", runner.RESULTS_BRANCH)
    sh("git", "-C", work, "rm", "-rqf", ".")
    commit(work, {"README.md": "results\n"}, "readme")
    sh("git", "-C", work, "checkout", "-q", "main")
    sh("git", "clone", "-q", "--single-branch", "--branch", runner.RESULTS_BRANCH, work, root / "results-clone")
    (root / "state").mkdir()
    env = {**ENV, "HOME": str(root / "state"), "PATH": os.environ["PATH"],
           "LAB_SRC": str(root / "src"), "LAB_RESULTS": str(root / "results-clone"), "NOT_PASSED": "x"}
    return {**runner.lab_from(env), "origin": work}, root


def pushed(lab, job_id):
    """What wt-pacs's results branch holds for `job_id`, as a session fetching it would read it."""
    origin, branch = lab["origin"], runner.RESULTS_BRANCH
    names = sh("git", "-C", origin, "ls-tree", "-r", "--name-only", branch, f"results/{job_id}").split()
    return {n.removeprefix(f"results/{job_id}/"): sh("git", "-C", origin, "show", f"{branch}:{n}") for n in names}


def heads(repo):
    return sh("git", "-C", repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads").splitlines()


SCRIPTS = {
    "say.sh": 'echo "hello from $LAB_NAME at $LAB_PRIVATE_ADDR, args $*"; echo "passed: ${NOT_PASSED:-no}" >&2\n'
              'echo "row 1 on ExampleCloud" > "$RESULTS/rows.txt"\n',
    "peer.sh": 'echo "peer 8.8.8.8"\n',
    "secret.sh": 'echo "$1" > "$RESULTS/k.txt"\n',
    "binary.sh": 'printf "\\377\\376" > "$RESULTS/b.bin"\n',
    "slow.sh": "sleep 5\n",
    "named.sh": 'echo ok > "$RESULTS/$LAB_NAME.txt"\n',
    "addressed.sh": 'echo ok > "$RESULTS/8.8.8.8.txt"\n',
    "long.sh": "yes x | head -c 300000; echo end\n",
    "nice.sh": 'echo "niceness $(nice)"\n',
    "linked.sh": 'echo inside > "$RESULTS/real.txt"; ln -s real.txt "$RESULTS/link.txt"; ln -s "$1" "$RESULTS/out.txt"\n',
    "big.sh": 'head -c 1048577 /dev/zero | tr "\\0" x > "$RESULTS/big.txt"\n',
}


def test_a_job_s_output_and_files_reach_the_results_branch_scrubbed_and_only_the_job_s_environment_passes():
    lab, _ = lab_with(lambda good, _: {"20261208-0100-say": {**GOOD, "commit": good, "script": "say.sh", "args": ["a=1"]},
                                       "20261208-0101-long": {**GOOD, "commit": good, "script": "long.sh", "args": []}},
                      SCRIPTS)
    runner.one_pass(lab, HIDDEN)
    assert sh("git", "-C", lab["src"], "worktree", "list").count("\n") == 0, "a job's worktree is removed"
    long = pushed(lab, "20261208-0101-long")["out.txt"]
    assert len(long) == runner.OUT_BYTES - 1 and long.endswith("x\nend"), (len(long), long[-8:])
    got = pushed(lab, "20261208-0100-say")
    assert got["out.txt"] == "hello from <name> at <addr>, args a=1\npassed: no", got
    assert got["files/rows.txt"] == "row 1 on <provider>", got
    status = json.loads(got["status.json"])
    assert status["exit"] == 0 and status["script"] == "say.sh" and status["timed_out"] is False, status
    author = sh("git", "-C", lab["origin"], "log", "-1", "--format=%an %ae %cn %ce", runner.RESULTS_BRANCH)
    assert author == "lab-host lab-host@invalid lab-host lab-host@invalid", author


def test_a_pass_writes_wt_pacs_s_results_branch_alone_and_a_results_commit_vouches_for_no_job():
    lab, _ = lab_with(lambda good, _: {"20261208-0100-say": {**GOOD, "commit": good, "script": "say.sh", "args": []}},
                      SCRIPTS)
    before = heads(lab["origin"])
    runner.one_pass(lab, HIDDEN)
    after = heads(lab["origin"])
    changed = sorted(set(before) ^ set(after))
    assert [line.split()[0] for line in changed] == [f"refs/heads/{runner.RESULTS_BRANCH}"] * 2, changed
    answer = sh("git", "-C", lab["origin"], "rev-parse", runner.RESULTS_BRANCH)
    runner.git(lab["src"], "fetch", "--prune", "--quiet", "origin")
    assert runner.unreachable(lab["src"], {**GOOD, "commit": answer, "script": "say.sh"}) == \
        "script: not in lab/host/ at that commit"


def test_a_result_holding_a_global_address_a_token_s_prefix_a_binary_or_a_host_name_in_a_path_is_withheld_whole():
    lab, _ = lab_with(lambda good, _: {
        "20261208-0101-peer": {**GOOD, "commit": good, "script": "peer.sh", "args": []},
        "20261208-0102-secret": {**GOOD, "commit": good, "script": "secret.sh", "args": ["github_pat_x"]},
        "20261208-0103-binary": {**GOOD, "commit": good, "script": "binary.sh", "args": []},
        "20261208-0104-named": {**GOOD, "commit": good, "script": "named.sh", "args": []},
        "20261208-0105-addressed": {**GOOD, "commit": good, "script": "addressed.sh", "args": []},
    }, SCRIPTS)
    runner.one_pass(lab, HIDDEN)
    for job_id, why in [("20261208-0101-peer", "a global address"), ("20261208-0102-secret", "a token's prefix"),
                        ("20261208-0103-binary", "a file in $RESULTS is not text"),
                        ("20261208-0105-addressed", "a global address")]:
        got = pushed(lab, job_id)
        assert set(got) == {"status.json"}, (job_id, got)
        status = json.loads(got["status.json"])
        assert status["scrubbed"] is False and status["why"] == why and status["exit"] == 0, (job_id, status)
    assert set(pushed(lab, "20261208-0104-named")) == {"status.json", "out.txt", "files/<name>.txt"}


def test_a_commit_on_no_branch_a_missing_script_and_a_malformed_job_are_answered_refused_and_nothing_runs():
    lab, root = lab_with(lambda good, orphan: {
        "20261208-0200-orphan": {**GOOD, "commit": orphan, "script": "gone.sh", "args": []},
        "20261208-0201-missing": {**GOOD, "commit": good, "script": "absent.sh", "args": []},
        "20261208-0202-shape": {**GOOD, "commit": good, "script": "say.sh", "args": ["$(touch /tmp/x)"]},
        "20261208-0203-json": "{not json",
        "bad id": {**GOOD, "commit": good, "script": "say.sh", "args": []},
    }, SCRIPTS)
    runner.one_pass(lab, HIDDEN)
    for job_id, why in [("20261208-0200-orphan", "commit: not in a branch of wt-pacs"),
                        ("20261208-0201-missing", "script: not in lab/host/ at that commit"),
                        ("20261208-0202-shape", "args: each [A-Za-z0-9._:=/-]{0,128}"),
                        ("20261208-0203-json", "a job is exactly commit, script, args, timeout_s")]:
        assert json.loads(pushed(lab, job_id)["status.json"]) == {"refused": why}, job_id
    assert not (lab["results"] / "results" / "bad id").exists()
    assert sh("git", "-C", lab["src"], "worktree", "list").count("\n") == 0


def test_a_job_past_its_timeout_is_stopped_and_said_so_and_a_crash_is_answered_once():
    lab, _ = lab_with(lambda good, _: {"20261208-0300-slow": {**GOOD, "commit": good, "script": "slow.sh", "args": [],
                                                              "timeout_s": 1}}, SCRIPTS)
    runner.one_pass(lab, HIDDEN)
    status = json.loads(pushed(lab, "20261208-0300-slow")["status.json"])
    assert status["timed_out"] is True and status["exit"] == 124, status
    (lab["state"] / "running").mkdir(exist_ok=True)
    (lab["state"] / "running" / "20261208-0301-crash").write_text("x\n")
    (lab["state"] / "running" / "20261208-0300-slow").write_text("x\n")
    runner.recover(lab)
    runner.one_pass(lab, HIDDEN)
    assert json.loads(pushed(lab, "20261208-0301-crash")["status.json"]) == {"exit": None, "crashed": True}
    assert json.loads(pushed(lab, "20261208-0300-slow")["status.json"])["timed_out"] is True
    assert not list((lab["state"] / "running").iterdir())


def test_a_job_runs_once_at_niceness_10_and_its_results_skip_symbolic_links_and_stop_at_1_mib():
    """§2 of docs/design/lab-host.md: answered when `results/<id>/` exists, `nice -n 10`, links skipped, 1 MiB at most."""
    outside = Path(tempfile.mkdtemp(), "outside.txt")
    outside.write_text("a file outside $RESULTS\n")
    atexit.register(shutil.rmtree, outside.parent, True)
    lab, _ = lab_with(lambda good, _: {
        "20261208-0400-nice": {**GOOD, "commit": good, "script": "nice.sh", "args": []},
        "20261208-0401-linked": {**GOOD, "commit": good, "script": "linked.sh", "args": [str(outside)]},
        "20261208-0402-big": {**GOOD, "commit": good, "script": "big.sh", "args": []},
    }, SCRIPTS)
    runner.one_pass(lab, HIDDEN)
    runner.one_pass(lab, HIDDEN)
    log = sh("git", "-C", lab["origin"], "log", "--format=%s", runner.RESULTS_BRANCH).splitlines()
    assert log.count("results/20261208-0400-nice") == 1, log
    assert pushed(lab, "20261208-0400-nice")["out.txt"] == "niceness 10"
    assert set(pushed(lab, "20261208-0401-linked")) == {"status.json", "out.txt", "files/real.txt"}
    status = json.loads(pushed(lab, "20261208-0402-big")["status.json"])
    assert status["why"] == "$RESULTS holds more than 1 MiB", status


def test_a_result_rebased_onto_a_moved_results_branch_keeps_the_runner_s_identity():
    """A pass's `pull --rebase` recommits an unpushed result; git's default identity would be labrun@<the host's name>."""
    lab, _ = lab_with(lambda *_: {"skipped": "{}"}, SCRIPTS)
    runner.answer(lab["results"], "20261208-0500-local", {"exit": 0})
    elsewhere = Path(tempfile.mkdtemp())
    atexit.register(shutil.rmtree, elsewhere, True)
    sh("git", "clone", "-q", "--branch", runner.RESULTS_BRANCH, lab["origin"], elsewhere / "c")
    commit(elsewhere / "c", {"results/20261208-0501-other/status.json": "{}\n"}, "results/20261208-0501-other")
    sh("git", "-C", elsewhere / "c", "push", "-q", "origin", runner.RESULTS_BRANCH)
    runner.one_pass(lab, HIDDEN)
    who = sh("git", "-C", lab["origin"], "log", "-1", "--format=%s %cn %ce", runner.RESULTS_BRANCH)
    assert who == "results/20261208-0500-local lab-host lab-host@invalid", who


def test_recovery_prunes_a_worktree_whose_directory_a_crash_left_behind():
    """`recover` removes the crashed job's `tmp*` directory, so its worktree's record must be pruned too."""
    lab, _ = lab_with(lambda *_: {"skipped": "{}"}, SCRIPTS)
    runner.git(lab["src"], "worktree", "add", "--detach", "--quiet", str(lab["state"] / "tmpcrash" / "tree"), "HEAD")
    runner.recover(lab)
    assert sh("git", "-C", lab["src"], "worktree", "list").count("\n") == 0, sh("git", "-C", lab["src"], "worktree", "list")


def test_kernel_sh_prints_the_upstream_kernel_and_the_offloads_with_no_flavour_and_no_interface():
    """Stubs stand in for the machine: a cloud kernel's flavour, an interface named by its driver."""
    stubs = {
        "sysctl": 'echo "v-$2"',
        "ip": "echo 'default via 10.0.0.1 dev ens5 proto dhcp src 10.0.0.5 metric 100'",
        "ethtool": "printf 'Features for ens5:\\nrx-checksumming: on\\ngeneric-segmentation-offload: on\\n"
                   "rx-gro-list: off\\ntx-udp-segmentation: on [fixed]\\n'",
        "uname": "echo 6.8.0-1012-excloud",
        "nproc": "echo 1",
    }
    with tempfile.TemporaryDirectory() as d:
        for name, body in stubs.items():
            Path(d, name).write_text(f"#!/bin/sh\n{body}\n")
            Path(d, name).chmod(0o755)
        r = subprocess.run(["bash", HERE / "kernel.sh"], capture_output=True, text=True,
                           env={**os.environ, "PATH": f"{d}:{os.environ['PATH']}"})
    assert r.returncode == 0, r
    lines = r.stdout.splitlines()
    assert lines[:2] == ["net.ipv4.tcp_congestion_control=v-net.ipv4.tcp_congestion_control", "net.core.rmem_max=v-net.core.rmem_max"]
    assert lines[6:9] == ["generic-segmentation-offload: on", "rx-gro-list: off", "tx-udp-segmentation: on [fixed]"], lines
    assert "kernel=6.8.0" in lines and "nproc=1" in lines and lines[-1].startswith("MemTotal:"), lines
    assert "excloud" not in r.stdout and "ens5" not in r.stdout and "checksumming" not in r.stdout, r.stdout


def test_deploy_sh_refuses_a_malformed_commit_before_any_pull():
    r = subprocess.run(["bash", HERE / "deploy.sh", "main"], capture_output=True, text=True)
    assert r.returncode == 2 and "40 lowercase hex" in r.stdout, r


def fake_tools(d, *tools):
    """Each tool on PATH logs its arguments to `calls` and succeeds."""
    for tool in tools:
        Path(d, tool).write_text(f'#!/bin/sh\necho "{tool} $*" >> {d}/calls\n')
        Path(d, tool).chmod(0o755)
    return {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "LAB_SRC": "/src"}


def test_deploy_sh_runs_the_sampler_s_server_image_and_its_overlay_only_when_asked():
    """`stats` pulls both images' `-dev` tags and adds compose.stats.yml; any other word is refused."""
    commit = "a" * 40
    with tempfile.TemporaryDirectory() as d:
        env = fake_tools(d, "docker", "git")
        seen = {}
        for args in ([], ["stats"]):
            Path(d, "calls").write_text("")
            r = subprocess.run(["bash", HERE / "deploy.sh", commit, *args], capture_output=True, text=True, env=env)
            assert r.returncode == 0, r
            calls = Path(d, "calls").read_text().splitlines()
            seen[tuple(args)] = ([c.split()[-1] for c in calls if c.startswith("docker pull")],
                                 any("compose.stats.yml" in c for c in calls if " up -d" in c))
        assert seen[()] == ([f"ghcr.io/dary-dc/wt-pacs-server:{commit}", f"ghcr.io/dary-dc/wt-pacs-web:{commit}"], False), seen
        assert seen[("stats",)] == ([f"ghcr.io/dary-dc/wt-pacs-server:{commit}-dev",
                                     f"ghcr.io/dary-dc/wt-pacs-web:{commit}-dev"], True), seen
        for words in (["telemetry"], ["stats", "host"], ["host", "extra"]):
            r = subprocess.run(["bash", HERE / "deploy.sh", commit, *words], capture_output=True, text=True, env=env)
            assert r.returncode == 2 and "only stats" in r.stdout, (words, r)


def test_path_stats_sh_takes_each_running_server_s_rows_by_renaming_the_file_first():
    """A running server's rows land in $RESULTS/<service>.jsonl, read from the renamed file; a stopped server is said so."""
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as out:
        rows = '{"session_id":0,"closed":false}\n{"session_id":0,"closed":true}\n'
        Path(d, "docker").write_text(
            "#!/bin/sh\n"
            f'echo "docker $*" >> {d}/calls\n'
            'case "$1 $*" in\n'
            '  ps*service=server*) echo c0ffee ;;\n'
            f"  exec*) printf '{rows}' ;;\n"
            "esac\n")
        Path(d, "docker").chmod(0o755)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "RESULTS": out}
        r = subprocess.run(["bash", HERE / "path-stats.sh"], capture_output=True, text=True, env=env)
        assert r.returncode == 0, r
        assert r.stdout.splitlines() == ["server: 2 rows, 1 sessions closed", "exact: not running"], r.stdout
        assert Path(out, "server.jsonl").read_text() == rows.replace("\\n", "\n")
        assert not Path(out, "exact.jsonl").exists()
        script = next(c for c in Path(d, "calls").read_text().splitlines() if c.startswith("docker exec"))
        assert script.index("mv /tmp/path.jsonl") < script.index("cat /tmp/path-"), script


def test_the_image_workflow_s_lab_tag_carries_the_lab_levers_arms_sh_switches():
    """The `-dev` server is built with `telemetry` and `lab-levers`: `--send-window-follows-cwnd` exists only there."""
    workflow = (HERE.parent.parent / ".github/workflows/image.yml").read_text()
    builds = [line for line in workflow.splitlines() if "SERVER_FEATURES=" in line]
    assert len(builds) == 1, builds
    features = builds[0].split('SERVER_FEATURES="')[1].split('"')[0].split()
    assert {"telemetry", "lab-levers"} <= set(features), features


def test_deploy_sh_publishes_the_transport_only_when_asked():
    """`published` leaves out compose.host.yml and points the WebSocket at nginx; no mode, or `host`, keeps the host's network;
    each keeps no visit reports, whatever the runner's environment says."""
    commit = "a" * 40
    with tempfile.TemporaryDirectory() as d:
        for tool in ("docker", "git"):
            Path(d, tool).write_text(f'#!/bin/sh\necho "{tool} $* ws=$WS_URL exact=$EXACT_SERIES@$EXACT_WT_URL reports=$VISIT_REPORTS" >> {d}/calls\n')
            Path(d, tool).chmod(0o755)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "LAB_SRC": "/src", "LAB_NAME": "lab.example", "VISIT_REPORTS": "1"}
        ups = []
        for args in ([], ["host"], ["published"]):
            Path(d, "calls").write_text("")
            r = subprocess.run(["bash", HERE / "deploy.sh", commit, *args], capture_output=True, text=True, env=env)
            assert r.returncode == 0, r
            ups += [c for c in Path(d, "calls").read_text().splitlines() if " up -d" in c]
        assert [("compose.host.yml" in u, " ws=wss://lab.example/ " in u) for u in ups] == \
            [(True, False), (True, False), (False, True)], ups
        assert all(u.endswith(" reports=0") for u in ups), ups
        r = subprocess.run(["bash", HERE / "deploy.sh", commit, "bridge"], capture_output=True, text=True, env=env)
        assert r.returncode == 2 and "host, published or pair" in r.stdout, r


def test_deploy_sh_pairs_an_exact_server_only_when_asked():
    """`pair` runs the exact server on the host's network under its profile, named to the page as the host's 4434; every
    other mode removes an earlier pair's exact server before it starts, and starts none."""
    commit = "a" * 40
    with tempfile.TemporaryDirectory() as d:
        for tool in ("docker", "git"):
            Path(d, tool).write_text(f'#!/bin/sh\necho "{tool} $* exact=$EXACT_SERIES@$EXACT_WT_URL series=$SERIES" >> {d}/calls\n')
            Path(d, tool).chmod(0o755)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "LAB_SRC": "/src", "LAB_NAME": "lab.example"}
        calls = {}
        for args in (["host"], ["published"], ["pair", "v-q8-g8", "v"]):
            Path(d, "calls").write_text("")
            r = subprocess.run(["bash", HERE / "deploy.sh", commit, *args], capture_output=True, text=True, env=env)
            assert r.returncode == 0, r
            calls[args[0]] = [c for c in Path(d, "calls").read_text().splitlines() if c.startswith("docker compose")]
        up = [c for c in calls["pair"] if " up -d" in c]
        assert len(up) == 1 and "--profile pair" in up[0] and "compose.host.yml" in up[0], calls["pair"]
        assert up[0].endswith("exact=v@https://lab.example:4434/ series=v-q8-g8"), up[0]
        assert not any(" rm " in c for c in calls["pair"]), calls["pair"]
        for mode in ("host", "published"):
            rm = [c for c in calls[mode] if " rm -sf exact" in c]
            ups = [c for c in calls[mode] if " up -d" in c]
            assert rm and calls[mode].index(rm[0]) < calls[mode].index(ups[0]), calls[mode]
            assert "--profile pair" not in ups[0] and "exact=@ " in ups[0], ups[0]
        r = subprocess.run(["bash", HERE / "deploy.sh", commit, "pair", "v-q8-g8"], capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "exact series" in r.stderr, r


def test_deploy_sh_takes_stats_after_any_mode():
    """`stats` last, after `published` or a `pair`, still pulls the `-dev` server and adds compose.stats.yml to that mode's files."""
    commit = "a" * 40
    with tempfile.TemporaryDirectory() as d:
        env = {**fake_tools(d, "docker", "git"), "LAB_NAME": "lab.example"}
        for words, host_yml, pair in ((["published", "stats"], False, False), (["pair", "v-q8-g8", "v", "stats"], True, True)):
            Path(d, "calls").write_text("")
            r = subprocess.run(["bash", HERE / "deploy.sh", commit, *words], capture_output=True, text=True, env=env)
            assert r.returncode == 0, r
            calls = Path(d, "calls").read_text().splitlines()
            up = next(c for c in calls if " up -d" in c)
            assert f"docker pull -q ghcr.io/dary-dc/wt-pacs-server:{commit}-dev" in calls, calls
            assert ("compose.stats.yml" in up, "compose.host.yml" in up, "--profile pair" in up) == (True, host_yml, pair), up


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
