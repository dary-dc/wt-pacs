state: done
started: 2026-12-31 18:33 UTC
heartbeat: 2026-12-31 18:41 UTC
by: cQyezcmk
outputs: claude/work-ledger docs/queue/LIST-LIMIT-AND-CONTROLLER-REVIEW/ (863a1c5d17), fix rows; no PR

## Plan
Blind review (§Reviews of queue-measure-2026-12-22.md) of LIST-LIMIT-AND-CONTROLLER's page, model and rows, against its brief.
(1) Sources: each quoted RFC/draft line and each quinn-proto 0.11.19 line the page cites read again at that line (app-limited rule, BBR Startup, Cubic's t, pacer).
(2) Formulas of the three regions and the late-ack/two-session/rate-change sections rederived by hand; the derived numbers recomputed (limit.py).
(3) The model: wsim.rs built and rerun (run.sh) against the same quinn-proto; rows compared to the committed *.tsv; a mutation of W shows the claimed effect; claims checked to stay inside its fixtures (§0).
(4) Brief coverage: plan items (1)-(6), one proposal, owner prose; arms not below their best; the fix row's brief sound.
Ends "holds" or fix rows (with -FIX and -FIX-REVIEW appended and needs re-pointed). Findings to docs/queue/LIST-LIMIT-AND-CONTROLLER-REVIEW/findings.md.

## Resume

2026-12-31 18:40 UTC: findings pushed 863a1c5d17 (B1, m1-m5; FIX rows appended); next: coordination line, then done
2026-12-31 18:33 UTC: claimed. Next: the brief.

## Result

Fix rows. Blind review of `docs/queue/LIST-LIMIT-AND-CONTROLLER/` at d3e525f598: `docs/queue/LIST-LIMIT-AND-CONTROLLER-REVIEW/findings.md`.
Holds: every quinn-proto 0.11.19 line the page quotes reads as quoted; in flight = min(C, W − U), the three regions, the queue bound (W − R m) ÷ R, the late-ack, two-session and neighbour ceilings rederived by hand; `limit.py` rerun matches; `wsim.rs` rerun (fresh crate, rustc 1.100.1): `late_acks.tsv`, `two_sessions.tsv` identical, every row of `regions.tsv` and `near_short.tsv` verbatim in the rerun.
B1 (blocker): the page's one "undo", W holding quinn's BBR in Startup, is not what its own model does. A mode trace (`bbr-trace.patch`, `modes.tsv`) shows BBR entering ProbeRtt at its first acknowledgement, reaching full bandwidth there, and sitting in ProbeBw on every link and W the page names; no run is in Startup when W binds or at 10 s. Its window grows in ProbeBw through `max_ack_height` (45 to 71 MB against a gain × BDP of 336 kB at c725 2 MiB, `probebw-target.txt`) over a bandwidth estimate of half the link, with W and without: the mechanism §0 distrusts. The window also shrinks (63.2 to 56.6 MB at 15.5 to 16.5 s). So W is the only working limit on quinn's BBR in the model, but not because W holds it, and BBR-HELD-STARTUP-FIX (Startup only) changes nothing there.
Minors m1–m5: four quinn-proto patches, not two (one changes RTT samples); eight model links, not seven; the pacer's burst capped at 256 packets; the window's growth set by delivery, not W; the model's 1 200-byte MTU unnamed.
Appended: LIST-LIMIT-AND-CONTROLLER-FIX and its review; ORDERED-LIST-ONLY-BUILD re-pointed to the fix's review; a note under BBR-HELD-STARTUP-FIX's brief (that row was running at this review's push).
Fixtures and limits: the page's model only (a pretend link and receiver, the unpatched crate, no phone, no real receiver); no time is a reader's.
For the owner: the page's main reasoning holds: W can only shorten the network queue, and on slow links it still allows seconds. Its alarming finding does not hold. Our default controller is not trapped in start-up by W. Its limit grows because of a separate allowance for bunched acknowledgements, fed by a bandwidth estimate of half the real rate, with or without W. The fix row already running targets the wrong part. Correct the page first, then aim the fix at what the trace shows.
