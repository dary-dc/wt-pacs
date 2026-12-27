state: done
started: 2026-12-27 01:25 UTC
heartbeat: 2026-12-27 04:03 UTC
by: QdcabtFQ
outputs: claude/ios-page-heights, 520e2c68f, PR 1056

## Resume

2026-12-27 03:55 UTC: fixes' run 52040445224 visiting since 02:02; job timeout 180 min; next as before
2026-12-27 03:35 UTC: worker restarted 03:35; fixes' run 52040445224 still visiting; next as before
2026-12-27 03:19 UTC: fixes' run 52040445224 visiting since 02:02 (36 visits); next as before
2026-12-27 03:00 UTC: fixes' run 52040445224 visiting since 02:02 (36 visits, ~1.7 min each); next as before
2026-12-27 02:40 UTC: fixes' run 52040445224 visiting since 02:02 (36 visits); next as before
2026-12-27 02:21 UTC: fixes' run 52040445224 still visiting (36 visits); next as before
2026-12-27 02:01 UTC: cause results ce1c297a7; gate --parts lab,native OK (product part: wasm-pack absent here, not run); fixes' run 52040445224 visiting; next: its artifact to lab/page-whole/rows/ios-heights-fix-52040445224, results, verdict, plain words, line doc, PR into claude/page-whole-iphone
2026-12-27 01:50 UTC: fixes 83f93b4a3 (viewer.js ResizeObserver on canvas; App.swift .never), pre-registered bca89c382; fixes' run 52040445224 (3 arms x12) started; 52040319628 (rows commit) cancelled, not counted; next: read its artifact, commit rows to lab/page-whole/rows/ios-heights-fix-52040445224, results+verdict in page-whole-iphone.md, gate, PR
2026-12-27 01:49 UTC: rows 72f0c8ed2 (run 52038135017): innerHeight 759 in 12/12 (H3), insets late in 12/12, taller 2/12 = resize before the page's listener; next: page fix (ResizeObserver on canvas) + shell fix (.never), 3 arms x12 interleaved run
2026-12-27 01:39 UTC: counted run 52038135017 still running (fe9b87de3 protocol, f00b4c807 code); next: read its artifact ios-page-heights, commit rows to lab/page-whole/rows/ios-heights-52038135017, read H1-H3
2026-12-27 01:29 UTC: protocol fe9b87de3, instrumented f00b4c807; counted run 52038135017 (ios-page-heights.yml) running; next: gh api repos/dary-dc/wt-pacs/actions/runs/52038135017, download artifact ios-page-heights, commit rows to lab/page-whole/rows/ios-heights-52038135017, read H1-H3
2026-12-27 01:27 UTC: claimed; claude/ios-page-heights from origin/claude/page-whole-iphone 956fa267d; next: pre-register §Two heights in docs/app/evidence/page-whole-iphone.md, push, then lab/page-whole/ios/heights.js + .github/workflows/ios-page-heights.yml (iOS-18-6, Xcode 16.4, fill x12)
2026-12-27 01:25 UTC: claimed. Next: the brief.

## Result

Done. Both causes are ours and both are fixed. Branch claude/ios-page-heights at 520e2c68f, draft PR 1056 into claude/page-whole-iphone, written up in docs/app/evidence/page-whole-iphone.md §Two heights.
Measured on the iOS 18.6 simulator (iPhone 16, Xcode 16.4, the `fill` visit, the lab's dbts_a1 series). This is behaviour only, not timing.
Cause run 52038135017, 12 visits:
- `innerHeight` was 759 pt in all 12, so the shell's web view and the page's CSS each took out the safe area.
- The insets arrived late in all 12.
- In the 2 taller visits (2277) the window's `resize` came before `viewer.js` started listening, which it does only after `await connectView()`.
Fixes: the web view now uses `contentInsetAdjustmentBehavior = .never`, and a `ResizeObserver` on the canvas replaces the window listener and `makeRoom`'s resize call.
Fix run 52040445224, three arms interleaved: fix 12 of 12 at 1179×2277; page parent 3 of 12 at 2556; shell parent 12 of 12 at 1998. Every pre-registered prediction held, and every visit was 56 of 56 exact.
Gate: `--parts lab,native` passes. The product part did not run here (wasm-pack is missing); the client/viewer tests pass 27 of 27.
In plain words: the iPhone app took away the space for the notch and the home bar twice. The page sometimes also missed hearing about that space while it was connecting. Each open now shows the picture at the same height, the screen less the notch and home bar once.
No fix row added: the React Native shell's web view has the same double count but is a trial on its own branch. If that trial goes on, it needs the same one-line setting.
Owner: none. IOS-PAGE-TWO-HEIGHTS-CAUSE-REVIEW is next.
