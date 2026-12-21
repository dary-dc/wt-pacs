state: started
started: 2026-12-21 20:11 UTC
heartbeat: 2026-12-21 20:19 UTC
by: ctJ2UBsn
outputs: claude/local-link-cost b49e5281b

## Plan

Decided by the brief: theory only, no device run. (1) Read the inputs: AS §3 and §9 (`claude/app-shell-probe-theory`),
`docs/native/design.md` A and B (`claude/migrating-client-design`), the 2026-12-10 LTE rows (`sitting-cellular/b-T-D`,
`e-migration`). (2) For each link x platform, read the path in engine source at Chromium `153.0.8010.0` and WebKit
`WebKit-7625.2.8.18.3` (the tags AS used) and the official pages: buffers, chunk sizes, IPC hops, size limits; quote
verbatim. (3) Count copies and hops, write a formula t = n_copy*B/m + n_chunk*c + hops*h, a band from labelled terms
(memcpy rate and per-call cost as theory), for 262 144 B and 34 MB. (4) Compare with the rows' wire time; the
crossover rate where the link would bind. (5) Complexity and failure modes per link, the refuting checks (W/S/M, i3-i5,
extended with timed ones). Checked by: every term sourced or labelled; the review row recomputes. Output
`docs/native/evidence/local-link-cost.md` on `claude/local-link-cost` from `claude/release-v0`; design.md is not on
that base (it lives on `claude/migrating-client-design`), so its one line is named in the PR, not edited.

## Resume

2026-12-21 20:19 UTC: 21:20 doc and line doc pushed, claude/local-link-cost b49e5281b; next: gate --quick --no-browser, draft PR into claude/release-v0, done
2026-12-21 20:16 UTC: 20:55 sources read (Chromium 153.0.8010.0, WebKit-7625.2.8.18.3, official pages) into /tmp/wt-src; branch claude/local-link-cost from release-v0 aa8e4958e made; next: write docs/native/evidence/local-link-cost.md, push, draft PR into claude/release-v0
2026-12-21 20:11 UTC: claimed. Next: the brief.

## Result
