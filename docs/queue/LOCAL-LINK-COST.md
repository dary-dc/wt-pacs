state: done
started: 2026-12-21 20:11 UTC
heartbeat: 2026-12-21 20:21 UTC
by: ctJ2UBsn
outputs: claude/local-link-cost b49e5281b, PR 593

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

Done 2026-12-21: `docs/native/evidence/local-link-cost.md` (+ `local_link_cost.py`, `docs/lines/native.md`) on `claude/local-link-cost` b49e5281b, draft PR 593 into `claude/release-v0`; not merged.
Theory only, read at Chromium 153.0.8010.0 and WebKit-7625.2.8.18.3 plus official pages (L1-L9, verbatim). Network measured: 2026-12-10 LTE rows, exact fills 32.5-39.4 Mbit/s, window 6.99-8.34 s.
Bands (CPU terms unsourced): a 262 144 B frame costs 0.1-15 ms on the phone vs 53-65 ms on the wire; 34 MB 6-724 ms vs 6.9-8.4 s. No link binds below ~1.1 Gbit/s except iOS's message channel (no binary, base64) at ~380 Mbit/s.
Derived from source: Android's scheme holds a frame's tail until 64 KiB more or end of response (needs one response a frame); iOS's WKURLSchemeTask didReceive waits on the app's main run loop; Android's WebSocket reads 1000 B at reading pace; WebKit lifts NSURLSessionWebSocketTask's message cap.
Verdict (theory): loopback WebSocket first on both (client unchanged), the scheme second, the message channel last on iOS. Refuting checks: W1t, W1r, S1t, S1f, M1t, i3t, i5t (§5).
Limits: one S23 on LTE, one evening; unsourced copy/IPC/hop bands; WebKit's SharedBuffer IPC encoding and Blink's fetch-body chunking not read.
Gate: --quick --no-browser stops at prerequisites here (WASM client not built); no CI workflow ran on the branch. design.md (on claude/migrating-client-design) not edited: its Open 4 line is in the PR body.
Owner, in plain words: none of the three doors between the app's network part and the page slows the viewer on the measured mobile network; they differ in behaviour (port vs main thread vs base64), so the local socket is recommended, the app's own address next. No decision asked.
