#!/usr/bin/env python3
"""deploy/agent.py: only a commit of claude/release-v0 or main is deployed, by its own deploy.sh, one request at a time,
each answered once, and nothing that names the host is pushed."""
import atexit
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402

NAME, ADDR = "viewer.example-owner.net", "8.8.4.4"
MACHINE = {"vm-arm-plan": "<host>", "10.0.0.5": "<addr>"}
HIDDEN = agent.hidden_of({NAME: "<name>", ADDR: "<addr>"}, NAME, MACHINE)


def sh(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def commit(repo, files, message):
    for name, text in files.items():
        Path(repo, name).parent.mkdir(parents=True, exist_ok=True)
        Path(repo, name).write_text(text)
    sh("git", "-C", repo, "add", "-A")
    sh("git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", message)
    return sh("git", "-C", repo, "rev-parse", "HEAD")


def deploy_sh(version, body=""):
    """A deploy.sh that says which version it is, where it runs, and what it was asked; `body` after."""
    return ('cd "$(dirname "$(readlink -f "$0")")/.."\n'
            f'echo "version {version} asked $1 at $(git rev-parse HEAD)"\n'
            'echo "checked at $(sed -n "s/^DOMAIN=//p" deploy/.env), passed: ${NOT_PASSED:-no}"\n'
            'echo "$1" >> "$HOME/ran"\n' + body)


def host_with(requests, bodies=None):
    """A wt-pacs origin: `main` (no deploy.sh, then version A), `claude/release-v0` (version B and bodies' commits),
    `claude/other` (version C), a commit on a branch deleted before the agent's fetch; `requests(commits)` on
    deploy-host/requests; the deploy clone at version A with its deploy/.env, and the results clone."""
    root = Path(tempfile.mkdtemp())
    atexit.register(shutil.rmtree, root, True)
    work = root / "work"
    sh("git", "init", "-q", "-b", "main", work)
    c = {"bare": commit(work, {"README.md": "wt-pacs\n"}, "no deploy.sh")}
    c["a"] = commit(work, {"deploy/deploy.sh": deploy_sh("A")}, "A")
    sh("git", "-C", work, "checkout", "-q", "-b", "claude/release-v0")
    c["b"] = commit(work, {"deploy/deploy.sh": deploy_sh("B")}, "B")
    for word, body in (bodies or {}).items():
        c[word] = commit(work, {"deploy/deploy.sh": deploy_sh(word, body)}, word)
    sh("git", "-C", work, "checkout", "-q", "-b", "claude/other", c["a"])
    c["other"] = commit(work, {"deploy/deploy.sh": deploy_sh("C")}, "C")
    sh("git", "-C", work, "checkout", "-q", "-b", "doomed", c["a"])
    c["gone"] = commit(work, {"deploy/deploy.sh": deploy_sh("D")}, "D")
    sh("git", "-C", work, "checkout", "-q", "main")
    sh("git", "clone", "-q", work, root / "clone")
    sh("git", "-C", work, "branch", "-D", "doomed")
    Path(root / "clone/deploy/.env").write_text(f"DOMAIN={NAME}\nPUBLISH_ADDR={ADDR}\nSERIES=s1\n")
    sh("git", "-C", work, "checkout", "-q", "--orphan", "deploy-host/requests")
    sh("git", "-C", work, "rm", "-rqf", ".")
    commit(work, {f"requests/{i}.json": r if isinstance(r, str) else json.dumps(r) for i, r in requests(c).items()},
           "requests")
    sh("git", "-C", work, "checkout", "-q", "--orphan", agent.RESULTS_BRANCH)
    sh("git", "-C", work, "rm", "-rqf", ".")
    commit(work, {"README.md": "results\n"}, "readme")
    sh("git", "-C", work, "checkout", "-q", "main")
    sh("git", "clone", "-q", "--single-branch", "--branch", agent.RESULTS_BRANCH, work, root / "results-clone")
    (root / "state").mkdir()
    env = {"HOME": str(root / "state"), "PATH": os.environ["PATH"], "DEPLOY_CLONE": str(root / "clone"),
           "DEPLOY_RESULTS": str(root / "results-clone"), "NOT_PASSED": "x"}
    return {**agent.agent_from(env), "origin": work}, c


def pushed(host, request_id):
    """What wt-pacs's results branch holds for `request_id`, as a session fetching it would read it."""
    origin, branch = host["origin"], agent.RESULTS_BRANCH
    names = sh("git", "-C", origin, "ls-tree", "-r", "--name-only", branch, f"results/{request_id}").split()
    return {n.removeprefix(f"results/{request_id}/"): sh("git", "-C", origin, "show", f"{branch}:{n}") for n in names}


def ran(host):
    path = host["state"] / "ran"
    return path.read_text().split() if path.exists() else []


def test_a_release_commit_is_deployed_by_its_own_deploy_sh_in_the_clone_scrubbed_with_only_home_and_path():
    host, c = host_with(lambda c: {"20261217-0500-b": {"commit": c["b"]}})
    agent.one_pass(host, HIDDEN)
    got = pushed(host, "20261217-0500-b")
    assert got["out.txt"] == f"version B asked {c['b']} at {c['a']}\nchecked at <name>, passed: no", got
    status = json.loads(got["status.json"])
    assert status["exit"] == 0 and status["commit"] == c["b"] and status["timed_out"] is False, status
    assert not (host["clone"] / agent.SCRIPT).exists(), "the requested script is removed"
    author = sh("git", "-C", host["origin"], "log", "-1", "--format=%an %ae %cn %ce", agent.RESULTS_BRANCH)
    assert author == "deploy-host deploy-host@invalid deploy-host deploy-host@invalid", author


def test_a_main_commit_is_deployed_and_requests_run_one_after_another_oldest_first():
    host, c = host_with(lambda c: {"20261217-0502-b": {"commit": c["b"]}, "20261217-0501-a": {"commit": c["a"]}})
    agent.one_pass(host, HIDDEN)
    assert ran(host) == [c["a"], c["b"]], ran(host)
    assert pushed(host, "20261217-0501-a")["out.txt"].startswith("version A"), pushed(host, "20261217-0501-a")


def test_a_request_is_answered_once():
    host, c = host_with(lambda c: {"20261217-0500-b": {"commit": c["b"]}})
    agent.one_pass(host, HIDDEN)
    agent.one_pass(host, HIDDEN)
    assert ran(host) == [c["b"]], ran(host)


def test_a_commit_off_the_two_branches_a_pruned_one_one_without_deploy_sh_and_a_malformed_request_are_refused():
    host, c = host_with(lambda c: {
        "20261217-0501-other": {"commit": c["other"]}, "20261217-0502-gone": {"commit": c["gone"]},
        "20261217-0503-bare": {"commit": c["bare"]}, "20261217-0504-extra": {"commit": c["b"], "script": "x.sh"},
        "20261217-0505-short": {"commit": c["b"][:39]}, "20261217-0506-ref": {"commit": "main"},
        "20261217-0507-json": "{not json", "20261217-0508-list": [c["b"]], "Bad_Name": {"commit": c["b"]},
    })
    agent.one_pass(host, HIDDEN)
    assert ran(host) == [], ran(host)
    want = {"other": "commit: in neither claude/release-v0 nor main", "gone": "commit: in neither claude/release-v0 nor main",
            "bare": "commit: no deploy/deploy.sh", "extra": "a request is exactly commit",
            "short": "commit: 40 lowercase hex", "ref": "commit: 40 lowercase hex",
            "json": "a request is exactly commit", "list": "a request is exactly commit"}
    for i, (word, why) in enumerate(want.items(), 1):
        got = pushed(host, f"20261217-050{i}-{word}")
        assert got == {"status.json": json.dumps({"refused": why}, indent=1)}, (word, got)
    assert pushed(host, "Bad_Name") == {}


def test_a_result_holding_a_global_address_or_a_key_block_is_withheld_whole():
    bodies = {"peer": 'echo "peer 8.8.8.8"\n', "key": 'echo "-----BEGIN OPENSSH PRIVATE KEY-----"\n'}
    host, c = host_with(lambda c: {"20261217-0501-peer": {"commit": c["peer"]},
                                   "20261217-0502-key": {"commit": c["key"]}}, bodies)
    agent.one_pass(host, HIDDEN)
    for request_id, why in [("20261217-0501-peer", "a global address"), ("20261217-0502-key", "a key block")]:
        got = pushed(host, request_id)
        assert list(got) == ["status.json"], got
        status = json.loads(got["status.json"])
        assert status["scrubbed"] is False and status["why"] == why and status["exit"] == 0, status


def test_the_env_s_name_its_parent_domain_its_address_and_the_machine_s_names_are_hidden():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "deploy").mkdir()
        Path(d, "deploy/.env").write_text(f"# a comment\nDOMAIN={NAME}\nPUBLISH_ADDR={ADDR}\nWT_URL=https://{NAME}:4433/\n")
        values, name = agent.env_values(Path(d))
    hidden = agent.hidden_of(values, name, MACHINE)
    line = f"Viewer.Example-Owner.NET *.example-owner.net {ADDR} 10.0.0.5 ip-8-8-4-4 vm-arm-plan"
    assert agent.cleaned({"out.txt": line}, hidden)[0]["out.txt"] == "<name> *.<name> <addr> <addr> ip-<addr> <host>"


def test_a_deploy_past_its_timeout_is_stopped_and_said_so_and_a_crash_is_answered_once():
    host, c = host_with(lambda c: {"20261217-0501-slow": {"commit": c["slow"]}}, {"slow": "sleep 5\n"})
    timeout, agent.TIMEOUT_S = agent.TIMEOUT_S, 1
    try:
        agent.one_pass(host, HIDDEN)
    finally:
        agent.TIMEOUT_S = timeout
    status = json.loads(pushed(host, "20261217-0501-slow")["status.json"])
    assert status["timed_out"] is True and status["exit"] == 124, status
    (host["state"] / "running").mkdir(exist_ok=True)
    (host["state"] / "running" / "20261217-0600-crashed").write_text(c["b"] + "\n")
    (host["clone"] / agent.SCRIPT).write_text("left by a crash\n")
    agent.recover(host)
    agent.push(host)
    agent.recover(host)
    assert json.loads(pushed(host, "20261217-0600-crashed")["status.json"]) == {"exit": None, "crashed": True}
    assert sh("git", "-C", host["origin"], "log", "--format=%s", agent.RESULTS_BRANCH).count("crashed") == 1
    assert not (host["clone"] / agent.SCRIPT).exists()


def test_a_second_agent_on_the_same_host_exits_at_once_and_deploys_nothing():
    host, c = host_with(lambda c: {"20261217-0500-b": {"commit": c["b"]}})
    env = {"HOME": str(host["state"]), "PATH": os.environ["PATH"], "DEPLOY_CLONE": str(host["clone"]),
           "DEPLOY_RESULTS": str(host["results"])}
    with open(host["state"] / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        second = subprocess.run([sys.executable, str(HERE / "agent.py")], env=env, capture_output=True, timeout=30)
    assert second.returncode != 0 and b"BlockingIOError" in second.stderr, second
    assert ran(host) == [] and pushed(host, "20261217-0500-b") == {}


def test_a_pass_writes_wt_pacs_s_results_branch_alone():
    host, c = host_with(lambda c: {"20261217-0500-b": {"commit": c["b"]}})
    heads = lambda: sh("git", "-C", host["origin"], "for-each-ref", "--format=%(refname) %(objectname)").splitlines()
    before = heads()
    agent.one_pass(host, HIDDEN)
    changed = sorted(set(heads()) - set(before))
    assert [line.split()[0] for line in changed] == [f"refs/heads/{agent.RESULTS_BRANCH}"], changed


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
