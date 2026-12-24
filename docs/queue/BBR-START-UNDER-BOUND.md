state: done
started: 2026-12-24 02:20 UTC
heartbeat: 2026-12-24 03:06 UTC
by: j8MS5dkF
outputs: claude/bbr-start-for-release d7a27719e (PR 785, draft); claude/bbr-start-for-release-run bd9e305a3

## Resume

2026-12-24 03:02 UTC: Run 2 read (bd9e305a3); §8 + design line + line doc on claude/bbr-start-for-release (latest pushed); merged-tree line-doc size checked (12232 B). Next: gate --quick --no-browser on the run branch, log to docs/queue/BBR-START-UNDER-BOUND/gate.log, then ledger.py done.
2026-12-24 02:45 UTC: Counted run 2 (51492946401 at d6f6c1237) in progress, both cells' visits running. Next as before: artifacts into lab/bbr-start/rows/, read-run-2.md, §8, design line, line doc.
2026-12-24 02:36 UTC: Smoke 51491062643 read (banners right; held under the bound is the cap, so §7 amended at 4530b8889: test 5 reported for -B). Counted run 2 = 51492946401 at d6f6c1237 on claude/bbr-start-for-release-run. Next: when it completes, download artifacts (gh api .../runs/51492946401/artifacts), copy rows+traces into lab/bbr-start/rows/, read.py *-run-2.jsonl > rows/read-run-2.md, write §8 on claude/bbr-start-for-release, design.md line, line doc. Pull with --rebase=merges on the run branch (it holds merges).
2026-12-24 02:24 UTC: Page §7 pre-registered at d756b0554 (claude/bbr-start-for-release); run branch 4f25ea47b: four arms, read.py pairs, tests OK and mutated; smoke pushed. Next: read the smoke run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/bbr-start-for-release-run), banners bbr-bound, then plan.json mode counted run 2 and push.
2026-12-24 02:21 UTC: Claimed 02:20. Read: --congestion bbr-bound exists at REL f893d7743 and FIX 672cece23; the cc trace's mode is null under bbr-bound (cc_trace.rs:89 downcasts to Bbr only), so tests 5-6 for -B arms read the window (run 1: ProbeRtt visits min window 4800-5680 B, others >=135 kB). Next: page §7 on claude/bbr-start-for-release (worktree /tmp/wt-page), then run.mjs arms REL-B/FIX-B + read.py four arms on claude/bbr-start-for-release-run (/tmp/wt-run), smoke, counted.
2026-12-24 02:20 UTC: claimed. Next: the brief.

## Result

Done. §7 pre-registered at d756b0554 (amended after the smoke at 4530b8889: a bound arm's "held" is its cap, so test 5 is reported there), counted run 51492946401 at d6f6c1237, §8 at 17838a839 on claude/bbr-start-for-release (PR 785, draft); rows and read-run-2.md at bd9e305a3 on claude/bbr-start-for-release-run.
Bytes for each byte needed (measured, medians), REL / FIX / REL-B / FIX-B: 1000-40-q10 1.302 / 1.424 / 1.139 / 1.165×; 300-40-l1 1.398 / 1.424 / 1.181 / 1.122×.
First image's gain under the bound (FIX-B against REL-B): −66 ms (−256 to +60) and −254 ms (−311 to +28), neither interval wholly below 0; against the release (FIX-B against REL): −223 and −156 ms, both below 0.
Verdict by §7's table: test A fails on bytes at 1000-40-q10 (+0.026×, margin 0.02): the bound shrinks the clock's extra bytes but does not remove them, so the overshoot is T1's and the patch waits for it. At 1 % loss the bound itself slows the fill 17 % against the release (tail 3.7 s): early small rounds cross its 2 % threshold (§7's theory refuted). Nothing to build: bbr-bound is opt-in, and its cost is T1's evidence.
Limits: GitHub ubuntu-24.04 runners, headless Chrome, a kernel shaper on veth (not a radio), dbts_b1 frames 0–15 and 40, two cells at 40 ms, the first 2 s of a connection, ten visits a kind and arm; under the bound the trace has no BBR mode, so ProbeRtt is read from the window (one FIX-B visit's read is the bound's 4-packet floor, from its trace). Host not saturated (busiest core 0.60). Gate --quick --no-browser --parts lab on the run branch: OK (two steps skipped by name, docs/queue/BBR-START-UNDER-BOUND/gate.log); the page branch merged onto claude/release-v0 in a scratch tree fits the line-doc size (12 232 B, its one conflict the transport line doc's header, from the earlier row).
For the owner: the fix makes the first image appear about a fifth of a second sooner. Turning on the loss bound cuts the extra network traffic the fix causes, but some extra is still there. The bound also slows loading on a link that randomly loses 1 % of its packets. So the fix should wait until the broader choice of congestion controller (T1) is made, unless you decide the faster first image is worth the bytes.
