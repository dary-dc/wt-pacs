state: done
started: 2026-12-22 22:13 UTC
heartbeat: 2026-12-22 23:20 UTC
by: qVNMZA5R
outputs: claude/fast-link-run, 5ea67b6e7, draft PR 683

## Resume

2026-12-22 23:03 UTC: counted run 51191549660 still running (four cells); waiting with a background poll. Next: rows, summary, results.
2026-12-22 22:57 UTC: b61580703 (plan off): counted run 51191549660 at 169db3816 running, four cells. The gate cannot run whole here (client/transport/wasm/pkg missing; wasm-pack not installed): its fast-link, ceiling, floors and htj2k checks run and pass. Next: rows into lab/fast-link/rows/, summary, results.
2026-12-22 22:55 UTC: 169db3816: counted run (run 51191549660) of four cells, ten rounds, page 5d04828ef. Next: when done, download artifacts into lab/fast-link/rows/, summary.py, results section in fast-link.md, design.md line, line doc, PR.
2026-12-22 22:45 UTC: 5d04828ef: the page's §4 as built (seed fast-link-2026-12-22) pushed before any counted row; smoke at 1000-150 again. Next: plan.json counted (seed, page 5d04828ef), push, wait for the four cells, summary.py, results into fast-link.md.
2026-12-22 22:39 UTC: 67db70303: smoke 2 passed check 1 at 300-40, 1000-5, 1000-40 and ran every arm; 1000-150's TCP blasts short of 0.95 in 10 s (UDP 1000), smoke at 25 s running. Next: the seed and the build's readings into fast-link.md §4, push, counted run of the four cells.
2026-12-22 22:30 UTC: 27dba9f24: smoke 2 on the runners (check 1's UDP blast now GSO, 10 s). 300-40 smoke 1 ran every arm clean. Next: read smoke 2's check 1 at 1 Gbit/s; then fix the seed in fast-link.md §4 and run counted.
2026-12-22 22:19 UTC: 5ba8cb619: lab/fast-link/run.mjs (veth+netem/tbf shaper, check 1 blasts, seeded order), workflow fast-link.yml (push accepted); smoke run 51184786982 in progress. Next: read smoke, fix, fix seed in fast-link.md §4, counted run.
2026-12-22 22:14 UTC: claude/fast-link-run at e90e194c2: fast-link-design with htj2k-transports merged (its harness). Next: adapt the harness to a veth+tc shaper (lab/fast-link/), a workflow on this branch, fix the seed in fast-link.md §4, push, then run.
2026-12-22 22:13 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `claude/fast-link-run` 5ea67b6e7, draft PR 683 into `claude/fast-link-design` (carries `claude/htj2k-transports` 3f1c108eb, reviewed, merged --no-ff for its harness).
Page `docs/transport/evidence/fast-link.md`: §4 as built (seed, shaper, checks' readings) fixed at 5d04828ef before any counted row; counted run 51191549660 at 169db3816 cites it; §7 the results; rows `lab/fast-link/rows/` with summary.md.
Measured (GitHub ubuntu-24.04 runners, 4 cores, Chrome 158 headless, netem+tbf on a veth pair, clean, dbts_b1 frames 0-15 and 40; 400 visits, none VOID or TIMEOUT, every frame exact; check 1 UDP 1 000 each way, check 2 no other thread above 0.58 of a core).
Chrome's QUIC receive path cost 3.4-5.2 ms/MB on the IO thread (1.5-2.4 Gbit/s), so at 1 Gbit/s the link bound every arm, not the browser.
F vs WT: 1000·5 all tie (0.94-1.01); 1000·40 WS x1.27, H2 x1.29, H3 x1.13; 1000·150 WS x1.00, H3 x1.30, H2 x1.39; 300·40 H2 and WS x0.88 (only the QUIC arms dropped packets at the 100 ms queue: WT 364 a fill, H3 69, TCP 0).
P1 refuted (300·40), and §4's own rule then says nothing else counts: every verdict is provisional, for the review to rule on. P2 holds at 1000·5, refuted at 1000·40 (H2 x1.21 of its floor); P3 refuted (fetch arms x1.22-1.24 of the 6 MiB floor); P5 holds at 1 Gbit/s 5 and 40 ms only; P4 not built (owed: to be restated against the viewer's memory-window fill first).
Answer, provisional: no rate found above which a WebSocket fills faster than WebTransport on a clean short link; the reversal theory rested on a 478 Mbit/s QUIC receive path this runner does not have.
The QUIC overflow at 300·40 on a kernel shaper is the sender's (quinn's bbr): its action is SENT-BYTES-FIX, already queued; design.md's item updated with this evidence.
Gate: the whole gate cannot run here (client/transport/wasm/pkg missing; log in docs/queue/FAST-LINK-RUN/gate.log); its fast-link, ceiling, floors and htj2k steps pass; new tests mutated (10 mutants killed).
Owner: whether a P1 refuted by the QUIC arms' own losses (TCP arms at their floors, the shaper carrying the rate) voids the run as §4's rule says, or the rule is read as about the rig only; the review rules first.
