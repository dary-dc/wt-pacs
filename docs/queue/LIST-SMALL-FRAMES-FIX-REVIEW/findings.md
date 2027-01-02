# LIST-SMALL-FRAMES-FIX-REVIEW: findings

Blind review (`queue-measure-2026-12-22.md` §Reviews) of LIST-SMALL-FRAMES-FIX, by a session that wrote none of
LIST-SMALL-FRAMES, its review or its fix, 2027-01-02. No run. Read: `LIST-SMALL-FRAMES/page.md` from `77f529c162` to
`c711663ee9`, the row's Result in `0b506a528f`, and `claude/small-frames-fix` `7a45f1da11` (draft PR 1118 into
`claude/release-v0`). Rows: `lab/want-message/rows/against-today.jsonl` at `44aaa7deb7` and `lists-only-against-today.jsonl`
at `382e57a91e`, SMALL, `bbr-bound` arms, VOID left out. This review's own [`recheck.py`](recheck.py) → [`recheck.txt`](recheck.txt),
written without reading the fix's `check.py`. Fixtures as the page's: simulated links through the Python relay, headless
Chromium, one container, trivially decoded frames, no phone; f230 and f140 not claimed.

**Verdict: holds.** m1–m6 and the nits are closed in the page's words; every changed figure recomputes from the rows;
nothing else changed. No blocker, no minor; two nits on PR 1118's wording (below), no fix row for them (§Rules: wording only).

## Each finding against the fix (recheck.txt)

* **m1** (§1, §2.4, §3's refutation): the list's rest 4–13 ms (f20 4, c725 6, c55 7, r40 13), today's 7–11 (c725 7, f20 8,
  c55 11), r40 today 36 (quartiles 31–46; T 37, TS 34); drops at the jump at r40 in 14 of today's 30 visits and 1 of the
  list's 29. Measured, reproduced with `fit.py`'s definition of frames ahead (every copy landed from `gesturesAt`; below).
  "without drops at the jump" is in §1, §2.4 and §3.
* **m2**: the model's T over the rows' T: c55 +15, r150 +11, f20 +11 (+12 on the table's rounded 3.3), r40 +9, c725 +7
  pooled and +11 on the table's 3.6. "within 15 %" holds (c55 is +15.3 unrounded).
* **m3**: R × RTT ÷ 3 = 125 KB (r150), 236 KB (c55), 1 342 KB (230 Mbit/s, 140 ms), derived; in §1, §4's §8.2 line and the Result.
* **m4**: r150 end-of-visit C, medians: D 0.76, L6 0.60, L2 0.55 MB against 621 KB; drops spanning 200 ms before the input
  to 599's landing in 60 of 60 r150 SMALL visits. §2.2 rests on the timed drops.
* **m5**: today's T frames ahead against its C: r40 56 (2.80 MB) vs 0.46; c725 47 (2.35) vs 1.03; c55 77 (3.85) vs 1.80;
  f20 50.5 (2.52) vs 0.85; r150 40 (2.00) vs 2.57, the one link where it does not exceed. r40 T slow (≥ 900 ms) 17 of 19, 5 of
  them without a drop at the jump; c725 and c55 had no drop in any SMALL visit (0 of 45, 0 of 26), so "no drop in any visit"
  holds. c725 T's jump: 189 ms pooled, 250 in the first trial (the page's 189–250). `far-jump-two-modes.md` cited and distinguished.
* **m6** (PR 1118): the lists-only trial's T, every frame: 24.93 s at r150, 5.90 at c55; L6/L2 12.49/12.53 and 2.56/2.54;
  600 F ÷ R = 12.00 and 2.33 s. The line's figures match its cited run. The diff against `claude/release-v0` is that line and
  one line in `docs/lines/client.md` (12 236 bytes, under 12 288). Draft, into `claude/release-v0`; CI's deploy and parts
  green, the product gate still running when read.
* **Nits**: `cfg.askDepth: 4`; L + F = 115.5 KB; L ÷ F + 1 at 5 KB = 14.1; c725 without the cubic arms: list 6, today 7 ms;
  "every `bbr-bound` C … (c725 T under cubic read 8.1 MB)"; §3's per-frame bound is the list's every-frame time ÷ 599:
  20.4–20.9 ms at 20 Mbit/s, 4.0–4.3 at 100–103, 1.7 to 10.0 % over F ÷ R. The fix declined the review's "within 3 %", which
  the rows refute (c55 +9 to +10 %), and said so: right.

## Nits (no fix row)

* **n1 · PR 1118's line labels the link's time as measured.** "*Timed* (measured): … 24.9 s against the link's 12.0 …, 5.9
  against 2.3 …; a want sent as one ordered list takes 12.5 and 2.5": 12.0 and 2.3 are 600 F ÷ R, derived; at c55 the
  list is 2.5–2.6 (L6 2.56), as the page's table has it.
* **n2 · F, R and RTT are not defined in `frame-store-owner.md`** (l. 77 is their only use there); "a frame's size F, the
  link's rate R" would do.

## Observed, not the fix's

`fit.py`'s frames ahead count every copy that landed (a frame resent counts twice); counting distinct frames moves the rest
up by 0–9 ms (r40 list 15, today 39.5, T 46). The byte count is the right one for "what was under way", but the page does
not say which it counts. Pre-existing, not in the fix's scope; left for the gathering row if wanted.

## For the owner, in plain words

The corrections to the small-images page are right. I recomputed each changed number from the raw logs with my own
script, and they match. Nothing the page concludes has changed: the design needs nothing for series of small images. The
one older client note that said the four-at-a-time asking was "never timed" now carries the time. On a far link it takes
about twice as long as the link needs to show every image. That note is in draft PR 1118, and merging it is your call. Two
small wording points in that note can wait for the next tidy-up.
