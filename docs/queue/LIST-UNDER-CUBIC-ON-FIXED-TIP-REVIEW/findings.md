# LIST-UNDER-CUBIC-ON-FIXED-TIP-REVIEW: findings (2026-12-27)

Blind (§Reviews): this session wrote none of LIST-UNDER-CUBIC, its fix or the rerun. Read: `claude/list-under-cubic`
`2d03f483b` (PR 1041, draft into `claude/list-in-the-product`), `docs/design/evidence/list-under-cubic.md` §1–§3 at
`cc1a4388d` and §5, rows `lab/want-message/rows/fixed-tip-{small,opening,gestures}.jsonl`. Nothing was run on a link;
no arm was rebuilt (the container here has no relay rig): what is checked is the record.

## What holds

* **Order.** §5 was committed at `623cb4e3b` 00:55:12 and pushed 00:55:14 UTC (the repository's activity log); the
  first counted row's `t` is 00:58:18. **Read.**
* **The build.** §5 names `25ae007c3`; it holds `claude/list-in-the-product` `13df05f20` and the rank fix `24bef4c60`
  (`git merge-base --is-ancestor`). From `25ae007c3` to the tip nothing under `server/` or `client/` changed (only the
  rows, `under_cubic.py` and its test), so the tip builds the same arms. The rows record each arm's switch as §1
  writes it: T `cubic-restart`, no bound, no `list`; B `boundAsks: true`; L `&list=1`; T-bbr, B-bbr `bbr` (1 012 rows).
* **Nothing of the protocol rewritten.** `git diff 623cb4e3b 2d03f483b` on the page is one hunk, additions only, after
  §5's header.
* **Every number recomputed** from the rows by this session's own script (not `under_cubic.py`): every median, range,
  ratio, VOID count and first picture of §5's four tables agrees; 0 errors, 0 missed steps, every row `dials` 1; every
  L row listed, no other did. Tests 1, 2, 5 pass as written; test 3 fails at TURN-CLOCK on all three links (B 4.5 or 5
  against T 4 or 4.5 ms; every B and T visit there is 4 or 5 ms); test 4 fails at r40 and r150 on TURN-CLOCK (1 608 and
  1 302 ms against 4) and at c725 on FLICK (934 against 762 ms) and on SMALL's bytes (L 1.072, every visit: 643–644
  frames arrived for 600 landed, `owed` 0). The verdict **by link only**, off on every link run, follows from the tests.
* **`ef28a40eb`** (the counting change, made at 15:32 with set 4 running). Its claim reruns: the test passes; two
  mutants fail it (every `landed` entry counted again: "an unanswered ask counted as a frame handed twice"; the bytes
  needed over every `landed` entry: "TURN-CLOCK's bytes not over its frames landed"). The change is marked on the page
  as made after the rows were read, and the one gesture claim resting on it is labelled derived.

## Blocker

**B1. A held-frame tie at c725 is scored as a refuted prediction and told to the owner as "13 to 25 % slower".** §3 test
4 predicted that at c725 RUN, FLICK and JUMPS "tie (ratio 0.9–1.1) and so fail the 0.90 bar there: a tie on held
frames". RUN at c725 is L 5 (5–5) against T 4 (4–5) ms: a held frame, one millisecond at the rows' whole-millisecond
resolution, which is that predicted tie failing the bar. §5 test 4 instead reads "at c725 the list is 13–25 % slower,
not tied" and the owner's paragraph "on the fast cellular test link ... the list is 13 to 25 % slower than today". The
range runs from BURST 1.132 (not a test-4 cell) to RUN 1.250 (1 ms) and its middle is JUMPS 1.193, which §5 itself does
not claim (3 of 6 L visits VOID). What the rows support at c725 (**measured**): FLICK 934 against 762 ms (+172, the one
test-4 stop there that is not a held frame), BURST 319 against 282 ms (+37), held frames (NORMAL, RUN, TURN-CLOCK)
within 1 ms, and SMALL's bytes 1.072. The verdict does not move (FLICK and the bytes fail test 4 at c725 by themselves).

## Minor

* **m1.** §5 says set 2 was "600 visits" and the row's Result "600 opening"; the rows are 580, as §2 writes the set
  (r40 rounds 0–19 at five arms, 20–59 at three: 220; r150 180; c725 180).
* **m2.** No row carries the build's commit; that set 4's resume ran "on a build from the same commit" is the page's
  word only. A stamp per row (the server's `--version` or the commit) would make it checkable. Not owed for this verdict.
* **m3.** Test 3 has no millisecond floor where test 4 has 17 ms; applied by its letter, as the page says. Whether half
  a millisecond on a held frame should fail step 1 is the owner's, as the rerun's Result names.

## Ends

Fix rows: LIST-UNDER-CUBIC-ON-FIXED-TIP-FIX (B1, m1) and its review, appended to `docs/queue-measure-2026-12-22.md`.
Not ready to merge until they pass. Nothing merged.

**For the owner, in plain words.** The rerun was done as it was written down beforehand, on the right server code, and
every number on its page comes out the same when worked out again from the raw records. Its conclusion stands: the
ordered list stays off. One sentence needs correcting before the page is accepted: it says that on the fast cellular test
link the list is 13 to 25 % slower than today. That is true of one real wait there (a quick scroll, 934 against
762 thousandths of a second), but the 25 % is a one-thousandth-of-a-second difference on an image already on screen,
which the page had predicted in advance as a tie. The page should give the real waits, not the percentages.
