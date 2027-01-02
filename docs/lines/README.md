# Lines of work

A **line** is one direction of work on wt-pacs, each with one file here. A line file holds the work only — the goal
in one line, what is in flight, PRs, owed runs, what waits for the owner, pointers — and no design or results, which live in their subject's
home (`CLAUDE.md` §Docs); it is updated in place, and git keeps its history.

**A session working on a line reads its file first and updates it before it ends**: state now, open, any new
decision, and the date at the top. Something learned for another line goes into that line's file.

A file here is at most **12 288 bytes**: `scripts/gate.sh` fails past it and names the file and its size. Finished
entries leave the file, and git keeps them (N4 of the worker-usage design, on `claude/worker-usage`).

| line | goal | file | last verified |
| --- | --- | --- | --- |
| release | merges, review order, branch and PR hygiene across the lines, toward the release into `main` (named `coordination` until 2026-11-24) | [`release.md`](release.md) | 2026-11-11; Open 8 2026-11-16 |
| codecs and lab | HTJ2K and AV1, server, transport and disk, measured to `CLAUDE.md` §Measurement; and §Optimal quality, the product's approach ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product), folded in 2026-11-24 | [`codecs.md`](codecs.md) | 2026-11-20 (state and PRs); findings as of their dates; §Optimal quality 2026-11-14 |
| client | the browser client: its downloader, decode, cache, paint, telemetry; and §Devices, runs on real phones and machines, one press and no hands after, the device kit kept and maintained, folded in 2026-11-24 | [`client.md`](client.md) | 2026-11-23; §Devices 2026-11-15 |
| transport | V0's wire: a faster fill and a lower latency on a phone's lossy wireless link; T1–T11 open, each with what decides it | [`transport.md`](transport.md) | 2026-12-06 |
| PACS receive and metadata | receive what the PCS sends, build and update each study's store, serve by UID | [`metadata.md`](metadata.md) | 2026-10-29; branches 2026-11-20 |
| 2D viewer | a 2D DICOM viewer product on the client, breast reading first (paused) | [`viewer.md`](viewer.md) | 2026-11-12; branches 2026-11-20 |
| native | a native client on raw QUIC, without the browser's limits (paused) | [`native.md`](native.md) | 2026-11-15 |
| app | the reader's viewer in a phone app, going on across a network change, Android and Apple ([`../app/README.md`](../app/README.md)) | [`app.md`](app.md) | 2026-12-23 |
| large series | series of several GB coded: the map, synthetic fixtures, the whole product run on them, a plan | [`large-series.md`](large-series.md) | 2027-01-02 |

Two files here are not lines, and came with the merges of 2026-11-15: [`plan.md`](plan.md), the plan of 2026-11-10
for the 11-13 build and the way into `main` (its unification part is now `claude/work-ledger:docs/queue-merge-2026-11-15.md`),
and [`proposals.md`](proposals.md), the demo path's proposals with their red team and second round, shortened 2026-12-16
to where each went (its full text: `git show 71550b59b:docs/lines/proposals.md`).

"Last verified" is the newest date the line's state was checked; "branches" means only the branch and PR state was
read again on that date, not the line's findings.

What the product is and the direction every line shares: [`../../README.md`](../../README.md) §Purpose.
