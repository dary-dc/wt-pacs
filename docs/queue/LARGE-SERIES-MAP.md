state: done
started: 2027-01-02 11:59 UTC
heartbeat: 2027-01-02 12:09 UTC
by: u3piJv58
outputs: claude/work-ledger docs/queue/LARGE-SERIES-MAP/page.md; LARGE-SERIES-VIEW-FIX appended

## Plan

Decided by the brief: reading, specifications and arithmetic only; output `docs/queue/LARGE-SERIES-MAP/page.md` here.
Code read at `claude/release-v0` (`c03da8432a`); `claude/ordered-list-only` read only where it differs (the list, the order of asking).
1. Target shapes: published DBT, ultrasound cine, CT/MR-thin and whole-slide figures, quoted with sources; three or four shapes (frame count x frame bytes).
2. Walk the bytes: ingest, bundle and index, server, messages, transport, page, store, decode, slider and views, telemetry. For each: the
   term that grows, the code line (`path:line` at the commit above), the first size where it breaks or is noticed, labelled theory / derived / measured (cited).
3. Changes in kind, separately.
4. Ten checks in order, each with the run that settles it (for LARGE-SERIES-RUN).
Checked by: every line points to code or a quoted source; every number is labelled; disk-access measurements cited, not redone.
A break that is clear and local gets its fix row and review (queue head); structural ones are lines for LARGE-SERIES-PLAN.

## Resume

2027-01-02 12:08 UTC: 13:00 page.md pushed; next: append LARGE-SERIES-VIEW-FIX and review to the queue file, then done
2027-01-02 12:08 UTC: 13:00 page.md pushed; next: append LARGE-SERIES-VIEW-FIX and review to the queue file, then done
2027-01-02 12:04 UTC: 12:30 ingest/bundle/server mapped (64 MiB frame cap, whole-series RAM ingest, 8 GiB carrier member); cache.js read (file a frame, no eviction, no estimate/persist); waiting on transport, page, sources maps; next: page.md
2027-01-02 12:00 UTC: 12:10 plan pushed; four read-only subagents mapping ingest/server, transport/messages, page/store/decode, and sources; next: page.md at docs/queue/LARGE-SERIES-MAP/page.md
2027-01-02 11:59 UTC: claimed. Next: the brief.

## Result

Done. `docs/queue/LARGE-SERIES-MAP/page.md` on the ledger: reading, specifications and arithmetic at `claude/release-v0` `c03da8432a` (the list at `claude/ordered-list-only` `eb9e5198e4`); one function timed, no build.
Target (sources quoted): no DBT series reaches 1 GB coded (a view ~0.14 GB at 4:1; a study 0.25–1 GB); several GB are thin CT (2,500–10,000 × 1024²), fMRI (64,000 × 128²) and whole-slide (1–3 GB a slide). Four shapes: T, F, D, L.
Breaks (code): a frame over 64 MiB coded is refused at write (`frame-envelope/src/lib.rs:8`); a decoded frame over 256 MiB gets a window of 0 and nothing is shown (`controller.js:81`); the site ingest holds every codestream (`from-parser/src/main.rs:163`); the carrier refuses 10 GB (`carrier/sender/src/package.rs:15`).
Measured (Node, 4-core container, a function only): `wantOrder` with a direction is O(n²): 173 ms at 50k frames, 4.2 s at 200k a call, against 49 ms with no direction.
Theory: OPFS, a file a frame, no eviction, no persist() or quota read: Firefox's 10 GiB and embedded WebKit's ~15 % cannot hold one series; metadata sent and copied whole; L frames restart on a drop and may pass the 10 s decode deadline on a slow phone; the ordered list's 64 KiB cap binds near an 8k-frame window (shape F).
Changes in kind: no fill covers the series, so what is asked first decides; a store that cannot hold one series; the frame as the unit that fails; per-step bookkeeping as the clock at 10^5 frames.
Ten checks, each with its run, for LARGE-SERIES-RUN (page §4). The server's disk path at several GB is cited from disk-access.md §11, not redone.
Actions: LARGE-SERIES-VIEW-FIX and its review appended (the order linear; a window of at least one frame). Structural lines (the frame cap, streaming ingest, the carrier, the store's eviction and quota, metadata, the pool by bytes, the decode deadline) go to LARGE-SERIES-PLAN.
Fixtures and limits: none run; the 3:1 lossless ratio for CT and MR is an assumption; no phone, no viewer run. No line doc: the row has no output branch.
For the owner: two small breaks are queued today; the rest are for the plan; the server's disk is not the problem.
