state: done
started: 2026-12-26 22:46 UTC
heartbeat: 2026-12-26 22:49 UTC
by: S3kszWbe
outputs: claude/work-ledger d46a3d3a6 (findings); reviewed claude/shell-react-native 15e792c82, PR 1006

## Plan

Blind (§Reviews) review of REACT-NATIVE-SHELL-TRIAL-FIX: commits 545780eb1, d16100a24, 15e792c82 on
`claude/shell-react-native` (parent 748d85404), read against the fix row's brief and plan.
1. The protocol: the bounds note and the mutant (old creation kept) pushed before run 52015336373 counted; the run is at 545780eb1.
2. The rows: d16100a24's rows against the raw workflow artifact (re-downloaded if reachable); bounds, insets, read-back
   sizes and hashes recounted by a script here (8/24 tall, plain 3/12, RN 5/12, 56/56 exact, bounds 393x852 in 12/12).
3. The else-branch applied as the brief says: no empty bounds -> theory withdrawn in §Trial, cause named as not found;
   the fix's run rightly not made; the first run's row kept, corrected in place (disk-access §2 form).
4. Code: the note is the simplest form; ROUND_VISITS keeps the default order (run.sh read); the workflow restored
   byte-equal to 748d85404's; nothing outside the brief changed (diff --stat 748d85404..15e792c82).
5. The appended cause row's facts against the rows. Line doc size on a scratch merge onto the target.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-26 22:48 UTC: rows recounted and byte-equal to artifact 17939971977 (run 52015336373 at 545780eb1, pushed 4 s before the run); next: plain shell's creation claim, scratch merge onto claude/app-docs-gather line-doc size, findings
2026-12-26 22:46 UTC: claimed. Next: the brief.

## Result

ready to merge: claude/shell-react-native, 15e792c82 (blind; findings `docs/queue/REACT-NATIVE-SHELL-TRIAL-FIX-REVIEW/findings.md`).
Checked: 545780eb1 (bounds note, old creation kept as the mutant) pushed 4 s before run 52015336373 ran at it; the committed rows byte-equal to artifact 17939971977.
Recounted (*measured*, iOS 18.6 simulator, iPhone 16, GitHub macOS runner, `dbts_a1`, 56 frames, 24 visits, behaviour only): 56/56 exact everywhere; 1179×2277 in 8 (plain 3/12, React Native 5/12), 1179×1998 in 16; bounds 393×852 pt, insets 0+0 in 12/12 React Native visits; same hashes in both arms at each size.
The brief's else-branch applied as written: theory withdrawn in place, fix not built, first run's row corrected in place; the plain shell's `window.bounds` creation checked in its source.
Code: one note line and ROUND_VISITS (default order reproduced unchanged); workflow byte-equal to 748d85404's.
Gate, partial: scratch merge onto claude/app-docs-gather clean, line docs within 12 288 bytes (app.md 12 282), comment budget ok; full gate not run here (no WASM toolchain, nothing installed).
Minor m1 (wording, no fix row): "as often as" against 3 vs 5 of 12. Note n1 (*derived*) added to IOS-PAGE-TWO-HEIGHTS-CAUSE's brief: 2556 px tall screen, the two heights 2556−279 and 2556−558.
Not merged (the row says so). Line doc not edited: it is not this row's branch and sits 6 bytes under its limit.
In plain words: the last step looked for a mistake in how the React Native app set up its web view on the iPhone simulator, and found none. It showed the plain app does the same thing. I re-downloaded the raw results, counted them again, and got the same numbers. The write-up says what was tested honestly, and the branch is ready for the owner to merge.
