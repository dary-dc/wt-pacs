state: done
started: 2026-12-09 11:29 UTC
heartbeat: 2026-12-09 11:30 UTC
by: 4HpBwRfm
outputs: findings in this file; nothing pushed to `claude/client-doc-pointers` (no blocker); reviewed at c912e4277 (839e94504 the pointers, c912e4277 the line doc)

## Resume

Done. No blocker: `claude/client-doc-pointers` is ready for API-V0-GATHER-EARLY / API-V0-GATHER.

## Result

**Verdict: no blocker, one minor, one nit.** Blind read of `git diff 5ae01d87e 839e94504` (9 files, 21 lines, each a comment: 0 added
lines outside `//`, `/**`, ` *`), every new pointer opened at 839e94504 and its section read against the line that cites it:

| pointer (count) | section found | says what the line relies on |
| --- | --- | --- |
| `frame-store-owner.md` §3, *Built* (11) | `## 3` line 10, the `**Built**` paragraph line 38 | yes: one view worker holding controller, store, paint (controller.js, store.js, view.js, view-worker.js); the page holds no frame, links downloader and view worker by one port (downloader.js, consumer.js); the consumer acks in the view worker (consumer.js); the want replaces the last, "what is owed stays owed" (consumer.js, downloader.js, check.mjs) |
| `frame-store-owner.md` §3, *Proposed: the page dials* (3) and §3 (1, `dialled`) | the `**Proposed (2026-10-30): the page dials**` paragraph, line 205 | yes: `pageDials` and `dialled` (consumer.js), `viewWorkerFirst` (view.js), `glAfterDial` (view-worker.js), `shortRuns` (downloader.js 462) |
| `view-worker-start.md` §The view worker's start, timed (3) | line 10 | yes: the stamps' table, epoch ms per thread, carried by the first frame / the ledger |
| `frame-clock-in-a-worker.md` §A frame clock in the view worker, its (a), (d) (2) | line 10; (a) the table row line 34, (d) line 46 | yes |
| `ask-order-during-fill.md` §Experiment 2, *Run* (1) | line 11; *Run* line 214, *Before round 0* line 219-225 | yes: "dropped but stays wanted (`downloader.js` `arrived` ...)" |
| `ask-order-during-fill.md` §Experiment 2 (1, `waitAhead`) | line 11, *The setting* line 29-31 | yes: "only the run's next frame is waited for" |

Checks re-run here on c912e4277: `git grep frame-path.md -- client` empty; `scripts/comment_budget.sh` ok; `scripts/check_links.py` 0
unresolved (408 files). The gate not re-run (comments only; the author's `--quick` log is `docs/queue/CLIENT-DOC-POINTERS/gate-839e94504.txt`).

* **m1 (the status file, not the code):** CLIENT-DOC-POINTERS says the original §3 "has no *Experiment 2* heading". It had one:
  `git show e5b20cba:docs/adr/frame-path.md` line 285, `#### Experiment 2`, inside `## 3` (lines 65 to 632). So the old
  pointer `§3, *Experiment 2*` was right, and the new one (`ask-order-during-fill.md` §Experiment 2, the map's own row) is right
  for that reason, not by inference. Nothing to change in code.
* **n1:** `docs/lines/client.md`'s new line names the row (CLIENT-DOC-POINTERS); `CLAUDE.md` §Docs keeps row names out of `docs/`,
  but `docs/lines/` is the work ledger by practice and the same line already names CLIENT-DOCS-TRUE-FIX. Left as is.

Fixtures and limits: a reading of text at one commit; nothing run in a browser, nothing timed (no code moved).

**For the owner, in plain words:** the 21 code comments that used to send a reader to the old, split design note now name the file and
section that hold the reasoning; I opened each one and the section says what the comment relies on. The only slip is in the worker's
own note (it thought one old section heading never existed; it did), which changes nothing in the code. Nothing asks a decision of you.
