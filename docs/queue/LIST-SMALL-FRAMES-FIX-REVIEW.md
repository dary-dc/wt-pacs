state: done
started: 2027-01-02 12:31 UTC
heartbeat: 2027-01-02 12:35 UTC
by: 3jASeuvF
outputs: claude/work-ledger 2336484fd4 docs/queue/LIST-SMALL-FRAMES-FIX-REVIEW/, no PR

## Plan

Blind (by: 3jASeuvF wrote none of LIST-SMALL-FRAMES, its review or its fix). Decided by the brief: read only, no run, not merged.
1. Diff `LIST-SMALL-FRAMES/page.md` and `docs/queue/LIST-SMALL-FRAMES.md` from before the fix to its commits; each hunk mapped to m1–m6 or a nit; any other hunk is a finding.
2. Recompute every changed figure from the two trials' rows with an own script, `LIST-SMALL-FRAMES-FIX-REVIEW/recheck.py` → `recheck.txt` (not check.py's code).
3. `frame-store-owner.md` l. 75 on `claude/small-frames-fix` (PR 1118): its figures against the run it cites; the diff against `claude/release-v0` holds nothing else.
Ends "holds" or blocked for the owner, with findings in `LIST-SMALL-FRAMES-FIX-REVIEW/findings.md`.

## Resume

2027-01-02 12:34 UTC: findings + recheck pushed 2336484fd4 (holds). Next: ledger.py done.
2027-01-02 12:32 UTC: 12:38 UTC: plan pushed; page diff 77f529c162..c711663ee9 read (hunks map to m1-m5, nits, m6 note). Next: own recheck.py on the rows (44aaa7deb7, 382e57a91e), then PR 1118's doc line.
2027-01-02 12:31 UTC: claimed. Next: the brief.

## Result

Holds, no blocker, no minor, not merged. Blind review of LIST-SMALL-FRAMES-FIX: `page.md` 77f529c162 → c711663ee9, the row's Result 0b506a528f, PR 1118 (`claude/small-frames-fix` 7a45f1da11, draft into `claude/release-v0`).
m1–m6 and the nits are closed in the page's words; every hunk maps to one of them; nothing else changed.
Recomputed by this review's own `LIST-SMALL-FRAMES-FIX-REVIEW/recheck.py` → `recheck.txt` from the two trials' SMALL rows (44aaa7deb7, 382e57a91e, bbr-bound). Measured: the list's rest 4–13 ms, today's 7–11, r40 today 36 (T 37, TS 34; drops at the jump 14 of 30 against the list's 1 of 29). Measured against the model: today within 15 % (c55 +15). Derived: R × RTT ÷ 3 = 125 KB, 236 KB and 1.34 MB. Measured: r150 drops at the jump in 60 of 60 visits; end-of-visit C is 0.76, 0.60 and 0.55 MB. Today's frames ahead exceed C on r40, c725, c55 and f20, not on r150; c725 and c55 had no drop in any visit. The per-frame bound is 1.7–10.0 % over F ÷ R. The fix was right to decline the review's "within 3 %".
PR 1118's line matches its run: 24.9 and 5.9 s against 600 F ÷ R = 12.0 and 2.3. CI's deploy and parts checks are green; its product gate was still running when read.
Nits n1 and n2 need no fix row (wording only): 12.0 and 2.3 are derived, not measured, and c55's list time is 2.5–2.6; F and R are undefined in `frame-store-owner.md`. Also noted: `fit.py` counts resent copies among the frames ahead. This predates the fix and is outside its scope.
Fixtures: simulated links through the Python relay, headless Chromium, one container, trivially decoded frames, no phone; f230 and f140 not claimed.
For the owner: the small-images page's corrections are right and its conclusion stands (nothing to change for small images); merging PR 1118 is yours.
