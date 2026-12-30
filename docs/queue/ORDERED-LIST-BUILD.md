state: done
started: 2026-12-30 19:27 UTC
heartbeat: 2026-12-30 20:36 UTC
by: ewLQUUwy
outputs: claude/ordered-list 092d4aa5bd, PR 1101 (draft into claude/release-v0), not merged

## Plan

Decided by the brief: LIST-DESIGN/page.md draft 3 as written; branch `claude/ordered-list` from `claude/release-v0`; two switches, both off by default, off = today's bytes on the wire.
1. Read release-v0's transport (server.rs, link.rs, pipeline.rs) and list-under-cubic's diff; take only the `want` message, the switch and the unsent-bytes count (quinn-proto patch).
2. Simplest server loop of §4: newest list, one written bit a frame, `again` clears bits; write the first clear frame whole while unsent < L. No bands, no delivery timer, no cwnd wait.
3. Shallow buffer switch: the same unsent < L gate on today's asks path.
4. Lab levers: bound = four frames written and not acknowledged; the acknowledged way of §4 beside `again`.
5. Tests: §9 model test (random gestures, pretend link with clock, four promises asserted after each write), each promise's mutant, the build's three faults put back one at a time; switches off = today's messages unchanged.
6. WebSocket: the list if simple there, else today's requests, said so. WIRE.md and glossary.md.
Checked by: cargo test, scripts/gate.sh --brief, mutants run by hand and listed. Unclear spec: stop, note the proposed line here, take the simplest reading.

## Where the spec was unclear (simplest reading taken; proposed lines for LIST-DESIGN/page.md)

1. §9 "the build's faults" are not named. Read as three, from §7 and §4: (F1) a band for each newer list, so a later frame passes an earlier one; (F2) the bound read against the congestion window, so the QUIC send buffer stays deep; (F3) a frame forgotten while still unacknowledged, so it is written twice. Proposed: "§9: the faults are F1–F3 of §7."
2. §3 does not say how a page learns that a server reads `want`. Taken: a server always reads it, and the page's `?list=1` is the switch, so there is no server word. A `?list=1` page against an older server ends its session at the unknown message. Proposed for §3: "The page sends the list only under its own switch; every server from the build reads it."
3. §1 "the window, D": the glossary already uses D for a series' bit depth and for a preset's decoded frames. Taken: the glossary's existing **memory window**, and no new D. Proposed: "the window (the memory window), W frames".
4. A list naming a frame past the series, or longer than the series, is not covered. Taken: the whole list is refused with one `frame_error`.

## Resume

2026-12-30 20:16 UTC: 2026-12-30 23:40 UTC: CI red at the link check (WIRE.md's spec path), fixed at 092d4aa5bd; waiting on CI, then ledger.py done.
2026-12-30 20:06 UTC: 2026-12-30 23:15 UTC: CI on PR 1101 red at the settings guard (three flags unowned); fixed at 40943a04bd (owned by ORDERED-LIST-TRIAL). Waiting on CI for 40943a04bd, then ledger.py done.
2026-12-30 19:55 UTC: 2026-12-30 22:35 UTC: draft PR 1101 open (claude/ordered-list 074ce65c07); gate stops at the WASM prerequisite (no wasm-pack), its steps by hand pass (docs/queue/ORDERED-LIST-BUILD/manual-gate.log). Next: read CI on PR 1101, then ledger.py done.
2026-12-30 19:44 UTC: 2026-12-30 21:45 UTC: docs pushed (claude/ordered-list 8b067fd41f). Running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/ORDERED-LIST-BUILD/gate.log. Next: draft PR into claude/release-v0, result.
2026-12-30 19:42 UTC: 2026-12-30 21:20 UTC: page built and pushed (claude/ordered-list 00b8c6208c): ?list=1 sends want with again; page test + 5 mutants caught; server model + QUIC tests + 11 mutants caught. Next: docs/WIRE.md §The list, glossary, server/README flags, line doc, gate, draft PR.
2026-12-30 19:37 UTC: 2026-12-30 20:50 UTC: model test pushed (claude/ordered-list 72d4f1a143), 8 mutants all caught (list in the result). Next: planner unit tests, a QUIC test of want+again, switches-off test; then the page; then WIRE.md, glossary, line doc, gate, draft PR.
2026-12-30 19:34 UTC: 2026-12-30 20:25 UTC: server built on claude/ordered-list a6df6e8ae5 (want message, planner list + written bits, --shallow-send-buffer, lab --four-unacknowledged/--forget-acknowledged, unsent-bytes patches); 214 server tests pass. Next: planner unit tests, then §9's model test in server.rs tests, then the page (client/transport/downloader.js from list-under-cubic's sendWant), WIRE.md, glossary.
2026-12-30 19:28 UTC: 2026-12-30 19:45 UTC: plan pushed (c9021a2827); reading release-v0's transport and list-under-cubic's diff; branch claude/ordered-list local, nothing pushed. Next: the server loop of §4.
2026-12-30 19:27 UTC: claimed. Next: the brief.

## Result

Built, 12-30: LIST-DESIGN draft 3 on `claude/ordered-list` 092d4aa5bd, draft PR 1101 into `claude/release-v0`, not merged. Two switches, both off by default (off is today's wire): the page's `?list=1` (whole want as one `want`, `again` once) and the server's `--shallow-send-buffer` (L = 64 KiB of unsent stream bytes, asks too). Lab only: `--four-unacknowledged`, `--forget-acknowledged`. *Wider*/*whole series* keep today's asks; the WebSocket takes `want`, no shallow buffer there.
Lines (git diff from release-v0): product code +286 −14, tests +420 −3, docs +45 −10, patches/build/scripts +77 −6.
Tests: §9's model (`server/src/transport/list_model.rs`, random gestures vs the server's own `drive` loop, a pretend link that sends by rank, 12 seeds × again/acknowledged), all four promises + first written, first sent checked at every write. Each promise's mutant and the build's three faults (F1 bands, F2 deep buffer, F3 forgetting) put back one at a time: all caught (`docs/queue/ORDERED-LIST-BUILD/mutants.txt`). Also planner, WebTransport, raw-QUIC room and page tests, each mutated.
Fixtures: the model's 60 frames of 20–200 kB, 8–100 Mbit/s, 10–310 ms RTT, no loss; loopback for the QUIC tests. Nothing timed; no claim on speed.
Gate: `scripts/gate.sh` stops at its prerequisite here (no wasm-pack; not installed by rule); its server, client, budget, patch and type steps by hand pass (`manual-gate.log`). CI on 092d4aa5bd: lab, native, deploy, parts green; product red on two server tests outside the list (a port already in use; `raw_quic_sessions_count_as_established`), which pass 4 of 4 full local runs and 20 of 20 alone: a re-run is owed.
Spec readings taken (4, with proposed lines) are in the status file: the faults' names, no server word (a `?list=1` page against an older server ends its session), D already named, a list past the series refused whole.
Built to draft 3 as briefed; draft 4 (no `again`, a lost frame asked by `request_frame`), pushed during the row, is ORDERED-LIST-LEANER's, on this branch.
Not tested: `--four-unacknowledged`.
For the owner: the list and the shallow buffer now exist as two separate switches you can turn on for a visit or a server, so the trial can compare today, today with a shallow buffer, the list bounded at four frames, and the list with a shallow buffer. Nothing changes for anyone until a switch is turned on. The code holds the spec's promises in a simulated link, not yet on a real one; that is the trial's job.
