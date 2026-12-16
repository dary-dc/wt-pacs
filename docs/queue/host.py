#!/usr/bin/env python3
"""The lab host's hold and jobs, one command each (docs/design/worker-usage.md N6; docs/queue-2026-12-09.md §The host is one at a time).

  host.py hold ROW                      take HOST-LOCK.md for ROW, or beat it when ROW already holds it
  host.py free ROW ["what was done"]    free it; the line goes to `last:`
  host.py run ROW WORD SCRIPT [ARG...] --commit REV [--timeout S]   ask lab/host/SCRIPT.sh, then wait as `wait` does
  host.py wait ROW JOB                  wait up to 9 minutes for JOB's answer, beating the hold; copy it to docs/queue/ROW/JOB/

Each prints one line. `run` and `wait` exit 0 when the job is answered, 3 while it still runs, 1 on a refusal.
The job's form is the runner's: `docs/design/lab-host.md` §2 on `claude/lab-host`.
"""
import argparse, json, os, re, sys, time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger import git, show, stamp, parse_stamp, publish, fetch, Blob  # noqa: E402

LOCK = "docs/queue/HOST-LOCK.md"
JOBS, RESULTS = "lab-host/jobs", "lab-host/results"
STALE_SECONDS = 3600
BEAT_SECONDS = 1800
WAIT_SECONDS = int(os.environ.get("HOST_WAIT_SECONDS", 540))
POLL_SECONDS = int(os.environ.get("HOST_POLL_SECONDS", 30))
STILL_RUNNING = 3
WORD, ARG = r"[a-z0-9-]+", r"[A-Za-z0-9._:=/-]{0,128}"
TITLE = "# The lab host's hold (docs/queue-2026-12-09.md §The host is one at a time)"


class Refused(Exception):
    pass


def lock_fields(text):
    return dict(re.findall(r"^(held by|since|heartbeat|last|taken): *(.*)$", text or "", re.M))


def holder(f):
    h = f.get("held by", "(free)")
    return None if h.startswith("(free)") else h


def lock_text(f):
    keys = ("held by", "since", "heartbeat", "taken", "last")
    return TITLE + "\n\n" + "".join(f"{k}: {f[k]}\n" for k in keys if f.get(k))


def held(old, row, now):
    """The lock after ROW holds it; Refused while another row's heartbeat is under an hour old."""
    f = lock_fields(old)
    h, t = holder(f), stamp(now)
    if h == row:
        return dict(f, heartbeat=t)
    hb = parse_stamp(f.get("heartbeat")) or parse_stamp(f.get("since"))
    if h is not None and hb is None:
        raise Refused(f"held by {h}, neither heartbeat nor since readable: free it by hand")
    stale = h is not None and (now - hb).total_seconds() >= STALE_SECONDS
    if h is not None and not stale:
        raise Refused(f"held by {h} since {f.get('since')}, heartbeat {f.get('heartbeat')}")
    taken = f"from {h}'s stale hold (heartbeat {f.get('heartbeat')})" if stale else None
    return {"held by": row, "since": t, "heartbeat": t, "taken": taken, "last": f.get("last")}


def freed(old, row, now, note):
    f = lock_fields(old)
    if holder(f) != row:
        raise Refused(f"{row} does not hold the host (held by {holder(f) or 'no one'})")
    t = stamp(now)
    last = f"{row}, {f.get('since')} to {t}" + (f": {note}" if note else "")
    return {"held by": "(free)", "since": t, "heartbeat": t, "last": last}


def write_lock(change, message):
    def build(tip):
        return {LOCK: lock_text(change(show(tip, LOCK), datetime.now(timezone.utc)))}

    try:
        publish(build, message)
    except Refused as e:
        sys.exit(f"refused: {e}")


def hold(args):
    write_lock(lambda old, now: held(old, args.row, now), f"HOST-LOCK: {args.row} holds the host")
    print(f"{args.row} holds the host")


def free(args):
    write_lock(lambda old, now: freed(old, args.row, now, args.note), f"HOST-LOCK: {args.row} frees the host")
    print(f"{args.row} freed the host")


def keep_held(row):
    """Refuses unless ROW holds the host; beats the hold when its heartbeat is half an hour old."""
    f = lock_fields(show(fetch(), LOCK))
    if holder(f) != row:
        sys.exit(f"refused: {row} does not hold the host (held by {holder(f) or 'no one'}): host.py hold {row} first")
    hb = parse_stamp(f.get("heartbeat"))
    if hb is None or (datetime.now(timezone.utc) - hb).total_seconds() >= BEAT_SECONDS:
        write_lock(lambda old, now: held(old, row, now), f"HOST-LOCK: {row} heartbeat")


def job_spec(args):
    if not re.fullmatch(WORD, args.word) or not re.fullmatch(WORD, args.script):
        sys.exit(f"refused: the word and the script match {WORD}")
    bad = [a for a in args.args if not re.fullmatch(ARG, a)]
    if bad or not 1 <= args.timeout <= 3600:
        sys.exit(f"refused: arguments match {ARG}, the timeout is 1 to 3600 s: {bad or args.timeout}")
    sha = git("rev-parse", "--verify", f"{args.commit}^{{commit}}", check=False).stdout.strip()
    if not sha:
        sys.exit(f"refused: {args.commit} is not a commit here")
    if not git("branch", "-r", "--contains", sha, check=False).stdout.strip():
        sys.exit(f"refused: {sha[:9]} is on no pushed branch; the runner would refuse it")
    if show(sha, f"lab/host/{args.script}.sh") is None:
        sys.exit(f"refused: lab/host/{args.script}.sh is not at {sha[:9]}")
    return {"commit": sha, "script": f"{args.script}.sh", "args": args.args, "timeout_s": args.timeout}


def run(args):
    spec = job_spec(args)
    keep_held(args.row)
    job = f"{datetime.now(timezone.utc):%Y%m%d-%H%M}-{args.word}"

    def build(tip):
        if show(tip, f"jobs/{job}.json") is not None:
            raise Refused(f"job {job} already asked")
        return {f"jobs/{job}.json": json.dumps(spec) + "\n"}

    try:
        publish(build, f"job: {args.row}, {job}", JOBS)
    except Refused as e:
        sys.exit(f"refused: {e}")
    wait_for(args.row, job)


def wait(args):
    if show(fetch(JOBS), f"jobs/{args.job}.json") is None:
        sys.exit(f"refused: no job {args.job} on {JOBS}")
    keep_held(args.row)
    wait_for(args.row, args.job)


def blobs(tip, folder):
    tree = git("ls-tree", "-r", tip, folder, check=False).stdout
    return {line.split("\t", 1)[1]: line.split()[2] for line in tree.splitlines()}


def wait_for(row, job):
    deadline = time.monotonic() + WAIT_SECONDS
    while True:
        tip = fetch(RESULTS)
        found = blobs(tip, f"results/{job}/")
        if f"results/{job}/status.json" in found:
            break
        if time.monotonic() >= deadline:
            print(f"{job} still running after {WAIT_SECONDS // 60} min: host.py wait {row} {job}")
            sys.exit(STILL_RUNNING)
        keep_held(row)
        time.sleep(min(POLL_SECONDS, max(0.0, deadline - time.monotonic())))
    status = json.loads(show(tip, f"results/{job}/status.json"))
    to = f"docs/queue/{row}/{job}/"
    copies = {to + path[len(f"results/{job}/"):]: sha for path, sha in found.items()}

    def build(tip):
        return None if blobs(tip, to) == copies else {p: Blob(sha) for p, sha in copies.items()}

    publish(build, f"{row}: the host's answer to {job}")
    print(f"{job} answered: {summary(status)}; copied to {to}")


def summary(status):
    if "refused" in status:
        return f"refused ({status['refused']})"
    if status.get("crashed"):
        return "the runner crashed during it"
    if status.get("scrubbed") is False:
        return f"withheld by the scrub ({status.get('why')})"
    return f"exit {status.get('exit')}" + (", timed out" if status.get("timed_out") else "")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("hold")
    h.add_argument("row")
    f = sub.add_parser("free")
    f.add_argument("row")
    f.add_argument("note", nargs="?")
    r = sub.add_parser("run")
    r.add_argument("row")
    r.add_argument("word")
    r.add_argument("script")
    r.add_argument("args", nargs="*")
    r.add_argument("--commit", required=True)
    r.add_argument("--timeout", type=int, default=900)
    w = sub.add_parser("wait")
    w.add_argument("row")
    w.add_argument("job")
    args = p.parse_args(argv)
    {"hold": hold, "free": free, "run": run, "wait": wait}[args.cmd](args)


if __name__ == "__main__":
    main()
