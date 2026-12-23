state: done
started: 2026-12-23 20:13 UTC
heartbeat: 2026-12-23 20:18 UTC
by: CVJ893eY
outputs: docs/queue/APP-TRIAL-PAINT-UNDER-PAGE-REVIEW/findings.md on claude/work-ledger; PR 776 not merged; fix row appended

## Plan
Decided: review PR 776 (claude/app-trial-paint-under-page, b4c042aba) blind against its brief, plan and protocol; nothing merged.
1. Protocol page pushed before the first counted run: 9f3996188 before 5faa88027's run 51423143493 (git log, run's head and created time).
2. Rows are what the page says: download run 51423143493's artifact, compare with the committed rows; recompute every number in the Result (56/56, share 1.0, 24/24/0, 1/1, repaint, mutant counts) with under_verdict.py and by hand.
3. Code: mutants redone (the two named, plus one of my own on the verdict), the claim stays in fixtures (DOM pointer events, slider-only page, simulator), the counts of lines (422 unused; 166 Swift, 248 Rust, 7 build.rs) recounted from the diff.
4. Nothing outside the brief changed (diff against claude/app-trial-no-socket; client/native/build.rs's change read); the simpler form looked for (option 1 vs 2; Painter::paint's RGBA defect has its action).
5. Line-doc size step on the merged tree onto claude/app-trial-no-socket.
Checked by: each item's command and its output in findings.md. Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-23 20:15 UTC: 20:40 UTC: read protocol (9f3996188, before counted run 51423143493 at 19:48), rows and verdict equal to the artifact; non-screen checks recomputed equal; read-backs not kept (checks 4-5 not recomputable); check 2 passes a scroll of 0; 'stops while away' not exercised. Next: line counts, diff scope, merged-tree line-doc step, findings.md.
2026-12-23 20:13 UTC: claimed. Next: the brief.

## Result

Blind review of PR 776 (`claude/app-trial-paint-under-page`, `b4c042aba`): one blocker, not merged; findings in `docs/queue/APP-TRIAL-PAINT-UNDER-PAGE-REVIEW/findings.md`.
Holds: the protocol (9f3996188, 17:14) was pushed before the counted run (51423143493, 19:48); committed rows and verdict byte-equal to the run's artifact; every non-screen check recomputed equal (24/24/0 scroll, 1/1/0 jumps, paints 25-28 as expected, one exact repaint); both mutants killed by their own checks; the screens show the image under the controls; Swift 166, Rust 248, build.rs 7 recounted.
B1: `lab/Cargo.lock` puts wgpu and 13 more crates at versions the root lock lacks (wgpu 30.0.2 against 30.0.1): the gate's dependency step fails on the merged tree, and the app measured was not built on the client's wgpu. Fixed in a scratch tree by 14 `cargo update --precise` (lock only); the run is to be repeated.
M1: checks 2 and 3 pass a scroll that moved nothing and a jump to the wrong slice (two verdict mutants survive). M2: the read-backs are deleted, so checks 4 and 5 cannot be recomputed. M3: the paint left unused is 352 lines, not 422. M4: "the painter stops while away" is claimed but never exercised. m1-m3, n1 in the findings.
Fixtures and limits: the artifact of one CI run (iPhone 16 simulators, iOS 18.6 and 26.2, dbts_a1); the simulator job was not rerun here (Linux container).
Appended: APP-TRIAL-PAINT-UNDER-PAGE-FIX and its review.
In plain words: the trial's result looks right from its own records, but the branch pins a slightly newer graphics library than the rest of the project, which the project's checks reject, and a few of its checks were looser than they claim. The fix pins the library, tightens the checks, keeps the evidence needed to recheck everything, and runs the trial once more.
