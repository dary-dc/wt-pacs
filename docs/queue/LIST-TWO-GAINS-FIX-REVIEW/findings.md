# LIST-TWO-GAINS-FIX-REVIEW: findings

Blind (this session wrote none of the work). Reviewed `claude/list-two-gains` `51e380da1..6b5bc3e41` (PR 1100, draft into
`claude/list-finish-or-cancel`) and the ledger copy `docs/queue/LIST-TWO-GAINS/page.md`, by
`docs/queue-measure-2026-12-22.md` §Reviews and the brief, against `docs/queue/LIST-TWO-GAINS-REVIEW/findings.md`.
2026-12-30. **Verdict: holds.** No blocker; three minors, none a fix row (wording only, §Rules of that file).

## Scope

Six files changed: the three evidence pages (`list-two-gains.md`, `list-losses-traced.md`, `list-finish-or-cancel.md`),
`docs/lines/transport.md` (one line), and two new row files `arms-rerun.jsonl`, `finish-rerun.jsonl`. No code, no model
change (`model.mjs`, `run.mjs` identical to `51e380da1`). The ledger copy equals the branch's page but for its two-line
header naming `6b5bc3e41`.

## Each finding, by its *Fix* words (recomputed here from the committed rows, **read**)

* **B1 closed.** r150 OPEN-SCROLL: T 3 524, list+4 4 022 (+498; 498/860 = 0.58 frame). list+4 lands 0, 1, 2, 3, 7 at
  1 572–4 969 and 8 at 5 827; 0, 1, 2 written at 75, 7 at 1 788, the step to 8 at 1 805. T lands 1, 2, 3, 4 at
  1 925–4 471 and 8 at 5 329; the fill's 0, 1, 2 at 17 053–18 747. r40: 0–4 ahead of 8 in both, list+4 258 ms faster
  (3 672 − 3 414). S 1 479 there, 2 045 under T ("2 s"). Corrected in §4, §4's predictions, §7, the owner's prose and the
  proposed `LIST-DESIGN` §5 line; "together" stands, said.
* **m1 closed.** At the tip `run.mjs` with the two named commands gives `arms-rerun.jsonl` and `finish-rerun.jsonl`
  byte for byte. Against `arms.jsonl` / `finish-rows.jsonl` the only moves: T SMALL twice 0 → 115 and 110 (1.192, 1.183)
  at r40, r150; S+deep FLICK 4 976 → 4 097, 5 086 → 3 334; S+deep+cancel cancels 8 → 7, 15 → 14, 6 → 4 (no page gives
  them; the page's "17 cancels" is r150 TURN-CLOCK S+cancel, unmoved). L and S still none twice. `list-losses-traced.md`
  §2 and §5 corrected in place with strike-through and date, §3's sentence corrected, `list-finish-or-cancel.md`'s
  footnote names the rows and the command.
* **m2 closed.** Scope names 2 MB as under one `dbts_b1` frame and what the model does then (`room`); BURST 217 against
  c725q's 160 given (`send-window-S.txt`); FLICK 400/401, JUMPS 337/337.
* **m3 closed.** "79 to 444" and "19 to 119" labelled as unrowed intermediate runs; §5's judgment named, 10 to 105 with
  `again`'s 10 (`acked.txt`: every arm 10 at no lag, S+acked 105 at seen 50).
* **m4 closed.** Frame 0: T+shallow r40 16 449, r150 17 053, T r150 17 053; list+4 and S 968 and 1 572; first asks written
  at 848, 1 410 (T+shallow), 919 (T r150), 1 130 (T r40, after 0 at 968); the reader leaves 0 at 300 ms (1 805 − 7 × 215).
  Source read here at `6b5bc3e41`: `planner.rs` `next` takes the fill only with no ask in hand and drops it on an ask;
  `link.rs` `take_ask_priority` ranks every ask above every fill (`fill_priority` ≤ 0, its test at 413–417). Stands.

## Minors (wording; no fix row)

* **mn1.** 2 MB also moves c725 SMALL, S 625 → 159 (c725q 85; `send-window-S.txt`), which the scope and the proposed §4
  line leave out; they give FLICK, JUMPS and BURST only.
* **mn2.** "an ask ends the fill" holds but beside an exact file (`planner.rs` `keeps_the_fill`); not the case the cell runs.
* **mn3.** `docs/lines/transport.md` is 12 285 of 12 288 bytes: the next entry needs a trim first.

## Checks

Gate: stops at its prerequisites here (no `transport_wasm_bg.wasm`, no wasm-pack), as for the fix. By hand at `6b5bc3e41`:
comment budget ok; `check_links` 6 unresolved (the parent's 6); no personal path; line docs within 12 288; merged
`--no-ff` in a scratch tree onto `claude/list-finish-or-cancel` with no conflict, the same results. CI did not run (no check
on `6b5bc3e41`: the PR's base is not `claude/release-v0`).

Fixtures and limits are the page's: the model only, one visit a cell, `dbts_b1` padded 2.08–2.20 MB and 600 frames of
50 kB, r40/r150/c725/c725q stand-ins; no reader's time. This review shows the pages say what the rows and the source say,
not that the model is right.
