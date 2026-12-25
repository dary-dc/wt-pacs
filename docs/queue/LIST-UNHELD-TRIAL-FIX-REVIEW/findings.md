# LIST-UNHELD-TRIAL-FIX-REVIEW: findings (2026-12-25, blind)

Reviewed: `claude/list-unheld-trial` at `a209e6339` (draft PR 856 into `claude/messages-by-metrics`) against the fix row's brief,
§Reviews and `docs/queue/LIST-UNHELD-TRIAL-REVIEW/findings.md` (B1, m1). Diff `ce02abf54..a209e6339`. The reviewer wrote none of the work.

## Checked, and what held

* **B1's test (measured).** `client/transport/ts/build.sh` then `node test/run.mjs`: all tests pass, the new
  `aFrameLeftOutBeforeItsHeadIsDroppedWhenItLands` included. Mutants redone: `deliver`'s `if (fill && owed)` as `if (fill)`
  fails it; a second, the reviewer's own (`want` keeping every frame of the last want's `pending`, not only those `arriving`),
  fails it too. The test shows the drop B1 read in the code.
* **The page says what it found instead (measured, the rows).** `twice.py` on `rows/unheld.jsonl` reproduces the page: 18 frames
  written twice (r40 BURST frames 18, 23, 28 in all 4 visits; r150 1, 1, 3, 1 a visit), each handed on once, its last byte
  before the second write; gaps 1.29–2.65 s on r40, 0.75–3.57 s on r150 and one 0.07 s (r150 round 2, frame 16). An
  independent pass over `asks` and `landed` (not `twice.py`) gives the same counts; the 4–5 frames a visit written and never
  handed on are the tail past the last step (32 onward), not drops. So `deliver`'s drop is not what doubled these frames,
  as the page now says.
* **The derived numbers (recomputed).** r40 BURST sum 13 512 ms / A\*'s 11 644 = 1.16, over the 1.1 bar (12 808); slowest 4 389
  against 1.1 × A\*+'s 4 025 = 4 428; r150 BURST 14 794 > 13 789 and 4 771 > 3 408. `summary.py` prints the table's medians.
  The derivation takes a copy off only the steps whose last frame was written after it, which holds while earlier frames go
  first: fills get falling priorities in `link.rs` `Media::send` (read; theory for the link).
* **m1 (measured).** `cargo test --features lab-levers` in `server/`: 210 + 8 + 1 + 5 pass. The stopped branch's `open.end`
  removed in `link.rs` fails `with_want_skips_open_a_stopped_frame_named_again_is_written_again` (panics at its 10 s bound);
  the test passed 5 of 5 reruns on the unmutated code.
* **Nothing outside the findings (read).** Product code unchanged: two tests, `lab/want-message/twice.py` and its README line,
  the page's §3, §4 and owner's paragraph corrected in place with the old wording named, the one line each in
  `protocol-metrics.md` and `docs/lines/transport.md`. `scripts/comment_budget.sh` ok. A scratch merge onto
  `claude/messages-by-metrics` is clean and every line doc is within 12 288 bytes.

## Minor (no fix row; for the minors row)

* **m1 · "named at the burst's first want" (read, the rows).** Frames 23 and 28 were named at 16.8 and 17.5 s, by the burst's
  second to fourth wants (steps at 16.4–18.0 s), not its first. The point stands: each copy handed on was named, and landed,
  before the second write.
* **m2 · the bar on the slowest step.** "4 390 ms against 1.1 × A\*+'s 4 025" reads as a comparison with 4 025; the bar is 4 428,
  which 4 390 is under by 38 ms. Stating 4 428 would say why the page calls it unsettled.
* **m3 · A\* also writes past one (measured).** `summary.py`: A\*'s x on r40 BURST is 1.063–1.070, the page notes it (§3); the
  page that re-asks frames it holds may be the same downloader under both arms. Not separated; does not touch the verdict.

## Verdict

B1 and m1 closed; no blocker; nothing else changed. The gate stops at its prerequisites in this container (no WASM pkg, no
wasm-pack); its client, server and comment-budget steps were run by hand above. CI did not run.
**Ready to merge: `claude/list-unheld-trial`, `a209e6339`** (into `claude/messages-by-metrics`; not merged, by the row).
