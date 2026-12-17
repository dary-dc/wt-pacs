#!/usr/bin/env python3
"""Claims of start-worker.yml's job conditions, read with GitHub's case-insensitive string equality."""
import copy, re, sys
from pathlib import Path
import yaml

WORKFLOW = Path(__file__).resolve().parent.parent / ".github/workflows/start-worker.yml"
CLAUSE = re.compile(r"([\w.]+) (==|!=) (?:'([^']*)'|([\w.]+))")

def resolve(ctx, path):
    for key in path.split("."):
        ctx = ctx.get(key, "") if isinstance(ctx, dict) else ""
    return ctx

def holds(expr, ctx):
    """GitHub's precedence: && binds before ||, as Python's and before or."""
    def value(m):
        left, op, lit, ref = m.groups()
        right = lit if lit is not None else resolve(ctx, ref)
        return str((str(resolve(ctx, left)).lower() == str(right).lower()) == (op == "=="))
    py = CLAUSE.sub(value, expr).replace("&&", " and ").replace("||", " or ")
    assert re.fullmatch(r"(\s|\(|\)|True|False|and|or)*", py), f"condition this test cannot read: {expr}"
    return eval(py, {"__builtins__": {}})

REAL = {
    "github": {"event_name": "workflow_run", "repository": "dary-dc/wt-pacs", "event": {"workflow_run": {
        "event": "push", "head_branch": "claude/work-ledger",
        "head_repository": {"full_name": "dary-dc/wt-pacs"}}}},
    "needs": {"ready": {"outputs": {"rows": "ROW-A"}}},
}
SCHEDULED = {"github": {"event_name": "schedule", "repository": "dary-dc/wt-pacs", "event": {}},
             "needs": {"ready": {"outputs": {"rows": "ROW-A"}}}}

def variant(**changes):
    ctx = copy.deepcopy(REAL)
    for path, value in changes.items():
        *parents, last = path.split("__")
        node = ctx
        for p in parents:
            node = node[p]
        node[last] = value
    return ctx

RUN = "github__event__workflow_run__"
FORGED = {
    "fork pull request named ledger-push": variant(**{RUN + "event": "pull_request", RUN + "head_repository": {"full_name": "someone/wt-pacs"}}),
    "pull request from the work branch itself": variant(**{RUN + "event": "pull_request"}),
    "push to another branch": variant(**{RUN + "head_branch": "claude/other"}),
    "push in a fork, on a branch named claude/work-ledger": variant(**{RUN + "head_repository": {"full_name": "someone/wt-pacs"}}),
    "workflow_dispatch of ledger-push": variant(**{RUN + "event": "workflow_dispatch"}),
}
# Each clause of guard 1, and the event that only it blocks.
ONLY_BLOCKED_BY = {
    "github.event.workflow_run.event == 'push'": "pull request from the work branch itself",
    "github.event.workflow_run.head_branch == 'claude/work-ledger'": "push to another branch",
    "github.event.workflow_run.head_repository.full_name == github.repository": "push in a fork, on a branch named claude/work-ledger",
}

def main():
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    conditions = {name: " ".join(jobs[name]["if"].split()) for name in ("ready", "start")}
    fails = []
    def claim(ok, text):
        print(("ok   " if ok else "FAIL ") + text)
        ok or fails.append(text)

    # The real push of the work branch passes both jobs.
    for job, expr in conditions.items():
        claim(holds(expr, REAL), f"{job}: the real ledger push passes")
    # Every forged run is refused by both jobs, so the environment's token is never reached.
    for job, expr in conditions.items():
        for name, ctx in FORGED.items():
            claim(not holds(expr, ctx), f"{job}: refuses {name}")
    # The scheduled run passes both jobs; it carries no workflow_run, so only its event name lets it through.
    for job, expr in conditions.items():
        claim(holds(expr, SCHEDULED), f"{job}: the scheduled run passes")
    # start needs a row listed by ready, whichever event started the run.
    for name, ctx in (("ledger push", REAL), ("scheduled run", SCHEDULED)):
        ctx = copy.deepcopy(ctx); ctx["needs"]["ready"]["outputs"]["rows"] = ""
        claim(not holds(conditions["start"], ctx), f"start: {name} with nothing listed starts nothing")
    # Each clause is needed: with it made always true, the run it alone blocks reaches start.
    for clause, forged in ONLY_BLOCKED_BY.items():
        assert clause in conditions["start"], f"start lost its clause: {clause}"
        weakened = conditions["start"].replace(clause, "github.repository == github.repository")
        claim(holds(weakened, FORGED[forged]), f"without [{clause}], {forged} would reach start")
    # The row names start fires are checked against the row pattern before any request.
    claim("^[A-Z][A-Z0-9-]+$" in (WORKFLOW.parent.parent.parent / "scripts/start-worker.sh").read_text(), "start-worker.sh checks the row pattern")
    # ready holds no secret and reads only; no cache anywhere.
    text = WORKFLOW.read_text()
    claim(jobs["ready"].get("permissions") == {"contents": "read"} and "secrets." not in yaml.safe_dump(jobs["ready"]), "ready: contents read, no secret")
    claim("actions/cache" not in text and "environment" not in jobs["ready"], "no cache; only start names the environment")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
