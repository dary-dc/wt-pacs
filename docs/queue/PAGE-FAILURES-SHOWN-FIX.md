state: done
started: 2026-12-25 16:35 UTC
heartbeat: 2026-12-25 17:44 UTC
by: 5X19EcQC
outputs: claude/page-failures-shown-fix 44df77d45, PR 903

## Resume

2026-12-25 17:35 UTC: 20:05 UTC: draft PR 903 into claude/release-v0 at 44df77d45. Next: fallback-check result, ledger.py done
2026-12-25 17:31 UTC: 19:50 UTC: claude/release-v0 merged into the branch (44df77d45, conflicts resolved; failure/series/level checks green on it). Gate cannot run here (no transport WASM). Next: run_check.sh's ts arms, draft PR into claude/release-v0, done
2026-12-25 17:23 UTC: 19:15 UTC: eb4a213ea pushed (downloader test 20/20 loaded). Running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/PAGE-FAILURES-SHOWN-FIX/gate.log; then draft PR into claude/release-v0, line-doc size on the merged tree, done
2026-12-25 17:17 UTC: 18:55 UTC: 72a8c684a pushed (docs, line doc); PAGE-REFUSAL-SEEN + review appended on the ledger. In progress (unpushed): carriersWorld's poll cap 50->500 for a load-sensitive 'silent session'; 20 loaded runs going. Next: commit it if green, gate --brief, draft PR, done
2026-12-25 17:12 UTC: 18:20 UTC: b00d7298a pushed: (8) found measured (a 10 s decoder deadline of the need/crash worlds fires into 'both down'; 1 of 18 runs failed under 8 busy loops), fixed in the test; 20 loaded runs on the fix running. Next: append the phone-refusal fix row + review, evidence (8), line doc, gate, draft PR
2026-12-25 17:00 UTC: 17:55 UTC: 0e7bc21e8 pushed (docs, every mutant killed, mutants.log and on-old-tip.txt on the ledger). Next: (8) downloader.test.mjs 20x beside a cargo release build; phone visibility of a refusal before the picture (fix row?); line doc; gate; draft PR into claude/release-v0
2026-12-25 16:47 UTC: 17:25 UTC: fixes 1-7 pushed c1dd83d90 (failure-check green at 412 touch and 800; series/level checks green without refusal allowance). Next: the check against claude/page-failures-shown's product (must fail), a mutant per fix, the downloader test 20x under load, docs, line doc, gate, draft PR
2026-12-25 16:38 UTC: 16:50 UTC: branch claude/page-failures-shown-fix from claude/page-failures-shown 0a6d99cc0 (local); release build done; next: baseline failure-check, then fixes 1-7 in viewer.js, screen.js, controller.js, htj2k.js
2026-12-25 16:35 UTC: claimed. Next: the brief.

## Result

Done: the seven readings fixed, one change each where the text is made, no flag. `claude/page-failures-shown-fix` 44df77d45 (carries PR 883, `claude/release-v0` merged in), draft PR 903 into `claude/release-v0`.
Fixed (measured, headless Chromium 159, SwiftShader, one 4-core container, the check's own series, at 412 px with touch and at 800 px): (1) a refused codestream is named in words, not a number; (2) errors count frames from 1; (3) the fill ends and says `1 failed`; (4) the painter's loss clears once its context is restored; (5) an unserved series in a dialling link is refused by name with no page error, because a refusal no longer throws, so the series and level checks drop their allowance; (6) a refused slice is marked over the picture, `NOT SHOWN — <reason>`, and its number is final; (7) `NOT EXACT, not shown — <digests>`.
Checked: `failure-check.mjs` asserts the visible text at both widths, and all 20 of its asserts fail on PR 883's tip. 19 mutants, each failing its test (`mutants.log`). One survived at first (a refusal's progress event), and a controller test now covers it.
(8) Measured: under 8 busy loops, 2 of 20 runs of `downloader.test.mjs` failed. An earlier world's 10 s decoder deadline posted into `both down`'s messages. It was not the 3 s IndexedDB stand-in: that test takes 23–40 ms. The same leak was fixed in the release branch meanwhile (PR 893), and its form is kept. One more load-sensitive wait (500 ms, now 5 s) was found and fixed. Afterwards 20 of 20 loaded runs passed.
Gate did not run here: there is no transport WASM build and nothing may be installed. CI did not run either. What ran green on the merged tree: the failure, series, level, early-key and finger checks, `check.mjs`'s ts arms, 43 of the gate's node test files, the comment budget, and the line-doc size (12 288 bytes, one merged entry dropped, logged in `CLIENT-TRIM-FIX/map.md`). `crafted.mjs` and `fallback-check.mjs` fail their WebSocket arms here, `crafted.mjs` the same way on PR 883's tip and `fallback-check.mjs` on `claude/release-v0`'s, because the WebSocket client's module does not load here.
Found and queued: on a phone, a refusal before the first picture leaves a black screen, and a missing exact series reads only `AV1 view`. In both cases the reason is on the status line, hidden until a tap. PAGE-REFUSAL-SEEN and its review are appended.
For the owner: when a picture cannot be shown, the page now says so over the picture itself, in words, on a phone too. Before, a phone showed a black slice marked as still loading. Frame numbers in error messages now match the number on screen. "filling" no longer runs forever after a failure. A graphics error clears once the picture is back. A link to a series that does not exist says so instead of "loading…". Two cases are still only on the hidden status bar on a phone, and their fix is queued.
