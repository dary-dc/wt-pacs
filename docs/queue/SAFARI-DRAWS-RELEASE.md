state: done
started: 2026-12-24 00:21 UTC
heartbeat: 2026-12-24 02:14 UTC
by: Pt8Ww8TX
outputs: claude/safari-draws-release, a3021f76d, PR 787

## Resume

2026-12-24 02:07 UTC: 868f7ce61, PR 787. macos-15-intel's rounds running 50 min (job 159085617054, cap 03:03 UTC). Next: its rows or its timeout named in §4, ledger.py done.
2026-12-24 01:47 UTC: 868f7ce61, PR 787. macos-15-intel still in its rounds (job 159085617054, 120 min cap). Next: its rows, §4, ledger.py done.
2026-12-24 01:27 UTC: 868f7ce61, PR 787. macos-15-intel in its rounds (job 159085617054). Next: its rows into lab/safari-draws/rows/counted/macos-15-intel, §4, then ledger.py done.
2026-12-24 01:15 UTC: 868f7ce61, PR 787. macos-15-intel's rerun past brew, building the release. Next: its rows into lab/safari-draws/rows/counted/macos-15-intel, §4's image table and text, then ledger.py done.
2026-12-24 01:06 UTC: 868f7ce61: results, verdict (not fit as far as runners show: the known ~15 s hold; every frame exact), design.md line, lines/release, draft PR 787 into claude/release-v0. Waiting on macos-15-intel (run 51476198867 attempt 2); then its rows into rows/counted/macos-15-intel and §4, and ledger.py done.
2026-12-24 01:04 UTC: 546ec050b: counted rows for macos-26 and macos-15 committed (run 51476198867; its run on 546ec050b cancelled, rows only). macos-15-intel's job failed at brew (coreutils download timed out), rerun as attempt 2. Next: §4-§6 of the page, design.md line, rows of intel when done, line doc, PR into claude/release-v0.
2026-12-24 00:57 UTC: Counted run 51476198867 at 9a9421433 (pre-registration 74fd07546; its own run 51476160161 was cancelled pending by GitHub's concurrency, no job ran). Waiting. Next: rows to lab/safari-draws/rows/counted/<image>/, summary.py, §4-§6, design.md line, line doc, PR.
2026-12-24 00:46 UTC: 74fd07546 pre-registers the probe (P5); counted run started by that push; setup rows committed. Next: wait on the counted run (gh api 'repos/dary-dc/wt-pacs/actions/runs?branch=claude/safari-draws-release'), copy its rows to lab/safari-draws/rows/counted/<image>/, summary.py, write §4-§6 of docs/client/evidence/safari-draws-the-release.md, line doc, PR, fix row.
2026-12-24 00:34 UTC: 41630569a: macOS build fixed (TCP_USER_TIMEOUT swapped, lab only), macos-14 refused as unsupported, macos-15-intel added; setup run 51473580746 in its rounds (not counted). Next: read its artifacts (gh api repos/dary-dc/wt-pacs/actions/runs/51473580746/artifacts), fix the harness if needed, then the counted run; results into docs/client/evidence/safari-draws-the-release.md §4.
2026-12-24 00:25 UTC: 813089043 on claude/safari-draws-release: page pre-registered (docs/client/evidence/safari-draws-the-release.md), lab/safari-draws/, workflow safari-draws-release.yml; setup run (not counted) started by that push. Next: read it (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/safari-draws-release), fix the harness, then a counted run; results into §4.
2026-12-24 00:21 UTC: claimed. Next: the brief.

## Result

Done: not fit for Safari as far as GitHub's macOS runners show; every frame exact. Page pre-registered at `74fd07546`; counted run 51476198867 at `9a9421433` (the pre-registering commit's own run was cancelled by GitHub while pending, no job ran); setup runs 51472839414, 51473580746 not counted.
Release: `claude/release-gather-4` `b0faea90a` (PR 782), unchanged but its Linux-only calls swapped for the macOS build. Series: 80 copies of the committed 38 KB 16-bit grey frame. Arms interleaved (seed 1224), 3 rounds an arm an image: Safari over WebTransport and over the WebSocket, Chrome as control; the page's own check, a reader (steps, End, a return from another tab), a screenshot probe.
Measured, `macos-26` (26.7.3) and `macos-15` (15.8.3), Safari 27.2: Chrome 18 of 18 rounds pass. Safari receives 80 of 80 exact over both transports and the view worker reports every frame shown, but 31 of 72 reader points wait 13.1–16.9 s (every step to frame 3, every jump, 7 of 12 returns; derived, runners' behaviour only), and the page's check stops at "the WebGL2 context was lost" (12 of 12). The known hold (where-safari-holds-the-asks.md §8–§13); the bitmap hand-off that cured it on the stand-in is not in the release.
Safari's WebDriver screenshot shows no canvas on Apple-silicon images (probe: even 2D), so "drawn" is read from the page. `macos-15-intel` void: no WebGL2 for the Chrome control; Safari there loses its context before the first paint. `macos-14` refused ("The configuration 'macos-14-arm64-us-default' is not supported"); no image holds Safari 26.0–26.3.
Appended: PAINTER-START-LOST and its review (on a context lost at start the page names "Spread syntax requires ...iterable not be null or undefined"). No row for the hold: SAFARI-BITMAP-HANDOFF is that fix, held for the owner.
Outputs: docs/client/evidence/safari-draws-the-release.md, design.md's Safari entry, lab/safari-draws/ and its rows, .github/workflows/safari-draws-release.yml, lines/release; draft PR 787 into claude/release-v0, not merged.
Gate: stops at the missing WASM client build in this container (log in docs/queue/SAFARI-DRAWS-RELEASE/gate.log); comment budget, links (the base's 3), personal paths and line-doc size pass by hand; no product code changed.
For the owner: we opened the release in real Safari on GitHub's test Macs. Every picture arrived correct, bit for bit, over both connections. But Safari's graphics froze for about 15 seconds at the second step, at every jump to the last frame and after most returns from another tab, so a reader there would wait that long again and again. It is the same freeze found yesterday, and the change that cured it on a test page is not in this release. These Macs have virtual graphics chips, so they cannot say whether a real Mac or iPhone freezes.
Owner decision: before the release goes to a host Safari readers open, step through a few frames on a real Mac or iPhone; if it freezes there too, release SAFARI-BITMAP-HANDOFF first.
