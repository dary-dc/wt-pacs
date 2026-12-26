state: done
started: 2026-12-26 22:02 UTC
heartbeat: 2026-12-26 22:46 UTC
by: tDpnKoEx
outputs: claude/shell-react-native 15e792c82, PR 1006

## Resume

2026-12-26 22:44 UTC: 15e792c82: verdict written (theory withdrawn, no fix built); next: append IOS-PAGE-HEIGHT-CAUSE + review to the queue file, gate, PR 1006 body, done
2026-12-26 22:43 UTC: d16100a24: mutant run's rows committed; bounds 393x852 in 12/12 RN visits (never empty), plain shell also 2277 in 3/12: theory withdrawn per brief; next: §Trial corrected, workflow restored, cause row appended, line doc
2026-12-26 22:33 UTC: 545780eb1 pushed; mutant run 52015336373 ios job running since 22:07; next: its rows under docs/app/evidence/shell-react-native/run-52015336373-545780eb1/, then the fix commit (layoutSubviews) [ios]
2026-12-26 22:14 UTC: 545780eb1 pushed; mutant run 52015336373 still running; next: its rows under docs/app/evidence/shell-react-native/run-52015336373-545780eb1/, then the fix commit (layoutSubviews) [ios]
2026-12-26 22:04 UTC: 545780eb1 pushed (bounds note on the old creation = the mutant, ROUND_VISITS, workflow 6 rounds fill+cine); run 52015336373 in progress; next: when it ends, download artifact shell-react-native-ios, commit rows under docs/app/evidence/shell-react-native/run-52015336373-545780eb1/, then the fix commit (layoutSubviews) [ios]
2026-12-26 22:03 UTC: claimed; next: on claude/shell-react-native the bounds note + ROUND_VISITS in ios/run.sh, mutant run first ([ios], old creation), then the fix's run, then §Trial
2026-12-26 22:02 UTC: claimed. Next: the brief.

## Result

Theory withdrawn, no fix built; `claude/shell-react-native` 15e792c82, draft PR 1006 updated (body corrected).
Check (the brief's, pre-registered in the queue file): the app notes the bounds and insets its web view is made with; mutant first (old creation in `didMoveToWindow`), iOS job alone, `fill` and `cine`, 6 rounds interleaved with the plain shell: run 52015336373 at 545780eb1 (*measured*; iOS 18.6 simulator, iPhone 16, Xcode 16.4, GitHub macOS runner, demo set `dbts_a1`, 56 frames; behaviour only). Rows: `docs/app/evidence/shell-react-native/run-52015336373-545780eb1/`.
Result: bounds 393×852 pt, never empty, 12 of 12 React Native visits; insets 0+0 pt at creation in each, whichever size followed. Read-backs 1179×2277 in 8 of 24 visits — plain 3 of 12, React Native 5 of 12 — and 1179×1998 in 16; all 56/56 exact, at each size the same hashes in both shells. So the brief's else-branch: theory withdrawn in §Trial, cause named as not found and not React Native's; the fix's run not made (it could not decide anything).
Corrected in place: §Trial's table, *Ours met*, verdict and plain words; `docs/app/README.md` (two lines); line doc `app.md`. `ios/run.sh` takes ROUND_VISITS (default order unchanged, checked); the workflow restored to the trial's two rounds.
Appended (the same-day rule): IOS-PAGE-TWO-HEIGHTS-CAUSE and its review, not before 12-27 00:15 (the pace rule).
Gate: `scripts/gate.sh --quick --no-browser` stopped at its prerequisites (no WASM build here; nothing installed); comment budget passed; line docs within 12 288 bytes on a scratch merge onto `claude/app-docs-gather`. CI's gate did not run.
In plain words: one React Native visit on the iPhone simulator had shown the picture taller, and we guessed React Native set up its web view too early. Recording the web view's size showed it was never set up too early, and the plain app without React Native shows the picture taller just as often. So React Native is cleared of it; the two heights come from our page or Apple's web engine, and a new row looks for why.
