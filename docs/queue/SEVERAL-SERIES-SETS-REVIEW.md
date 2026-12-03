state: done
started: 2026-12-03 07:06 UTC
heartbeat: 2026-12-03 07:39 UTC
by: ghbSqtte
outputs: PR 479 (claude/several-series-sets ade2f4274 into claude/eval-release, draft, opened by this row), its §Review; merged --no-ff, claude/eval-release d2385e9c5, the line doc 5ef5da302; docs/queue/SEVERAL-SERIES-SETS-REVIEW/ (run.log, open-every-id.mjs, open.txt, gate.log)
## Resume
Done. Merged before RELEASE-REVIEW's claim (Amendment 8 freezes merges only from that claim). RELEASE-REVIEW reads PR 479 as
part of the release.
## Result
1. PR 479 opened (draft) from the author's pr-body.md; the review is in its body, §Review. No blocker; merged --no-ff by
   the rule, the merged tree the gated one (the release tip dee246400 unmoved).
2. Each set made or refused by name (*measured*, once): `scripts/demo-series.sh` from scratch, every default set, exit 0,
   832 s, 40 series, every byte count equal to the author's table; one refusal named (`usb_cine_rgb-q8-g8`, grey only);
   `dbts_b_max`'s level-6 views passed the WebCodecs check.
3. One `--root` server: all 40 ids laid out by series-root.sh, linked at `/`, each opened at `?series=<id>&fill=0` in
   headless Chromium with its first frame and its frame count, no error (open.txt).
4. The plan's test mutated again: 4 of 4 killed.
5. Gate on the merged tree green up to the decoders' rebuild (no Docker daemon; no decoder touched); the three absence
   checks by hand, OK. Non-blockers N1-N4 in the PR body (a silent drop if a plan fails mid-run; a long level id made
   though refused; a missing browser misnamed as a WebCodecs refusal; the level-5 refusal path untested in the script).
Fixtures: the public sets of docs/FIXTURES.md (breast clips lossy-sourced, liver clips the only sound cine); one 4-core
x86-64 container; first frames on SwiftShader, not a phone or GPU decoder; whole fills not run.

For the owner: the script that makes every demo series was checked by running it again from nothing. It produced the
same 40 series, byte for byte, in about 14 minutes on 4 cores. Then all 40 were served from one server, the way the demo
host will serve them. Each appeared on the list page and opened by its link. The colour clip correctly gets no AV1 view.
The largest volume's views, which need a newer AV1 level, decoded in desktop Chromium; a phone is still untested. There
are four small robustness gaps, all on paths that today's sets never reach. The change is now in the release branch.
No owner decision.
