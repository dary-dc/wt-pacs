state: done
started: 2026-12-23 06:08 UTC
heartbeat: 2026-12-23 06:56 UTC
by: 9SGUeWaZ
outputs: claude/policer-bundles dbc9e6b8f (PR 718, draft, into claude/policer-cause); claude/policer-bundles-doc 627471efd (PR 719, draft, into claude/policer-cause-doc); POLICER-PROFILE-FIX and its review appended

## Resume

2026-12-23 06:43 UTC: 06:58 UTC: section on claude/policer-bundles-doc ecbdc06e0 (from claude/policer-cause-doc); next: POLICER-PROFILE-FIX and its review appended to docs/queue-measure-2026-12-22.md, line doc on claude/policer-bundles, two draft PRs, done
2026-12-23 06:41 UTC: 06:47 UTC: rows committed at 7046612c6 (run 51265161571; rule 0aae0ff12 before it). V3 holds (HOST Wr x13.8), V2 not (WIRE), V1 Wr only (BUNDLE Wb 8/8 client no-byte timeouts). Next: h3-fetch.md section on claude/policer-bundles-doc (worktree /tmp/claude-0/doc), the fix row POLICER-PROFILE-FIX appended, line doc, PRs, done
2026-12-23 06:22 UTC: 06:50 UTC: rule 0aae0ff12 (pre-registered: the host's chain hands netem's whole bundle to the policer's 3 kB fifo, theory from v6.18) and the CI cell 1ada637f7 pushed on claude/policer-bundles; next: read the workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/policer-bundles), fix the harness if it fails, commit the rows artifact under lab/policer-bundles/rows/, then h3-fetch.md's section on claude/policer-bundles-doc from claude/policer-cause-doc
2026-12-23 06:08 UTC: claimed. Next: the brief.

## Result

**Done: a flaw of our test link, not a loss to HTTP/2.** CI cell on `claude/policer-bundles` (rule `0aae0ff12` pushed before any row, cell `1ada637f7`, rows `7046612c6`, run 51265161571, repeated by run 51268283780 at `dbc9e6b8f`; draft PR 718 into `claude/policer-cause`); section `docs/transport/evidence/h3-fetch.md` §Bundles behind the host's policer on `claude/policer-bundles-doc` `627471efd` (draft PR 719 into `claude/policer-cause-doc`), with the cause section, its 41 % and the extension's W readings corrected in place.
1. **Theory, read before any row** (Linux v6.18 `sch_tbf.c`, `sch_netem.c`, quoted): the host's `policer-10` has a splitter above netem, so the policer never sees a whole bundle (the cause section's C7 wording was a bare tbf's); but netem moves every due packet into its child before dequeuing, so a bundle's datagrams reach the 3 kB fifo together and two survive.
2. **Setup check, measured**, all 15 cells as predicted: HOST passes 2 datagrams of every send of 3, 7 or 24 (560 drops for 560 lost), BUNDLE none, WIRE (a police action on arrival) all.
3. **Rounds, measured** (8 a arm, 467 835 B, fresh Chromium, product `TransportSession`; medians): HOST `cubic-restart` 15.8 s vs 1.15 s without offload and 1.93 s HTTP/2 (V3 holds); BUNDLE `cubic-restart` 33.3 s, `bbr` 8/8 visits ended by the client's 15 s no-byte deadline (V1 for `cubic-restart`; `bbr` not readable by the rule); WIRE: no collapse, every W arm 0.9-1.15 s vs HTTP/2 2.35 s (V2 does not hold). HTTP/2 ties across links; A/A ties.
4. **Missed**: `bbr` on HOST did not collapse (1.61 s), where the host measured 10-32 s: that part of the host's collapse stays unexplained.
5. **Fixtures and limits**: one GitHub runner (kernel 7.0.0-1020-azure, 4 vCPU, CPU not read), veth, 120 ms round trip, 10 Mbit/s; random bytes, frame 0 only, no viewer or decode; Playwright's Chromium, not 141; a model of a policer, no provider's; times only between arms interleaved there.
6. **Action**: POLICER-PROFILE-FIX and its review appended (the lab profile's `policer-10` made a policer on arrival, tested on a runner). Gate: the container lacks the WASM build's target; budget, links, lab-absent and the reader's test run instead (`POLICER-BUNDLES/gate.log`).

*For the owner, in plain words*: the lab host's speed limit releases each bundle of our packets all at once into a holding area that fits two, so it throws away the rest of every bundle even with allowance left; a real line's limiter judges each packet as it arrives. Rebuilt exactly on a test machine, the host's limit brought back the collapse (16 s instead of about 1 for the older congestion method) and switching bundling off removed it; behind a real-line style limiter nothing collapsed and our server delivered the picture in about 1 second against HTTP/2's 2. So we do not lose to HTTP/2 on a strictly limited line in this test; the fix is to the lab's limiter. *Owner*: reinstalling the lab host's helper once POLICER-PROFILE-FIX lands is yours; BBR's slowness on the host remains open.
