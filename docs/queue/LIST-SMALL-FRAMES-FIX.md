state: done
started: 2027-01-02 12:23 UTC
heartbeat: 2027-01-02 12:27 UTC
by: V3Vn3tLn
outputs: ledger c711663ee9, 0b506a528f; claude/small-frames-fix 7a45f1da11, draft PR 1118

## Resume

2027-01-02 12:26 UTC: page.md corrected in place c711663ee9 (m1-m5, nits, dated note). Next: frame-store-owner.md l.75 on claude/small-frames-fix from origin/claude/release-v0, gate --quick, draft PR into claude/release-v0; then Result.
2027-01-02 12:25 UTC: check.py/check.txt pushed (figures recomputed; review's 'within 3 %' is 2-10 % in the rows). Next: page.md edits m1-m6+nits, then frame-store-owner.md l.75 on claude/small-frames-fix from claude/release-v0, draft PR.
2027-01-02 12:25 UTC: check.py/check.txt pushed (figures recomputed; review's 'within 3 %' is 2-10 % in the rows). Next: page.md edits m1-m6+nits, then frame-store-owner.md l.75 on claude/small-frames-fix from claude/release-v0, draft PR.
2027-01-02 12:23 UTC: claimed. Next: the brief.

## Result

Done, no run. m1–m6 and the nits of `LIST-SMALL-FRAMES-REVIEW/findings.md` are closed. `LIST-SMALL-FRAMES/page.md` is corrected in place with a dated note that points to `77f529c162` for the old wording (`c711663ee9`), and its row's Result is corrected the same way (`0b506a528f`). Rows, model and verdict are unchanged.
Each changed figure is recomputed from the two trials' rows (`44aaa7deb7`, `382e57a91e`, bbr-bound arms) in `LIST-SMALL-FRAMES-FIX/check.py` → `check.txt`, and the review's `review.py` reruns byte for byte. Figures (measured): rest list 4–13 ms, today 7–11 with r40 at 36; today within 15 % of the model. Derived: F < R × RTT ÷ 3, which is 125 KB, 236 KB and 1.34 MB. Measured: r150 drops at the jump in 60 of 60 visits; end-of-visit C is 0.76, 0.60 and 0.55 MB. Today's frames ahead exceed C on r40, c725, c55 and f20; 5 of r40's 17 slow T visits had no drop at the jump. L + F = 115.5 KB; 14 frames at 5 KB.
One nit's proposed wording was not taken. The review's "within 3 % of 600 F ÷ R" is 2 to 10 % in the rows (c55 +9 to +10 %), so the page says that instead: 20.4–20.9 ms a frame at 20 Mbit/s and 4.0–4.3 at 103.
m6: `docs/client/evidence/frame-store-owner.md`'s askDepth line is timed in place (24.9 against 12.0 s at 20 Mbit/s and 150 ms; 5.9 against 2.3 at 103 Mbit/s and 55 ms), with its rows, commit and fixtures. It is on `claude/small-frames-fix` `7a45f1da11` from `claude/release-v0`, draft PR 1118, with one line in `docs/lines/client.md`.
Gate: `--quick` stops at prerequisites here, because the WASM client isn't built (log in `LIST-SMALL-FRAMES-FIX/gate.log`). The docs steps were run by hand: the link check finds the same 3 unresolved links as the base, in files this change doesn't touch; the line doc is under 12 288 bytes; no personal path. CI runs on the PR.
Fixtures: simulated links through the Python relay, headless Chromium, one container, trivially decoded frames, no phone; f230 and f140 are not claimed.
For the owner: the small-images page now says exactly what its data shows. Nothing it concludes changed: the design needs nothing for small images. The old client note that called the four-at-a-time asking "not timed" now carries the time: it takes twice the link's time on a far server. Merging PR 1118 is yours.
