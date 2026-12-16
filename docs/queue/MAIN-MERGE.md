state: done
started: 2026-12-16 14:05 UTC
heartbeat: 2026-12-16 14:38 UTC
by: 61ctz9Qa
outputs: claude/main-merge 568440b40, PR 554

## Resume

2026-12-16 14:28 UTC: draft PR 554 open; ingest/tools.sh then full gate --brief running on 568440b40; next: push gate log, update PR 554 body, done
2026-12-16 14:18 UTC: draft PR 554 open; full gate --brief running on 568440b40 with docker and .venv; next: push gate log, update PR 554 body, done
2026-12-16 14:17 UTC: prerequisites built; full gate --brief running on 568440b40 (log to /tmp/wt-ledger/docs/queue/MAIN-MERGE/gate.log); next: push log, draft PR into claude/release-v0, done
2026-12-16 14:07 UTC: merge + worker-start.md fix + line doc pushed (568440b40); gate --brief stopped at prerequisites (WASM pkg missing): installing wasm-pack, cargo-audit, building, then gate --brief --log /tmp/wt-ledger/docs/queue/MAIN-MERGE/gate.log; then draft PR into claude/release-v0
2026-12-16 14:06 UTC: origin/main merged --no-ff (clean); worker-start.md's six paths as branch:path, check_links red->green, mutation caught; next: gate --brief, line doc, draft PR
2026-12-16 14:05 UTC: claimed. Next: the brief.

## Result

done. `claude/main-merge` 568440b40 (draft PR 554 into `claude/release-v0`): `origin/main` merged `--no-ff` into the tip `6e07bbd00` with no conflict.
The six paths of `docs/worker-start.md` that live on `claude/work-ledger` or `claude/worker-usage` are written `branch:path`; `check_links.py` reads a backticked span only when it starts with a `REPO_DIRS` prefix, so these are not taken as this tree's.
Option (b) chosen over (a): (a) is one line but would stop checking every path in that file, drop it from the tag check and file it as "a queue's record"; (b) leaves the check's behaviour unchanged.
Measured: `check_links.py` exit 1 with 6 unresolved before, exit 0 after; a wrong path added to `docs/glossary.md` and to `docs/worker-start.md` each caught (mutation), reverted.
Gate `--brief` green up to the decoders' rebuild, which cannot pull `debian:bookworm-slim` from docker.io in this container (named, not worked around); the three absence checks after it pass by hand. Logs: `docs/queue/MAIN-MERGE/gate-full.log`, `absence.log`.
Fixtures and limits: this tree's tracked files; the six files' existence on their branches read once, checked by nothing.
For the owner: PR 509's link check was failing because a page that came in from main mentions files that only exist on the queue's own branches. Those mentions now say which branch each file is on, so the check skips them and still catches any real broken path. MAIN-MERGE-REVIEW reads it and merges it once CI is green.
