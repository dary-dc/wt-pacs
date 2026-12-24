# WANT-MESSAGE-TRIAL-FIX-REVIEW: findings (2026-12-24, blind)

Read: `claude/want-message-trial` from `35fa2d651` (the parent review's tip) to `06a6d5dcc` (PR 812), page
`docs/transport/evidence/want-on-the-wire.md` §Addendum and the corrected verdicts, the rows `lab/want-message/rows/best.jsonl`
(64), `calibration.jsonl` (9), `best-cut.jsonl` (6), the client diff and its tests, against the brief, its plan,
`docs/queue/WANT-MESSAGE-TRIAL-REVIEW/findings.md` and §Reviews of `docs/queue-measure-2026-12-22.md`.

## What holds

* **Addendum before its runs.** Pre-registered at `788041104` (commit 06:27:41 UTC); the r150 window amended at `5eb6b7e7e`
  (06:55:06) and the rig set to it at `6a8288600` (06:55:14); the first counted row is stamped 06:55:22, the last 08:44:42.
  The nine calibration and smoke visits (06:32–06:53) are A, C and A+ only: no C+ visit was seen before the window was
  chosen, and the window moved against C+ (its own amended prediction: x up to about 1.90 on r150).
* **The rows are what the page says.** 64 rows, 2 links × 2 cells × 4 arms × 4 rounds; none VOID, none without the
  server's tally; A and C at quinn's window (`sendWindow: null`), A+ and C+ at 162 500 B on r40 and 1 750 000 B on r150;
  the four arms in `lab/order.mjs`'s order in every link and cell. The cut start's round 1 (6 rows, set aside) ran in the
  same order as its rerun and its waits sit within the counted ones (C+ r40 RETURN 12 810 against 12 811): nothing chosen.
* **Recomputed.** `summary.py` on `best.jsonl` reproduces every median, x, range, step-over-3 s count and ratio in the
  addendum's table; an independent reading of the rows (x = bytes written ÷ (written − written twice)) gives the same
  medians and C+'s 3 frames written twice (r150: RETURN 0,0,0,1; SCROLL 1,1,0,0). `summary.py`'s diff adds a column and
  ratios and leaves x as it was.
* **The verdict by the brief's rule.** C+'s x median 1.000 (r40 both, r150 RETURN) and 1.010 (r150 SCROLL), every cell
  within §7's 1.05 / 1.17: "C lost to its build" follows. A+/A 0.990–1.057 on three cells, 1.145 on r150 SCROLL; C+/A+
  1.000–1.050; no step over 3 s in C+ or A+.
* **B1 closed** (both changes built, the lever named and argued before the run, A+ run so C+ is not credited for the
  lever). **M1 closed**: the page says what the rows show (66 of 640 steps over 3 s, 9.4–13.1 MB written twice a burst)
  and names the two candidate causes unseparated; the addendum says its two changes ran together. m1–m3 closed
  (the rows' path in the command; `ranges` tested; the planner's tests counted by build, 21 `#[test]` at `8d8f81d40`).
* **Code.** Client only (`downloader.js` one line changed and `ranges`' direction check removed; `frame-session.ts` +5,
  rebuilt to its pin); no server change; `wantOnWire: "lessArriving"` only, C unchanged. The removed check is dead for
  distinct frames (a run of two or more has its other neighbour inside it). Tests pass (ts 9/9 checks, downloader,
  consumer, type-check, comment budget). Mutants redone: the filter dropped (fails "left out"), `ranges` without `abs`
  (fails "as ranges"), `arriving.add` dropped (2 fail), `arriving.delete` dropped (1 fails), the arriving kept-owed line
  dropped (1 fails); the filter on for any `wantOnWire` survives, as the row said. Line doc 12 282 B on a scratch merge
  onto `claude/release-v0`.

## Minors (doc wording; for the row that gathers minors, no fix row)

* **m1. The corrected verdict names the wrong outcome.** The page's line 150: "**the first outcome, and C lost to its
  build**". The decision table's first outcome needs the lines within the margins on both sides; the client adds 46
  (50 at its best) against at most 37, which is the third ("Lines over the margins on either side"), as the same
  paragraph and the count say. Say: the count's outcome stands (the third, on the client's lines added); on the wire, at
  its best, §7's bound holds.
* **m2. The plain words understate C+'s cost against what ships.** "slowed the slower link's scroll by about a seventh
  for both" (line 273) and "costs r150's scroll 14 %" are A+ against A (1.145). C+ against A, today's shipped messages, is
  32 202 / 26 792 = 1.20, a fifth; C+ against A+ is 1.05. Line 163 says it right ("as fast as today's messages under the
  same server setting"); the closing plain words should say a fifth for C+.
* **m3. "C+ ties A+ on every measure"** (line 266): not messages up on RETURN, 27 against 20 (the table's own column).
* **m4. The amendment's time.** "Amended 2026-12-24 07:55 UTC" (line 189): its commit is 06:55:06 and the first counted
  row 06:55:22; read literally, the stamp puts the amendment an hour after the counted run began. The smoke it cites was
  A, C and A+ (no C+), not "one each".
* **m5. `arriving` is filled in every session, not the lab key's only.** Its comment says "Lab only"; `onHead` adds and
  `takeWaiter` deletes on every default session. On the default read (no `readMin`: `fillTo` lets a rejected
  `reader.read()` throw), a stream reset after a head ends in `pumpFramedStream`'s bare `catch` and leaves that index in
  the set (no `failWaiter` on that path; the BYOB read returns a truncation instead), and under `"lessArriving"` it is then never named in a want again in that
  session: not reachable in the rows (no loss), and behind the key. Behaviour of the default is unchanged; the comment
  should say the set is kept always and read under the key.

## Note

* One run of `downloader.test.mjs` of 19 failed one check under load (the failing check's name was cut from the log);
  18 reruns, 9 under parallel load, passed. Not attributed to this diff; noted in the gate log.

The gate stops at its prerequisites in this container (no WASM build tool; nothing installed); the diff's steps were run
by hand (`gate.log` here).

No blocker and no major: no fix rows. Not merged, as the brief says.
