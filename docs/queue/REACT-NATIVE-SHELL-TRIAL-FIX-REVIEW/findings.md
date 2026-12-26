# REACT-NATIVE-SHELL-TRIAL-FIX-REVIEW: findings (2026-12-26)

Blind (§Reviews): this session wrote none of the work. Read: `claude/shell-react-native` 748d85404..15e792c82
(545780eb1, d16100a24, 15e792c82), against the fix row's brief and plan in `docs/queue-measure-2026-12-22.md`.

## Checked

1. **Protocol before the run.** 545780eb1 (the bounds note, the old creation in `didMoveToWindow` kept as the mutant,
   `ROUNDS=6 ROUND_VISITS="fill cine"` in the workflow) committed 22:03:52 UTC; run 52015336373 created 22:03:56 UTC at
   head 545780eb1f19, conclusion success (GitHub API, read here).
2. **Rows are the run's.** Artifact 17939971977 (`shell-react-native-ios`) downloaded: `rows.jsonl`, `apps.jsonl`,
   `device.txt`, `Podfile.lock` byte-equal to the committed copies.
3. **Recounted** from `rows.jsonl` by a script here (*measured*, the run's): 24 visits, 6 rounds × {fill, cine} × 2 arms;
   56/56 exact, 0 inexact, 0 errors, read-backs worst 0 in every visit; 1179×2277 in 8 (plain 3 of 12, React Native 5
   of 12), 1179×1998 in 16; the note `page loading in 393x852, safe area 0+0 pt` in 12 of 12 React Native visits,
   whichever size followed. At each size and read-back index the set of SHA-256 is the same in both arms (index 55 is
   read back twice a visit, two hashes, both in both arms). Every figure in §Trial, README and the cause row's plan matches.
4. **The brief's else-branch, applied as written.** No empty bounds in the mutant, so the theory is withdrawn in §Trial
   (claim, what refuted it, corrected claim: the `disk-access.md` §2 form), the cause named not found, the fix's run not
   made, the first run's row kept and corrected in place. Its plain-shell claim checked: `lab/page-whole/ios/App.swift`
   at the trial's plain tree 956fa267d makes its web view with `WKWebView(frame: window.bounds, ...)`.
5. **Code.** Net change against 748d85404: one note line in `OurPage` and `ROUND_VISITS` in `ios/run.sh`; the workflow
   byte-equal to 748d85404's. `ROUND_VISITS`' default order reproduced equal to the old one for rounds 1-2, and the
   six-round `fill cine` order reproduced equal to the rows' order. The simplest form: yes (one interpolated note).
   No test is changed or added, so no mutant to redo beyond the run's own.
6. **Gate (partial).** Scratch merge of 15e792c82 onto `claude/app-docs-gather` (its PR's base) clean; line docs within
   12 288 bytes (`docs/lines/app.md` 12 282); `comment_budget.sh` ok; `bash -n ios/run.sh` ok. The full gate not run here
   (no WASM toolchain in this container; nothing installed); no Swift built here.

## Minors (no fix row; gathered at the end per the 2026-12-23 rule)

* m1, wording: §Trial's plain words say the plain app laid out taller "as often as in React Native"; the rows say 3 of 12
  against 5 of 12. Better: "in both apps (3 and 5 of 12 visits)".
* n1, for the cause row (*derived*, not measured): bounds 393×852 pt at 3× is 2556 px; 2277 = 2556 − 279 and
  1998 = 2556 − 2 × 279. So the taller read-back is not the full height either: the two loads differ by the insets taken
  once more, not by insets against none. Added as one line to IOS-PAGE-TWO-HEIGHTS-CAUSE's brief, which has not started.

## Verdict

ready to merge: claude/shell-react-native, 15e792c82
