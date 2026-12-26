state: done
started: 2026-12-26 02:41 UTC
heartbeat: 2026-12-26 02:49 UTC
by: NRz4Y7i3
outputs: claude/controllers-by-spec, ac59e1f0f, PR 941

## Resume

2026-12-26 02:44 UTC: ac59e1f0f on claude/controllers-by-spec: option (a), B1 m1 m2 done, numbers unchanged; next: line doc date, merge check onto claude/release-v0 (check_links, budget, line doc size), result
2026-12-26 02:41 UTC: claimed. Next: the brief.

## Result

Done: `claude/controllers-by-spec` ac59e1f0f, PR 941 (draft, into `claude/release-v0`), not merged. The brief's option (a): BBRv3's loss share needs no size, only a direction.
B1: the "at most 5–6 % at 1 %, an upper bound" is gone from all five places and the script's column. In its place: what 1 % random loss costs v3's rate beyond the loss is not derived. Theory puts it between nothing and 40 % or more. The reason is quoted verbatim from draft-07: the cut's bound outlives its probe. REFILL resets only the short-term model, the bound regrows by `1 << bw_probe_up_rounds` a round in UP (§5.3.3.9), the UP after a cut is precautionary (§5.3.3.6), and the floor is `TargetInflight() * BBR.Beta`, CRUISE at 0.6 BDP or lower (theory). Dated correction, as disk-access.md §2.
m2: the page says its simulation takes §5.5.10.2's prose (REFILL packets tested). The pseudocode tests each lost packet, armed as UP starts. Theory says the two count nearly the same packets.
m1: an assert pins `inflight_too_high`'s first window, and all three of the review's surviving mutants now fail. The docstring is narrowed ("a mutation moving a printed value fails one, the seed's aside"). Four equivalent mutants still survive.
Numbers recomputed from the script, unchanged: probes cut 33–41 % at 1 %, 22–28 % in one round, 3–8 % at 0.5 %.
Checked on the tree merged onto `claude/release-v0` (no conflict): check_links has 3 unresolved, all outside this PR; the comment budget is ok; transport.md is 12 273 B ≤ 12 288.
The local gate stopped at its prerequisites: the WASM client is not built in this container. CI runs on the PR.
Fixtures: the page's three links (cellular p50 and p10, Wi-Fi p50), iid loss, 4 000 seeded trials. Nothing timed.
For the owner: at one packet in a hundred lost by chance, BBRv3 lowers the most it keeps in flight on about one probe in three. That ceiling climbs back slowly and is tested again as it climbs. So the speed it gives up is somewhere between almost nothing and 40 %, and the rules alone don't say where. Only a model of its probing or a measurement narrows it. BBRv1 ignores those losses, so it keeps more speed there. At one loss in a thousand or fewer, neither gives up anything.
