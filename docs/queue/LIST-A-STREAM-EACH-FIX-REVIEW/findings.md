# LIST-A-STREAM-EACH-FIX, reviewed blind

2027-01-01, LIST-A-STREAM-EACH-FIX-REVIEW (session `UzvwgY7L`; the work is `ZevbRWhG`'s, none of it mine). Read:
`claude/list-a-stream-each` at `931ae8f70d` (PR 1112, draft, into `claude/ordered-list`) from `894981acb1`, its rows
`lab/want-message/rows/stream-each-fresh.jsonl` (96), the ledger's `docs/queue/LIST-A-STREAM-EACH/page.md` at
`39237e2f7a`, against the brief and `LIST-A-STREAM-EACH-REVIEW/findings.md`. Counted by [`tail.py`](tail.py), my own,
written without `fresh_tail.py`, `stream_each.py` or `recount.py` (output: [`tail.txt`](tail.txt)). Labels: **read**,
**derived**, **rerun**.

**Ends: holds.** No blocker; three minors, none needing a fix row.

## The brief's checks

1. **The section pushed before its rows: yes** (**read**). The pre-registration is `0e2ad6c1fb` (branch, 23:41:59 UTC)
   and `e363114155` (ledger page, 23:42:02); the first row's visit is 23:43:54, first pushed at `0117d9e071` (23:54).
   The rows are what it says (**read**): rounds 300–323, FLICK c725, loss up alone iid 1 % and 3 %, arms D and DS only,
   each (round, loss) its two arms under one seed, no seed shared with the first run, the two losses alternating which
   runs first and the arms with them, 96 visits, none void. The relay's up loss 1.01 % and 3.12 %, none down.
2. **The tail recomputed from the new rows** (**derived**, my reading: the stop's wait is the last `steps`; the stop's
   list is the last `want` in `up`, held when its first `listsRead` at or after the write, less 13 ms, exceeds 30 ms;
   a frame late over 502 ms, as pre-registered; one-sided Fisher exact):

   | loss | a frame late L / S | held L / S (holds, ms) | stop p50 / p90 / max L | S |
   | --- | --- | --- | --- | --- |
   | 1 % (24) | 0 / 0 | 1 (110) / 1 (111) | 423 / 427 / 432 | 422 / 424 / 430 |
   | 3 % (24) | 1 (590) / 0 | 4 (59, 65, 94, 123) / 2 (73, 102) | 423 / 431 / 590 | 421 / 435 / 440 |
   | both (48) | 1 / 0, p 0.50 | 5 / 3, p 0.36 | | |

   Every count and hold is the page's; the p50s differ by 1 ms at 1 % (which of two middle rows is taken). Pooled with the
   first run's 27 own-seed lossy c725 flicks (seeded rows of `stream-each.jsonl`): held 11/75 against 3/75 (p 0.023), a
   frame late 3/75 against 0/75 (p 0.12), as the page says. **Refuted as pre-registered: holds.** Further (**derived**,
   not on the page): 1 of 48 is itself unlikely under the predicted rate (binomial P(≤ 1 | 10 %) = 0.04, | 15 %) = 0.004),
   so the run speaks against the prediction, not only for lack of power.
3. **The pin** (**rerun**): `build.sh`, then the gate's step `sha256sum -c manifest.sha256`: "session.js rebuilt to its
   pin", the tree unchanged. **The newest-only open** (**rerun**): `test/run.mjs` all pass (`uni:3`); tsc
   (`tsconfig.check.json`) clean. **Mutant**, mine: the take-before-open restored (`const list` before the await, cleared
   only if unchanged) fails `aSlowOpenIsNeverOvertaken` with `uni:1,uni:3`. The code is the simpler form: one conditional
   fewer, and WIRE.md's "only the newest is sent" now holds.
4. **Corrections in place** (**rerun** from the rows): TWO's L read 108, 131, 136 ms after its own write (held 88–116);
   r40 0 % L n 4, stops 1517/1518/1521/1718; both in the evidence page and `page.md`, marked *corrected*, the old figures
   kept. The verdict is restated with each figure's run named; the withdrawn outcome and proposal are kept and marked,
   and the owner paragraph gains a dated correction, as `docs/adr/disk-access.md` §2 does.
5. **Nothing outside the brief** (**read**, `git diff 894981acb1..931ae8f70d`): `session.ts`, its test, `dist/session.js`,
   the manifest, the evidence page, `stream-each.sh` (block 4, an `ARMS` override), `fresh_tail.py`, the rows, the line
   doc. No earlier figure of this arm in `docs/app`, `docs/native` or `docs/client` (grep).

**Gate:** on `claude/list-a-stream-each` merged `--no-ff` onto `claude/ordered-list` in a scratch tree, `gate.sh --quick
--no-browser --brief` stops at its prerequisites (`client/transport/wasm/pkg` not built here; building needs tools this
container lacks): [`gate.log`](gate.log). Run by hand on that tree instead: the pin, the page's tests, tsc, the comment
budget ("ok"), the line-doc size (12 286 bytes). CI did not run (the PR is not into `claude/release-v0`).

## Minors

* **m1** The seed is by round, link and cell, so a round's 1 % and 3 % visits share one random sequence at two rates; the
  pre-registration says "every round its own relay seed", and the pooled 48-a-arm test counts them as independent. The
  page states it in its scope line. It could only inflate a difference; the result is a refutation, so the verdict stands.
* **m2** `docs/lines/transport.md` is 12 286 of its 12 288 bytes on the merged tree: the next entry must trim first.
* **m3** `docs/WIRE.md` §A stream for each list still reads as built to study without saying it was not proposed; the
  evidence pointer carries it. Wording only.

## For the owner, in plain words

The fix did what the review asked, in the right order: it wrote down what it expected and how it would be judged before
the first run, then ran 96 fresh visits. I counted them again with my own script and got the same numbers. With a new
pattern of lost packets every time, the last picture of a flick came one frame late once in 48 with one lane and never
with a lane each. That is what chance gives, and it is well below the one in eight expected, so the expectation itself
is now unlikely. A lost list still makes the next one wait on one lane, but a reader would not see it on these links.
The page's code change (only the newest list is sent) is simpler than before and is checked by a test that fails on the
old code. The one ordered stream stays; nothing is for you to decide.
