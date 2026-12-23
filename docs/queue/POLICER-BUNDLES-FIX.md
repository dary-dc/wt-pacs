state: done
started: 2026-12-23 07:07 UTC
heartbeat: 2026-12-23 07:23 UTC
by: wSxma88z
outputs: claude/policer-bundles 8c9d4c16a (PR 718), claude/policer-bundles-doc f4bdfa07b (PR 719)

## Resume

2026-12-23 07:21 UTC: rows of both fix runs committed on claude/policer-bundles 9ab03624e (every prediction held but BUNDLE's G32: 40 not 0); next: h3-fetch.md section corrected on claude/policer-bundles-doc, line doc, PR 718/719 bodies, ledger done
2026-12-23 07:10 UTC: rule.md fix section e7660f9b1, harness 16324da74 pushed on claude/policer-bundles; next: the CI run's artifact into rows/2026-12-23-fix, read.py, then h3-fetch.md on claude/policer-bundles-doc; gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/policer-bundles
2026-12-23 07:07 UTC: claimed. Next: the brief.

## Result

Done. B1, m1, m2 closed. Protocol's dated section pre-registered at `e7660f9b1` (`lab/policer-bundles/rule.md`), pushed with the cell `16324da74` before any row; rows of runs 51273073724 and 51273201607 (same harness) at `9ab03624e` on `claude/policer-bundles`.
WIRE now polices each datagram (option 1: the server's veth segments before it sends). Setup check, **measured**: a 32-datagram send (≈39.7 kB, over the 32 kB bucket) arrives 26 a trial (520 of 640; a bundle policer passes 0); police decisions 1 841 for 1 841 packets, and 19 444/19 444, 19 694/19 694 over the rounds' WIRE visits. One prediction missed: BUNDLE's 32-datagram send gave 40, not 0 (theory: a send over the bare tbf's 32 kB max_size is segmented, two fit its fifo); BUNDLE is not in these rounds.
Rounds, **measured**, 8 each, both runs: on WIRE Wb 876/833 ms, Wbo 1 040/1 027, Wr 1 158/1 156, Wro 1 151/1 151, H 2 173/2 212; each offload arm ties its offload-off arm, every W arm ×0.38-0.53 of H: **V2 does not hold**. Anchor HOST Wr ×12.5/×13.1 its offload-off arm (holds). No misses in 112 visits.
`h3-fetch.md` §Bundles behind the host's policer corrected in place on `claude/policer-bundles-doc` `f4bdfa07b` (first WIRE named a bundle policer, the new subsection, verdict and plain words; m2). m1: `read_test.py` case with one V1 pair collapsing, held→either killed, three more mutants killed. PRs 718, 719 bodies updated, not merged.
Fixtures and limits: a GitHub runner's veth and kernel (7.0.0-1020-azure), a model of a policer, no provider's; frame 0 (467 835 seeded bytes), no viewer; times only between arms interleaved on the runner.
Gate: stops at its prerequisites in this container (the WASM client needs the wasm32 target and binaryen, an install the procedure forbids; gate.yml does not run on this branch); comment budget, `read_test.py`, link check (3 unresolved, the same on the base) and syntax checks run: `docs/queue/POLICER-BUNDLES-FIX/gate.log`. No new defect to act on: the BUNDLE miss is a probe's prediction; `bbr`'s collapse on the host stays open as before. Next: POLICER-BUNDLES-FIX-REVIEW, then POLICER-PROFILE-FIX.
In plain words: the review found our "real-line" test limiter was judging a whole bundle of packets at once instead of each packet. We fixed it to judge each packet, proved it does (one decision per packet; a bundle larger than the allowance now gets through in part), and reran the comparison twice. Behind that limiter our server still delivers the picture in about one second against HTTP/2's two, bundling on or off; the collapse is still only on the lab host's own limiter. So the answer stands: we do not lose to HTTP/2 on a strictly limited line in this test.
