state: done
started: 2026-12-08 20:26 UTC
heartbeat: 2026-12-08 21:26 UTC
by: VvTMwLrP
outputs: claude/work-ledger: docs/design/view-decision-2026-12.md (final at sitting 2's end, 21:27 UTC); docs/lines/codecs.md §Pointers. Nothing built, no PR.
## Resume

Done. Nothing to resume. Next: VIEW-DECISION-PAGE-REVIEW (another session; blind, every number re-read from the rows).

## Result

1. One page, `docs/design/view-decision-2026-12.md`: the ultrasound view (incumbent, W, A; C discarded 12-07; D) and the DBT view (hardware against software, G 1 and G 8), each with its pre-registered rule quoted, the prior evidence cited, and every cell of sittings 1 and 2 read from its rows.
2. Ultrasound (measured, one S23, `uscine_crc1` for cost, three clips for exactness): W exact and on time (cell 4: 1 184 of 1 184 exact, 1 of 3 504 late). But W is the costliest: cell M, paired, E - W -5.56 ms a frame total (A/A 0.82), S - W -4.14 (0.21); PSS peak E 34.2, S 83.7, W 101.9 MiB; cell 5, software 5.0 against W 12.2-18.1 ms a frame. The cost clause of us-element-exact.md §5.5 names A over W, its condition (Amendment 13 only while paused) already accepted by the owner on 12-07. The player is not "without dropped frames" (P: 0 dropped in 1 of 10 opens, E420). A against our path: protocol C, no rule ran yet. D: seek p90 2.5-4 periods (cell 6).
3. DBT (measured, `dbts_b1`, on battery): G 1 latency 17.5 against 111.4 ms, depth 698 against 180 levels, every prediction held but the rate (x1.59-2.09 against x2: undecided). G 8: a jump 87.5 against 508.7 ms, 5.0 x its G 1 (inside 3-6 x, derived from medians), fill3 0.91 of G 1, about 2.5 x software (derived). Building it is the owner's (Amendment 23).
4. GPU: WebGPU keeps 256 of 1 024 levels of a 10-bit hardware frame and tints it; WebGL2 RGBA16F stays the depth path.
5. Reader gaps for the review and the next round: the codec service's CPU reads 0 on every arm; E400 labelled hardware while its threads show dav1d; C3 not run (Chrome's command-line flag, the owner's word).
Fixtures and limits: one S23 (Android 16, Chrome 158.0.8127.107), brightness 1, on charger for the ultrasound cells and on battery for DBT, 30.8-38.6 C; one DBT volume; three ultrasound clips, cost on one; no breast cine, no second phone, no energy reading, no network timed.
For the owner: on this phone, using the video chip through our own code gives exact frames on time but costs the phone the most processor and memory of the three ways to show an ultrasound clip; the browser's player is cheapest and today's software decode is close to it. The rule written before the test therefore points to the player over the chip-through-our-code, under the condition you accepted on 12-07; the player against today's path is measured by a protocol already written. For DBT, the chip is several times faster at one slice and at groups of 8 and keeps more grey levels; every test passed except the one-slice fill rate, which sat on its bar. Owner decision: whether to build the hardware DBT view (software kept as every phone's fallback); and whether to turn on Chrome's command-line flag on the phone so the colour cells can run.
