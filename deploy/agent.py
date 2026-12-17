#!/usr/bin/env python3
"""The deploy host's agent: a commit asked on wt-pacs's `deploy-host/requests` deployed by that commit's
`deploy/deploy.sh`, one at a time, answered on its `deploy-host/results` with every host value scrubbed out.
deploy/README.md §Deploying from a session."""
import fcntl
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lab" / "host"))
from runner import COMMIT, JOB_ID, OUT_BYTES, answer, cleaned, git, hidden_of, machine, now  # noqa: E402

REQUESTS = "origin/deploy-host/requests"
RESULTS_BRANCH = "deploy-host/results"
BRANCHES = ("origin/claude/release-v0", "origin/main")
TIMEOUT_S = 1800
IDENTITY = ["-c", "user.name=deploy-host", "-c", "user.email=deploy-host@invalid"]
# Inside the clone's deploy/, so the script's own `cd` lands in the clone; never a path a commit tracks.
SCRIPT = "deploy/.requested-deploy.sh"


def refusal(request):
    if not isinstance(request, dict) or set(request) != {"commit"}:
        return "a request is exactly commit"
    if not isinstance(request["commit"], str) or not COMMIT.fullmatch(request["commit"]):
        return "commit: 40 lowercase hex"
    return None


def undeployable(clone, commit):
    """Why `commit` may not be deployed, or None: it is in claude/release-v0 or main as fetched, and has deploy.sh."""
    def holds(*args):
        return subprocess.run(["git", "-C", str(clone), *args], stderr=subprocess.DEVNULL).returncode == 0
    if not any(holds("merge-base", "--is-ancestor", commit, branch) for branch in BRANCHES):
        return "commit: in neither claude/release-v0 nor main"
    if not holds("cat-file", "-e", f"{commit}:deploy/deploy.sh"):
        return "commit: no deploy/deploy.sh"
    return None


def env_values(clone):
    """deploy/.env's name and address, to their placeholders, and the name; deploy/host-setup.sh writes them."""
    lines = (clone / "deploy" / ".env").read_text().splitlines()
    env = dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))
    name = env.get("DOMAIN", "")
    return {name: "<name>", env.get("PUBLISH_ADDR", ""): "<addr>"}, name


def deploy(agent, commit):
    """The commit's own deploy/deploy.sh, run in the clone deploy.sh uses; its status and its output's last 256 KiB."""
    clone, script = agent["clone"], agent["clone"] / SCRIPT
    script.write_text(git(clone, "show", f"{commit}:deploy/deploy.sh"))
    try:
        with tempfile.TemporaryFile() as log:
            started, clock = now(), time.monotonic()
            exit_code = subprocess.run(
                ["timeout", "--kill-after=30", str(TIMEOUT_S), "bash", str(script), commit], cwd=clone,
                env={k: v for k, v in agent["env"].items() if k in ("HOME", "PATH")},
                stdout=log, stderr=subprocess.STDOUT).returncode
            status = {"exit": exit_code, "started": started, "ended": now(), "commit": commit,
                      "timed_out": time.monotonic() - clock >= TIMEOUT_S}
            log.seek(max(0, os.fstat(log.fileno()).st_size - OUT_BYTES))
            text = log.read().decode("utf-8", "replace")
    finally:
        script.unlink(missing_ok=True)
    return status, text


def take(agent, request_id, hidden):
    """Answers one request: refused, or deployed and scrubbed, or deployed and withheld."""
    try:
        request = json.loads(git(agent["clone"], "show", f"{REQUESTS}:requests/{request_id}.json"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        request = None
    why = refusal(request) or undeployable(agent["clone"], request["commit"])
    if why:
        return answer(agent["results"], request_id, {"refused": why}, identity=IDENTITY)
    running = agent["state"] / "running" / request_id
    running.parent.mkdir(exist_ok=True)
    running.write_text(request["commit"] + "\n")
    status, text = deploy(agent, request["commit"])
    texts, why = cleaned({"out.txt": text}, hidden)
    answer(agent["results"], request_id, status | ({"scrubbed": False, "why": why} if why else {}), texts, identity=IDENTITY)
    running.unlink()


def answered(agent, request_id):
    return (agent["results"] / "results" / request_id).exists()


def recover(agent):
    """A request a crash left running is answered so, and the script it ran removed."""
    for leftover in sorted((agent["state"] / "running").glob("*")):
        if not answered(agent, leftover.name):
            answer(agent["results"], leftover.name, {"exit": None, "crashed": True}, identity=IDENTITY)
        leftover.unlink()
    (agent["clone"] / SCRIPT).unlink(missing_ok=True)


def push(agent):
    git(agent["results"], "push", "--quiet", "origin", f"HEAD:refs/heads/{RESULTS_BRANCH}")


def one_pass(agent, hidden):
    git(agent["clone"], "fetch", "--prune", "--quiet", "origin")
    git(agent["results"], *IDENTITY, "pull", "--rebase", "--quiet", "origin", RESULTS_BRANCH)
    try:
        listed = git(agent["clone"], "ls-tree", "--name-only", f"{REQUESTS}:requests").splitlines()
    except subprocess.CalledProcessError:
        listed = []
    for request_id in sorted(n.removesuffix(".json") for n in listed if n.endswith(".json")):
        if not JOB_ID.fullmatch(request_id):
            print(f"skipped requests/{request_id}.json: an id is YYYYMMDD-HHMM-<[a-z0-9-]+>", flush=True)
        elif not answered(agent, request_id):
            take(agent, request_id, hidden)
            push(agent)
    push(agent)


def agent_from(env):
    return {"clone": Path(env["DEPLOY_CLONE"]), "results": Path(env["DEPLOY_RESULTS"]), "state": Path(env["HOME"]),
            "env": env}


def main():
    agent = agent_from(os.environ)
    with open(agent["state"] / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        values, name = env_values(agent["clone"])
        hidden = hidden_of(values, name, machine())
        recover(agent)
        while True:
            try:
                one_pass(agent, hidden)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
                print(f"pass failed: {e.cmd[:4]} exit {getattr(e, 'returncode', 'timeout')}", flush=True)
            time.sleep(60)


if __name__ == "__main__":
    main()
