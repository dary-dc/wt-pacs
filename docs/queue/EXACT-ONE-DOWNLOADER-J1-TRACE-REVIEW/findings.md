# EXACT-ONE-DOWNLOADER-J1-TRACE-REVIEW: findings (2026-12-23)

Blind review of EXACT-ONE-DOWNLOADER-J1-TRACE (`claude/one-downloader-trial` at `914ea66f1`, draft PR 771 into
`claude/one-connection-trial`); the reviewer wrote none of the work. Scope: one 4-vCPU cloud container; the rows read as
committed, nothing re-measured; the server's tests run in this container.

**No blocker.** Ready to merge: `claude/one-downloader-trial`, `914ea66f1` (not merged here: the brief says not merged).

## Checked

1. **Pre-registration (read).** §J1 traced, with the rerun's protocol, is `7a31593f0`, pushed 2026-12-23 20:15:26 UTC
   (GitHub's activity for the branch); the first counted row of `lab/one-bundle/rows/j1-1223.jsonl` is stamped
   20:17:05.851Z, the last 20:21:46.584Z. Pushed before the first counted visit.
2. **The rerun recomputed (derived from the rows).** `python3 -I lab/one-bundle/rule.py lab/one-bundle/rows/j1-1223.jsonl`
   gives, exactly as the page and `j1-1223-rule.txt`: DEEP18 J1 E−PR −133 [−189, −85], n 11, margin 86, PR median 859;
   LTE −67 [−106, −29], n 24, margin 49, PR median 488. 72 rows: DEEP18 12 PR, 11 E kept + 1 void (round 1, E); LTE 24 + 24;
   no error. Arms alternate in order round by round. The stop rule as written: LTE's 12-round interval (width 110 over
   twice the margin 98, per the Resume) took 12 more; at 24 its width is 77. E's medians 698 and 429 ms match the page.
3. **The trace recomputed (derived from `trace-1223.jsonl`, 12 rows).** E, 6 visits: J1 1 522-1 660 ms; the exact
   entry's last byte at +989 to +1 127 ms from the jump; frame 48's first byte (`head`) at +988 to +1 126 ms; asks 48 and
   49 opened at +24 to +27 ms. PR, 6 visits: frame 48's first byte at +126 to +178 ms, J1 718-817 ms. The trace's
   conclusion (the wait is the server's send order) holds. See m1 for two numbers the page states differently.
4. **The cause (read).** The build's own patched sources: wtransport 0.7.2 `OpeningUniStream::new` writes the stream
   header in `upgrade(StreamHeader::new_webtransport(..))`, which `QuicSession::open_uni` awaits (`link.rs` `.await
   .context("uni ready")`) before `Media::send` calls `set_priority`; quinn-proto 0.11.19
   `connection/streams/state.rs` `write_stream_frames` pops the highest-priority pending stream and reinserts it "possibly
   with an updated priority value" only after sending from it; `set_priority` only sets `stream.priority`. The page's
   reading is right.
5. **The fix's tests, run and mutated (measured here).** At `914ea66f1`: server suites 186 passed (default features), 196
   passed (`lab-levers`), 0 failed; comment budget ok. Mutants, each run with the two new tests:
   * the trial's band (exact `i32::MAX/2` down, fill not moved): both tests fail;
   * the fill not moved under the band: the unit test fails;
   * the exact ask ranked as a view ask: both fail;
   * my own, the exact band starting at 0 (tying the queued header): the unit test fails (the integration test passes,
     as expected for a tie);
   * the integration test 15 of 15 green at the fix; on `bbbf9b75e`'s whole `link.rs` (the trial's build) it failed 7 of 8
     runs (m2).
6. **Nothing outside the brief changed.** `git diff --stat 2f051f131 914ea66f1`: `link.rs`, `server.rs` (one test),
   the page, `design.md`'s one line, the transport line doc's one line, the rows, logs and `trace.patch`. The release's
   ranks are untouched (`Media::rank` without `--exact-from` is the old match; the unit test asserts the first fill at 0).
   The simpler form looked for: setting the priority before the header is written is not offered by wtransport's API; a
   band move is the smallest change, and it removes the match from `send` rather than adding a flag.

## Minors

* **M1 (theory, the page's claim understated).** §J1 traced says the fix moves E's exact band only "relative to the fill's
  stream headers, a few bytes each". By the same quinn reading as the cause, a fill stream opened while the exact frame is
  queued now sits at 0, above the exact band, until quinn first sends from it, and that send takes up to one packet of the
  stream's pending bytes (header and the start of its body), not the header alone; before the fix it waited under the
  exact frame. So the press (X) at the fix can lengthen by up to one packet per fill stream opened during the exact
  frame (theory, not measured). On the trial's margins the room is large (press upper ends −96 against 139 on DEEP18, −54
  against 61 on LTE: derived from the page's table), so it is not expected to change a verdict, but the page's sentence
  and "the fix leaves unchanged in theory" should name the direction. No fix row: the owner's paragraph already offers
  the press rerun at the fixed build as the decision's alternative; the wording goes to the row that gathers minors.
* **m1 (wording).** The trace's frame 48 first byte is 1.1-1.4 ms *before* the exact entry's last byte in all six E
  visits (the page: "within 2 ms after"); asks opened +24 to +27 ms (the page: +24 to +26). The substance stands.
* **m2 (test strength).** `under_exact_from_a_view_ask_is_not_held_behind_exact_frames_queued` passed once in 8 runs on
  the trial's `link.rs`: it is a timing test and can miss the regression; the unit test through `Media::rank` catches it
  deterministically, so the defect stays covered.
* **m3 (merge).** As the row's Result says, merging into `claude/one-connection-trial` conflicts on
  `docs/lines/transport.md`'s one line; with this side taken the file is 12 287 B (limit 12 288), and the other side's
  line about the one-connection page is lost: the merger should keep a pointer to both pages within the limit.
  `docs/client/design.md` drops "P with R and the exact stream stopped on leaving, owed" from *Open* while that row is
  still queued; and the line doc's "J1 too" reads as a tie where E beats PR.
