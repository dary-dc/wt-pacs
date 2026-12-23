state: done
started: 2026-12-23 13:45 UTC
heartbeat: 2026-12-23 13:53 UTC
by: k9e5mgXR
outputs: docs/queue/WT-START-WINDOW-READ-REVIEW/findings.md; reviewed claude/wt-start-window-read 1cf3b2aa2, PR 744, not merged

## Plan

Decides: whether PR 744 (claude/wt-start-window-read 1cf3b2aa2) holds: the frozen window named at its line, the replay test, the fix proposed, nothing else changed.
1. The quotes: quinn-proto 0.11.19 bbr/mod.rs and quiche's MaybeUpdateMinRtt checked verbatim against the sources (cargo registry / upstream).
2. The claims rerun: server/tests/bbr_window.rs run on the branch, patched and default; numbers as the page says.
3. The mutants redone: the proposed fix (min_rtt zero taken) and the default without the expiry clause; plus one of my own (the test's assertion weakened).
4. §11's traces: the 7 frozen visits' exit windows recomputed from the kept rows.
5. The diff against claude/wt-start-probe-rtt: nothing outside the brief; comment budget; the simpler form looked for; the gate's line-doc size step on the merged scratch tree.
End: "ready to merge: branch, commit" (not merged, per the row) or fix rows appended.

## Resume

2026-12-23 13:49 UTC: 2026-12-23 13:49 UTC: quinn-proto 0.11.19 lines (89, 213-219, 264-274, 313-327, 411-413, 498), on_ack before rtt.update, pacing from the window, quiche 18c2e9042 l.542-546 and 831, quinn main l.411/327 all checked verbatim; §11 traces recomputed (7 WTs Drain at 240000+48024..116160; WT ends 13.9-28.7 MB; Startup 35.1-39.5 MB) match; bbr_window passes both builds. Next: mutants (/tmp/claude-0/mut.sh: mutA default w/o expiry, fixB lab with fix), diff scope, comment budget, line-doc size on merged tree, findings.
2026-12-23 13:45 UTC: claimed. Next: the brief.

## Result

Done. Blind review of claude/wt-start-window-read 1cf3b2aa2 (draft PR 744 into claude/wt-start-probe-rtt): no blocker. Ready to merge: claude/wt-start-window-read, 1cf3b2aa2 (not merged, as the row says). Findings: docs/queue/WT-START-WINDOW-READ-REVIEW/findings.md.
- Quotes checked verbatim (derived): quinn-proto 0.11.19 bbr/mod.rs l. 89, 213-219, 264-274, 313-327, 411-413, 498; on_ack runs before the first RTT sample; pacing comes from the window; quiche 18c2e9042 l. 542-546, 831; quinn main unchanged.
- §11's traces recomputed (measured, kept rows): 7 of 20 WTs visits entered Drain at 240 000 + 48 024-116 160 B; WT windows end at 13.9-28.7 MB. Both match.
- Rerun here: bbr_window gives 10 001 300 B / 40 ms (default) and 241 300 B / 0 ns (lab). The author's two mutants fail it. This review's own mutant also passes: quiche's Startup comparison restored, the numbers do not change, so the freeze comes from min_rtt alone. Server tests and the gate's lab step pass. Line doc 12 272 B on the merged tree.
- Minors, no fix row (doc wording and a status line; this file's rule gathers them): m1, "the pacing rate never reads min_rtt" is too strong, because l. 297 reads it once to seed Startup's rate. m2, the author's gate stopped at prerequisites (wasm pkg missing) and the status file does not say so; the client, browser and decoder steps were run by neither session. n1 (theory): with the fix, BBR's first min_rtt is the 333 ms initial RTT for one batch, which the replay does not model.
- Fixtures: one container, a modelled link (no queue, no Chrome). It confirms the mechanism, not a visit's time.
For the owner: the explanation holds. Our lab patch left BBR's round-trip estimate at zero, so BBR sized its window from its 240 KB start. The source says so, the kept traces agree, and the offline test shows it both ways. The one-line fix restores the window offline. Whether it gives the fast start without the cost on the rig is still your call: rerun §10 with the fix?
