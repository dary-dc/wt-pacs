state: started
started: 2027-01-02 11:59 UTC
heartbeat: 2027-01-02 12:08 UTC
by: u3piJv58
outputs: (none yet)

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
