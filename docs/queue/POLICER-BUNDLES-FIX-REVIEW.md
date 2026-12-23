state: done
started: 2026-12-23 07:27 UTC
heartbeat: 2026-12-23 07:30 UTC
by: d7hA85C3
outputs: docs/queue/POLICER-BUNDLES-FIX-REVIEW/findings.md b40cc8d60; ready to merge claude/policer-bundles 8c9d4c16a (PR 718), claude/policer-bundles-doc f4bdfa07b (PR 719)

## Resume

2026-12-23 07:29 UTC: checked: rule e7660f9b1 pushed with cell 16324da74 before run 51273073724; numbers of both runs recomputed exactly; police hits = pkts and = server datagrams +1..10 per W visit; 6 mutants killed. Next: h3-fetch.md diff 627471efd..f4bdfa07b, line doc size, findings
2026-12-23 07:27 UTC: claimed; reading claude/policer-bundles dbc9e6b8f..8c9d4c16a and claude/policer-bundles-doc 627471efd..f4bdfa07b: protocol before rows, police hits vs datagrams, numbers recomputed, m1 mutant
2026-12-23 07:27 UTC: claimed. Next: the brief.

## Result

Done. No blocker; B1, m1, m2 closed, nothing outside the brief changed: `docs/queue/POLICER-BUNDLES-FIX-REVIEW/findings.md` (`b40cc8d60`).
Protocol before rows: `rule.md` §2026-12-23 `e7660f9b1` pushed with the cell `16324da74`, 5 s before run 51273073724; unchanged to the tip.
Police against datagrams, **measured** from the rows: probe `rule hit 1841` = 1 841 pkt for 1 840 sent; G32 520 of 640 (26 a trial); every WIRE visit's hits = police packets, and on each W visit = the server's `datagrams_tx` + 1..10. One decision per datagram.
Every median, ratio, lost share and datagrams-a-sendmsg of `read.txt` and the section recomputed exactly; two later runs on the branch (51275075681, 51275275374, not committed) give the same verdicts. m1's held→either mutant and five more killed; `read_test.py` passes.
Minors, wording only (for the gathering row): m1 "drops equal lost visit for visit" is off by 1-3 on 8 of 16 Wbo visits; n1 a two-line comment in `link.sh`.
Fixtures: a GitHub runner's veth and kernel, a model of a policer, no provider's; frame 0, no viewer. Not run here: the whole gate (this base has no line-doc size step).
ready to merge: claude/policer-bundles, 8c9d4c16a; claude/policer-bundles-doc, f4bdfa07b. POLICER-PROFILE-FIX is next.
In plain words: I checked the fix from scratch. The test limiter now really judges each packet (one decision per packet, and an oversized burst gets through in part), the plan was published before the runs, and every number in the write-up comes out the same when recomputed; two extra runs agree. Behind a strict per-packet limiter our server still beats HTTP/2, about one second against two. Nothing needs fixing beyond two wording nits.
