#!/usr/bin/env python3
"""The lab host's pull runner: jobs from wt-pacs's `lab-host/jobs`, one at a time, answered on its `lab-host/results` with
every host value scrubbed out. docs/design/lab-host.md §2 and §3."""
import fcntl
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "net-client"))
from scrub import IPV4, IPV6, is_global, names  # noqa: E402

JOBS = "origin/lab-host/jobs"
RESULTS_BRANCH = "lab-host/results"
JOB_ID = re.compile(r"\d{8}-\d{4}-[a-z0-9-]+")
SCRIPT = re.compile(r"[a-z0-9-]+\.sh")
ARG = re.compile(r"[A-Za-z0-9._:=/-]{0,128}")
COMMIT = re.compile(r"[0-9a-f]{40}")
MAX_TIMEOUT_S = 3600
OUT_BYTES = 256 * 1024
FILES_BYTES = 1024 * 1024
PLACEHOLDERS = {
    "LAB_PUBLIC_ADDR": "<addr>",
    "LAB_PRIVATE_ADDR": "<addr>",
    "LAB_NAME": "<name>",
    "LAB_PROVIDER": "<provider>",
    "LAB_KERNEL_FLAVOUR": "<provider>",
}
# A results commit carries no identity of the host's (git's default would be labrun@<hostname>).
IDENTITY = ["-c", "user.name=lab-host", "-c", "user.email=lab-host@invalid"]


def git(repo, *args, timeout=300):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, timeout=timeout).stdout


def is_address(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def machine(resolv=Path("/etc/resolv.conf")):
    """What this machine calls itself, beside /etc/wt-pacs-lab/env's values: its names, addresses and search domains."""
    found = {socket.gethostname(): "<host>", socket.getfqdn(): "<host>"}
    found |= {a: "<addr>" for a in subprocess.run(["hostname", "-I"], capture_output=True, text=True).stdout.split()}
    for line in resolv.read_text().splitlines() if resolv.exists() else []:
        words = line.split()
        if words and words[0] in ("search", "domain"):
            found |= {d.rstrip("."): "<host>" for d in words[1:]}
    return found


def hidden_values(env, found):
    return hidden_of({env.get(key, ""): placeholder for key, placeholder in PLACEHOLDERS.items()}, env.get("LAB_NAME", ""), found)


def hidden_of(values, name, found):
    """Each value a result must never hold, to its placeholder; the name's parent domains too, as a certificate names them."""
    hidden = found | values
    if name and not is_address(name):
        hidden |= {parent: "<name>" for parent in names(f"https://{name}/")[2:]}
    hidden = {v.lower(): p for v, p in hidden.items() if v not in ("", "localhost")}
    return hidden | {s: p for v, p in hidden.items() if is_address(v) for s in reverse_dns_spellings(v)}


def reverse_dns_spellings(address):
    """Reversed under in-addr.arpa or ip6.arpa, and an IPv4 address dashed (`ip-a-b-c-d`): names, matched anywhere."""
    ip = ipaddress.ip_address(address)
    return [ip.reverse_pointer] + ([address.replace(".", "-")] if ip.version == 4 else [])


def scrub(text, hidden):
    for value in sorted((v for v in hidden if not is_address(v)), key=len, reverse=True):
        text = re.sub(re.escape(value), hidden[value], text, flags=re.I)
    for form in (IPV4, IPV6):
        text = form.sub(lambda m: hidden.get(m.group().lower(), m.group()), text)
    return text


def leak(text, hidden):
    """The second pass: why `text` may not be pushed, or None. It names a kind, never the value."""
    lowered = text.lower()
    for value, placeholder in hidden.items():
        if not is_address(value) and value in lowered:
            return f"a host value ({placeholder})"
    for form in (IPV4, IPV6):
        for m in form.finditer(text):
            if m.group().lower() in hidden:
                return f"a host value ({hidden[m.group().lower()]})"
            if is_global(m.group()):
                return "a global address"
    if "github_pat_" in lowered:
        return "a token's prefix"
    if "-----BEGIN" in text:
        return "a key block"
    return None


def refusal(job):
    """Why `job` (the parsed file) may not run, or None. Its commit's reachability is `unreachable`'s."""
    if not isinstance(job, dict) or set(job) != {"commit", "script", "args", "timeout_s"}:
        return "a job is exactly commit, script, args, timeout_s"
    if not isinstance(job["commit"], str) or not COMMIT.fullmatch(job["commit"]):
        return "commit: 40 lowercase hex"
    if not isinstance(job["script"], str) or not SCRIPT.fullmatch(job["script"]):
        return "script: [a-z0-9-]+.sh, a file of lab/host/"
    if not isinstance(job["args"], list) or not all(isinstance(a, str) and ARG.fullmatch(a) for a in job["args"]):
        return "args: each [A-Za-z0-9._:=/-]{0,128}"
    t = job["timeout_s"]
    if type(t) is not int or not 1 <= t <= MAX_TIMEOUT_S:
        return f"timeout_s: an integer from 1 to {MAX_TIMEOUT_S}"
    return None


def unreachable(src, job):
    """Why the job's script at its commit is not this repository's own, or None: docs/design/lab-host.md §2 (forks)."""
    try:
        branches = git(src, "branch", "-r", "--contains", job["commit"])
    except subprocess.CalledProcessError:
        return "commit: not in a branch of wt-pacs"
    if not branches.strip():
        return "commit: not in a branch of wt-pacs"
    if subprocess.run(["git", "-C", str(src), "cat-file", "-e", f"{job['commit']}:lab/host/{job['script']}"],
                      stderr=subprocess.DEVNULL).returncode:
        return "script: not in lab/host/ at that commit"
    return None


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(src, work, job, env):
    """Runs the job in a fresh worktree; its status, its output's last 256 KiB, and the files it left in $RESULTS."""
    tree, out = work / "tree", work / "results"
    out.mkdir()
    git(src, "worktree", "add", "--detach", "--quiet", str(tree), job["commit"])
    try:
        started, clock = now(), time.monotonic()
        with open(work / "out", "wb") as log:
            exit_code = subprocess.run(
                ["timeout", "--kill-after=30", str(job["timeout_s"]), "nice", "-n", "10",
                 "bash", f"lab/host/{job['script']}", *job["args"]],
                cwd=tree, env={**env, "RESULTS": str(out)}, stdout=log, stderr=subprocess.STDOUT).returncode
        status = {"exit": exit_code, "started": started, "ended": now(), "commit": job["commit"],
                  "script": job["script"], "timed_out": time.monotonic() - clock >= job["timeout_s"]}
    finally:
        git(src, "worktree", "remove", "--force", str(tree))
    with open(work / "out", "rb") as log:
        log.seek(max(0, (work / "out").stat().st_size - OUT_BYTES))
        text = log.read().decode("utf-8", "replace")
    return status, text, out


def result_texts(text, out):
    """`out.txt` and $RESULTS' files, by their path in `results/<id>/`; or why they cannot be pushed."""
    texts, size = {"out.txt": text}, 0
    for path in sorted(out.rglob("*")):
        if path.is_file() and not path.is_symlink():
            try:
                texts[f"files/{path.relative_to(out)}"] = path.read_text()
            except UnicodeDecodeError:
                return {}, "a file in $RESULTS is not text"
            size += path.stat().st_size
    return ({}, "$RESULTS holds more than 1 MiB") if size > FILES_BYTES else (texts, None)


def cleaned(texts, hidden):
    """Every path and text scrubbed, then read again by the second pass; or why not one of them may be pushed."""
    clean = {scrub(path, hidden): scrub(text, hidden) for path, text in texts.items()}
    why = next(filter(None, (leak(t, hidden) for t in [*clean, *clean.values()])), None)
    return ({}, why) if why else (clean, None)


def answer(results, job_id, status, texts=None, identity=IDENTITY):
    """Writes and commits `results/<id>/`: the status and the texts it is given, nothing else."""
    target = results / "results" / job_id
    for path, text in (texts or {}).items():
        (target / path).parent.mkdir(parents=True, exist_ok=True)
        (target / path).write_text(text)
    target.mkdir(parents=True, exist_ok=True)
    (target / "status.json").write_text(json.dumps(status, indent=1) + "\n")
    git(results, "add", f"results/{job_id}")
    git(results, *identity, "commit", "-q", "-m", f"results/{job_id}")


def take(lab, job_id, hidden):
    """Answers one job: refused, or run and scrubbed, or run and withheld."""
    try:
        job = json.loads(git(lab["src"], "show", f"{JOBS}:jobs/{job_id}.json"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        job = None
    why = refusal(job) or unreachable(lab["src"], job)
    if why:
        return answer(lab["results"], job_id, {"refused": why})
    running = lab["state"] / "running" / job_id
    running.parent.mkdir(exist_ok=True)
    running.write_text(job["commit"] + "\n")
    env = {k: v for k, v in lab["env"].items() if k in ("HOME", "PATH") or k.startswith("LAB_")}
    with tempfile.TemporaryDirectory(dir=lab["state"]) as work:
        status, text, out = run(lab["src"], Path(work), job, env)
        texts, why = result_texts(text, out)
        texts, why = cleaned(texts, hidden) if texts else (texts, why)
        answer(lab["results"], job_id, status | ({"scrubbed": False, "why": why} if why else {}), texts)
    running.unlink()


def answered(lab, job_id):
    return (lab["results"] / "results" / job_id).exists()


def recover(lab):
    """A job a crash left running is answered so, and its working directory and worktree removed."""
    for leftover in sorted((lab["state"] / "running").glob("*")):
        if not answered(lab, leftover.name):
            answer(lab["results"], leftover.name, {"exit": None, "crashed": True})
        leftover.unlink()
    for work in lab["state"].glob("tmp*"):
        shutil.rmtree(work, ignore_errors=True)
    git(lab["src"], "worktree", "prune")


def push(lab):
    git(lab["results"], "push", "--quiet", "origin", f"HEAD:refs/heads/{RESULTS_BRANCH}")


def one_pass(lab, hidden):
    git(lab["src"], "fetch", "--prune", "--quiet", "origin")
    git(lab["results"], *IDENTITY, "pull", "--rebase", "--quiet", "origin", RESULTS_BRANCH)
    try:
        listed = git(lab["src"], "ls-tree", "--name-only", f"{JOBS}:jobs").splitlines()
    except subprocess.CalledProcessError:
        listed = []
    for job_id in sorted(n.removesuffix(".json") for n in listed if n.endswith(".json")):
        if not JOB_ID.fullmatch(job_id):
            print(f"skipped jobs/{job_id}.json: an id is YYYYMMDD-HHMM-<[a-z0-9-]+>", flush=True)
        elif not answered(lab, job_id):
            take(lab, job_id, hidden)
            push(lab)
    push(lab)


def lab_from(env):
    return {"src": Path(env["LAB_SRC"]), "results": Path(env["LAB_RESULTS"]), "state": Path(env["HOME"]), "env": env}


def main():
    lab = lab_from(os.environ)
    with open(lab["state"] / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        hidden = hidden_values(os.environ, machine())
        recover(lab)
        while True:
            try:
                one_pass(lab, hidden)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
                print(f"pass failed: {e.cmd[:4]} exit {getattr(e, 'returncode', 'timeout')}", flush=True)
            time.sleep(60)


if __name__ == "__main__":
    main()
