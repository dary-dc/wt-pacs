# LIST-OPENING-REDIALS-CAUSE-REVIEW: findings (2026-12-26)

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of `claude/list-opening-redials` `aedff3378..e427eb683`
(PR 1038 into `claude/list-bounded`), against LIST-OPENING-REDIALS-CAUSE's brief and its Resume's plan. The reviewer wrote
none of the work.

## Checked

* **Pre-registered before the first counted row.** `ee72bcbd3` (§1–§3, the repair, predictions) committed 19:01:09 UTC; the
  first counted visit of `rows/redial-fix.jsonl` began 19:01:19 (`run.mjs` sets `t` before `await visit`); the ledger beat
  naming the commit as pushed is 19:01:25. The push's own time is not seen (GitHub's events window is past).
* **The rows are what §3 says**, recomputed with a script of the reviewer's, not `redials.py`: W, R, W-before, R-before at
  r40 and r150, 20 a cell (R r150 19, the cut visit named), set 2 W 40 a link; one VOID (W-before r150). Second dials
  0 of 159 with the repair, 19 of 79 on the mutant (W-before 5 + 3, R-before 7 + 4); every median and range in §4's table
  matches (W r40 1 928.5 printed 1 929).
* **The mutant is the patch alone.** `aedff3378..ee72bcbd3` changes nothing under `server/` or the crates but the patch,
  `build.rs` and `patch_crate.sh`'s list.
* **The cause, read.** quinn-proto 0.11.19 `write_stream_frames` pops "the stream of the highest priority that currently
  has pending data" (as built, patched); wtransport 0.7.2 `send_response` left the CONNECT stream at 0. Shipped path:
  `parse_opening_ask` gives only `Fill` without `lab-levers` (`?want=` is lab-only), ranked by `take_priority` ≤ 0; asks
  come on a stream the client opens after `ready`. The page's "no shipped path" holds by reading.
* **The test, rerun.** `under_ranked_frames_the_session_is_answered_first` passes 5 of 5 on `e427eb683`; with
  `response-first` dropped from `patch_crate.sh`'s list it fails at dial 0 (2.0 s), redone. A walk variant written for this
  review (the same test with `LabLevers::default()`, L's ranking, the first ask tying the session's `i32::MAX`) passes 3 of
  3 with the patch and fails at dial 0 2 of 2 without (not committed).
* `cargo test --release -p series-server --features lab-levers`: 235 passed, 4 ignored. Comment budget ok;
  `patch_crate.sh wtransport --check` applies both patches. Scratch merge into `claude/list-bounded` `c140423ad`: clean,
  every line doc within 12 288 bytes.
* **Gate:** not whole here: `scripts/gate.sh --quick` stops at its prerequisites (`client/transport/wasm/pkg/` absent, no
  wasm-pack in this container), as the row found. CI did not run on `e427eb683` (no check run).

## Blockers

None.

## Minors (no fix row, §Rules of this file: wording and evidence notes, gathered at the end)

* **m1.** §4 *r150, corrected* says "the arms there were the same flags". Not for R: `list-with-a-bound`'s R ran `bbr`
  (`bounded-second.jsonl`, `bounded-small.jsonl`: `congestion: "bbr"`), this run's R and R-before `bbr-bound`. And the gap is
  wider than "not shown": the earlier L at r150 (`bbr-bound`, under cwnd, W-before's flags but the walk) had 0 of 76
  visits that dialled twice; at W-before's 3 of 19 or R-before's 4 of 20 that is a chance near 10⁻⁶ (derived), so the
  earlier rows' build differed from `aedff3378` in something that sets the race's odds. Say so with those numbers. It
  does not move the verdict: the cause is traced at both round trips and the repair is interleaved against its mutant.
* **m2.** L, the arm with the most second dials and the one whose first ask ties the session's `i32::MAX`, was not run
  with the repair on the rig. The review's walk variant of the server test covers the tie (above); the page could name it.
* **m3.** The line doc's size trim touched two unrelated lines (the GET path's pointer reworded; "Whether to post ... to
  WebKit or Apple" dropped, in keeping with the owner's 12-25 rule). Acceptable; named.
* **m4.** The patch drops `SendStream::set_priority`'s `Result` (`ClosedStream`); harmless, since `write_frame` on that
  stream fails next.
* **m5.** PR 1038 carries PR 951's commits (`claude/list-every-gesture`, `aedff3378`): merged into `claude/list-bounded`
  before PR 951, it brings that work with it.

## Verdict

Ready to merge: `claude/list-opening-redials`, `e427eb683` (into `claude/list-bounded`, after or with PR 951).
