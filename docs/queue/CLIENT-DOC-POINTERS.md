state: done
started: 2026-12-09 10:46 UTC
heartbeat: 2026-12-09 11:09 UTC
by: s4eoKvCA
outputs: claude/client-doc-pointers at c912e4277 from claude/release-v0 5ae01d87e: 839e94504 (the 21 pointers, comments only), c912e4277 (docs/lines/client.md); gate log docs/queue/CLIENT-DOC-POINTERS/gate-839e94504.txt; no PR (the brief names none), not merged

## Resume

Done. Nothing left; the review (CLIENT-DOC-POINTERS-REVIEW) is next.

## Result

`grep -rn frame-path.md client` at `5ae01d87e` found 21 pointers in 9 files (the brief's "eight files" was nine: `check.mjs`,
`viewer.js`, `consumer.js`, `downloader.js`, `store.js`, `clock.js`, `controller.js`, `view-worker.js`, `view.js`). Each repointed
by the map in `docs/adr/frame-path.md`, the section's words kept, one line each; none left (`grep` empty after):

| old pointer | new home (all under `docs/client/evidence/`) | lines |
| --- | --- | --- |
| §3, *Built* (and §3 alone) | `frame-store-owner.md` §3, *Built* (its `**Built**` paragraph) | 11 |
| §3, *Proposed: the page dials* | `frame-store-owner.md` §3, *Proposed: the page dials* | 3 |
| §7, *The view worker's start, timed* | `view-worker-start.md` §The view worker's start, timed (the map's own row for that section) | 3 |
| §A frame clock in the view worker (and its (a), (d)) | `frame-clock-in-a-worker.md`, same section; (a) its table row, (d) its paragraph | 2 |
| §Experiment 2, *Run* | `ask-order-during-fill.md` §Experiment 2, *Run* (*Before round 0*: the late frame kept wanted) | 1 |
| §3, *Experiment 2* | `ask-order-during-fill.md` §Experiment 2 | 1 |

**One judgement, for the review:** `downloader.js`'s "§3, *Experiment 2*" names no subsection of §3: the original §3 has no *Experiment 2*
heading and `frame-store-owner.md` never says "Experiment 2". The line is the wait for the run's next frame (`waitAhead`), which is
Experiment 2's subject, so it now points at `ask-order-during-fill.md` §Experiment 2. No pointer's section was missing.

Checks: `scripts/comment_budget.sh` ok; `scripts/check_links.py` 0 unresolved (with the line doc); `scripts/gate.sh --quick` **GATE OK
in 721 s** on `839e94504`, 28 steps skipped by this container (no ingest build, pydicom, nginx, lavapipe, Firefox, cargo-audit; the
log lists each). Prerequisites fetched here: wasm-pack 0.15.1 (the WASM client rebuilt by its script), the decoder vendor, hash-wasm, Python xxhash.
Nothing timed: comments only, no code moved.

**For the owner, in plain words:** the long design note on where a decoded frame goes was split last month into one file per question,
and the old file became a map. The client's code still sent readers to the old file's section numbers, so a reader had to go through the
map. Every one of those 21 code comments now names the file and section that actually holds the reasoning. No behaviour changed; nothing
asks a decision of you.
