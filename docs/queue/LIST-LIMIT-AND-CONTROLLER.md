state: done
started: 2026-12-31 18:10 UTC
heartbeat: 2026-12-31 18:29 UTC
by: GzrAP3ba
outputs: claude/work-ledger docs/queue/LIST-LIMIT-AND-CONTROLLER/ (d3e525f598), fix row 155ae42a15; no PR

## Resume

2026-12-31 18:27 UTC: page.md pushed; next: append BBR-HELD-STARTUP-FIX and its review to docs/queue-list-2026-12-30.md, line doc, then done
2026-12-31 18:24 UTC: Model pushed (bfa389d0f: wsim.rs, run.sh, *.tsv). Next: page.md (reading, regions, late acks, falls, two sessions, without W, W 2/4/10, proposal, owner prose), then a fix row for quinn BBR's held Startup in the queue file
2026-12-31 18:15 UTC: Read RFC 9002 §7.8, RFC 9438 §4.2/§5.8, draft-ietf-ccwg-bbr-07, quinn-proto 0.11.19 congestion/ and connection/mod.rs app_limited; next: page.md §1 (reading), §2 regions (controller.py), then a sim of quinn's own Bbr/Cubic under W (scratch test in the crate) to check the Startup trap read in bbr/mod.rs
2026-12-31 18:10 UTC: claimed. Next: the brief.

## Result

Page `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` (sources RFC 9002, RFC 9438, draft-ietf-ccwg-bbr-07, quinn-proto 0.11.19 read; model `wsim.rs` runs quinn's own Cubic, BBR, pacer and app-limited rule beside a pretend link and receiver; rows `*.tsv`; no time is a reader's; quinn's BBR without W distrusted in the model, §0).
Who decides: the smaller of W and the controller; in flight is min(C, W − U), so W never lengthens a queue the controller keeps short (theory, read). L never makes the sender app-limited; W does (quinn `connection/mod.rs:947`).
Regions: W < R(m+a)+128 KiB idles the link; above it and under the controller's window, W sets the queue at up to (W − R m) ÷ R; above the window, the controller does. Under Cubic on a deep queue, and under quinn's BBR, W decides (model c725: 131/284 ms at 2/4 MiB, 551 ms with none; derived 137/300).
W keeps the queue short only on fast links: at 4 MiB, 0.3 s at 103 Mbit/s, 1.6 s at 20, 6.7 s at 5 (derived). Late acks only raise what the link needs (a 0–25 ms; radio batching up to 20 ms more). Two sessions add: the bound is per session.
Undo: W holds quinn's BBR (the default, bbr-bound's inner) in Startup: app-limited rounds never let it leave, its window grows without end, losses do not shrink it (read; model: held at 10 s on four links, 11–21 % loss at near-short 2 MiB). Fix row BBR-HELD-STARTUP-FIX and its review appended (a quinn-proto patch, Startup grows only on acknowledgements not app-limited).
Not fixed, why: quinn's Cubic counts held time in t and regrows at up to slow start's pace (against RFC 9438 §4.2); W bounds that regrowth, and Cubic is not the default.
Proposal: W stays, fixed, 4 MiB; the spec promises "the network queue this session adds is at most (W − R m) ÷ R, never more than the controller alone would add", not a short queue; two proposed lines for LIST-DESIGN §2.5 and §4 on the page.
Owner: accept the reworded promise and 4 MiB; and whether ORDERED-LIST-TRIAL (W 2 MiB under bbr) should wait for BBR-HELD-STARTUP-FIX-REVIEW, since held Startup changes what the trial measures.
