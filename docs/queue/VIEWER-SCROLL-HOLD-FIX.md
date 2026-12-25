state: done
started: 2026-12-25 21:29 UTC
heartbeat: 2026-12-25 23:53 UTC
by: oyBuPX3t
outputs: claude/viewer-scroll-hold-fix, bd8ae0277, PR 928

## Resume

2026-12-25 23:45 UTC: Counted run 51860602448 still in visits (~45 min in). Next as before.
2026-12-25 23:26 UTC: Counted run 51860602448 still in visits. Next as before.
2026-12-25 23:06 UTC: Counted run 51860602448 at 4f6626fe5 in its visits (PR 928). Next: rows to lab/viewer-shell/runs/<run>/, Results + verdict, LINK-IPHONE-LEAN-FIX row appended (product_test + §Results 3 correction), line doc, done.
2026-12-25 22:56 UTC: 4f6626fe5: counted run 51860602448 in flight (3 rounds, empty/viewer x channel/window; protocol at f1331fda4, amended 351fe722f). Setup 2: window probe holds 0.01-0.10, channel probe 0.10-0.81 even on the empty page. Next: copy artifact to lab/viewer-shell/runs/51860602448/, Results + verdict, correct leanest-link page via fix row, line doc, done.
2026-12-25 22:45 UTC: Second setup run 51855938851 still in its visits. Next: read it, then counted run.
2026-12-25 22:25 UTC: 351fe722f: second setup run 51855938851 in flight (4 arms: empty/viewer x channel/window). CI gate on PR 928 fails on product_test.sh (app-session.js in --product, from PR 923, not this row): fix row to append at the end. Next: read setup 2, counted run.
2026-12-25 22:14 UTC: 351fe722f: protocol amended after setup run 51851448809 (empty page holds 0.13-0.60; viewer JS 0.7-2.1%; window probe added). Second setup run in flight. Next: read it, then the counted run (push without [setup]).
2026-12-25 22:03 UTC: Setup run 51851448809 still in its visits step (PR 928). Next: read artifact viewer-scroll-hold; fix tools if visits timed out; then counted run.
2026-12-25 21:38 UTC: Draft PR 928 into claude/release-v0. Gate stops at prerequisites (no wasm-pack in container; not installed); comment budget and hold_read_test pass. Setup run 51851448809 in flight. Next: read its artifact; then counted run.
2026-12-25 21:36 UTC: f1331fda4: protocol docs/app/evidence/viewer-scroll-hold.md + tools pushed; setup run of viewer-scroll-hold.yml in flight. Next: read its artifact (gh api runs?branch=claude/viewer-scroll-hold-fix), fix, then the counted run (push without [setup]), commit rows to lab/viewer-shell/runs/<run>/.
2026-12-25 21:32 UTC: Branch claude/viewer-scroll-hold-fix = release-v0 f238db911 + merge of link-iphone-lean 32e74ddc6. Next: hold.js (attribution at document start), empty.html (control), hold.sh + workflow viewer-scroll-hold.yml, protocol in docs/app/evidence/viewer-scroll-hold.md pushed before the counted run.
2026-12-25 21:29 UTC: claimed. Next: the brief.

## Result

Done. The hold LINK-IPHONE-LEAN reported was the probe's, not our viewer's: nothing in the viewer to remove. Evidence: docs/app/evidence/viewer-scroll-hold.md on claude/viewer-scroll-hold-fix (bd8ae0277), draft PR 928 into claude/release-v0. Protocol at f1331fda4, amended at 351fe722f before the counted run 51860602448 (at 4f6626fe5).
Measured, behaviour only: 36 visits, all painted, on iOS 26.2/26.4/26.5 simulators (macos-26, Xcode 26.6), dbts_a1 on demand, the app client on the scheme, scripted wheel and slider every 16 ms. A MessageChannel loop holds 0.02-0.67 on an empty page with no script. A window-message loop finds the thread free 0.98-1.00 there, and free 0.88-0.96 while the viewer scrolls (a mean wait of 0.4-3.9 ms, the longest gap 135 ms). The viewer's own callbacks are at most 2.4 % of a scroll phase. P3 refuted, P4 held.
Theory: WebKit e3a486c029c5's WebMessagePortChannelProvider makes a round trip to the networking process before each port delivery. Two setup runs (51851448809, 51855938851) found the control and the second probe; their rows are in lab/viewer-shell/runs/.
Limits: simulators on a shared Mac runner, scripted events, one series. No phone's time; a phone owes the window probe during a finger's scroll.
Appended: LINK-IPHONE-LEAN-FIX (correct §Results 3 in place; product_test.sh red on app-session.js, inherited by PR 928 through PR 923's merge) and WORKER-PORT-WAIT-IOS (does each message between our two workers pay that wait), each with its review.
Not run: scripts/gate.sh stops at its prerequisites here (no wasm-pack, not installed). CI's gate on PR 928 fails only at product_test.sh, which comes from PR 923. The comment budget, the link check and hold_read_test pass (two mutants caught).
Stacked: PR 928 merges claude/link-iphone-lean at 32e74ddc6; merge it only after PR 923's content reaches claude/release-v0.
Owner: none asked.
