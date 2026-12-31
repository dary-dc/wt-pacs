# LIST-IN-THEORY-FIX-REVIEW: findings

Blind review of LIST-IN-THEORY-FIX (`773264df0f`, `7c3607cbb1`, `8c24fcf0ae` on `claude/work-ledger`; by another
session) against its brief (`docs/queue-list-2026-12-30.md` §LIST-IN-THEORY-FIX), the findings it closes
(`LIST-IN-THEORY-REVIEW/findings.md`) and §Reviews (`docs/queue-measure-2026-12-22.md`). Reading and arithmetic only;
ORDERED-LIST-TRIAL's rows and the model pages were not opened.

**Verdict: holds.** B1, B2 and m1 to m5 are closed; nothing outside them changed. One minor the fix introduced (M1:
"as fast as today on every link" at W = 10 MB forgets the page's own L ÷ t_r ceiling) and one loose summary (n1); neither
moves a decision. No fix row (the brief ends "holds" or blocked); M1's corrected text is below for whoever writes
proposed line 3 into the spec.

## What was checked, and holds

* **Diff `6a5aebf4a0..8c24fcf0ae` of `docs/queue/LIST-IN-THEORY/`.** Every hunk of `page.md` is marked *(fix, B1)* to
  *(fix, m5)* or is the header note, §3's "rerun 12-31" and §8 (the arithmetic the brief asks for). `regions.py`: m1
  (`rate_today` uses W_t − F), m2 (`jump_during_fill` caps both queues' W at D·F, D = 15 an input), `w_table` (B2), the
  docstring's dated note. Nothing else.
* **`regions.py` rerun** (Python 3, `-I`): output identical to `regions.txt`, byte for byte. Two mutants: m1 reverted
  (`rate_today` back to W_t) changes 33 lines; m2 reverted (no D·F cap) changes 15. So `regions.txt` carries both fixes.
* **B1, closed.** §7 now says "Not by the spec's own test", quotes spec §9 verbatim (checked against `LIST-DESIGN/page.md`
  line 144), names the loss (F/2 + L) ÷ R on the jump from rest on every link (P2 +0.43 s), says the finish rule was
  costed against "today, up to 10 MB written ahead" (spec §4's table, checked) which A9 corrects, declines to weigh the
  two gestures, keeps the gains with their scope, and puts (a) accept and amend §9 (proposed line 4) or (b) let the newest
  list's first frame pass to the owner, naming spec §4's cancel and pause with no figure of theirs. The owner's
  explanation follows.
* **B2, closed.** §4 states the bound (a session commits the server to no more than today, §2.7) and derives W = 10 MB
  from it; §7, P5 and proposed line 3 follow. Recomputed: 351 Mbit/s at 200 ms ((10⁷ − 131 072) × 8 ÷ 0.225), 144 at
  4 MiB, 14.0 / 8.2 / 6.1 GB against 18 GB, the fill 0.88 / 1.86 / 3.63 s against today's 0.88 to 1.04 s.
* **m1, closed** in §2, §2.5, §4, `regions.py`: 284 to 356 Mbit/s; §3's W-bound loss now at most +0.27 s (2 MB,
  recomputed 0.285 → 0.552 s), 5 MB +54 ms, a tie.
* **m2, closed** in §2.6 to §2.8, §3's Cubic jump-from-rest row and A6: min(W, D·F), 750 KB and 3 MB, 667 KB where W_t binds
  first; 50 KB ties on every link in that grid (checked: every cell `=`).
* **m3** (3.3 s "where the network holds 2 MB", 0.725 s at c725), **m4** (the two patches named; 66 ms = 105 − 39 ms,
  recomputed) and **m5** (§6 names the four post-reading edits; §2 says the half is the part not yet handed to quinn),
  closed as written.
* **§8's arithmetic**: every line recomputed; all correct.

## Minors

* **M1. "As fast as today on every link" at W = 10 MB forgets L ÷ t_r.** §2.5 gives the list a second ceiling,
  L ÷ t_r = 524 Mbit/s at t_r = 1 ms (assumed), and `regions.py` `rate_list` applies it; the spec itself says "At 300 Mbit/s
  the next frame must be read ahead, or L be about 250 KB" (§5, quoted). At 2 MiB W bound first, so it never showed; at
  10 MB it binds wherever m + a < 150 ms. Derived with the page's own functions, opening fill of 15 × 2 MB at 1 000 Mbit/s:
  today 0.25 / 0.26 / 0.33 s at m = 10 / 20 / 50 ms, the list at 10 MB 0.47 / 0.48 / 0.51 s (524 against 853 to 1 000
  Mbit/s); a tie at 100 ms, the list ahead at 200 ms. So §4 ("at or above today's … on every link"; "removes §7's loss (b)
  up to today's own ceiling"), §7 ("keeps every link full that today's fill keeps full"), proposed line 3 and the owner's
  explanation ("as fast as today on every link") overstate. (The "at or above" also fails, by under 1 %, for frames under
  128 KiB.) W = 10 MB still stands: a larger W costs no time under the short-queue controller; the ceiling past 524 Mbit/s
  is L's and t_r's (spec §5), not W's. *Corrected proposed line 3*: "…bounded by today's memory, 10 MB, quinn's default,
  it keeps full every link today's fill keeps full up to L ÷ t_r (524 Mbit/s at L = 64 KiB, t_r = 1 ms, assumed); past
  that, L or a read ahead decides (§5)…".
* **n1. §3's Cubic jump-from-rest row summarises loosely.** Its wins omit 500 KB and 1 MB at 1 000 Mbit/s, 10 to 20 ms
  (`+` in `regions.txt`), and its ties omit 200 KB at 500 to 1 000 Mbit/s, short m; the cells are right, the prose
  is not complete. Wording only.

## For the owner, in plain words

The fix does what the review asked. The page now tells you plainly that, by the theory, the list as designed fails your
own test on one gesture (a jump while the screen is still filling costs about half a picture, 0.43 s for a 2 MB picture
on 20 Mbit/s) and leaves the choice to you: accept that and write it into the test, or let the newest wish overtake the
picture being sent. It also now picks today's 10 MB for the limit on bytes in flight, for a reason it states: it costs no
more memory than today. I redid every number and reran its script; they are right. One sentence goes too far: "as fast as
today on every link". On a gigabit link with a short round trip, the list's other limit (64 KB written ahead, refilled
every millisecond) caps it near 524 Mbit/s, so filling the screen there takes about 0.48 s against today's 0.26 s. That
does not change the choice of 10 MB, and the spec already says this case needs reading ahead or a larger L.
