# LIST-IN-THE-PRODUCT-BRANCH-FIX-REVIEW: findings

Blind review, 2026-12-27, of `claude/list-in-the-product` `9efbea46d..13df05f20d` (draft PR 1039 into
`claude/release-next`), against `docs/queue/LIST-IN-THE-PRODUCT-BRANCH-REVIEW/findings.md` and the fix's brief and plan.
This session wrote neither the build (NwSgHk9p), its review (A69FkyDs) nor the fix (XMwSL65j). Labels: **read** (code read
at `13df05f20d`), **rerun** (run here), **theory**. Nothing timed.

**Verdict: no blocker. Ready to merge: `claude/list-in-the-product`, `13df05f20d`** (not merged here; adopting the list
stays the owner's). LIST-UNDER-CUBIC's deciding cells need a rerun on this tip; it is appended (§The cells).

## Rerun

* `cargo test -p series-server` 220 pass; `--features lab-levers` 245; `-p fod` 8. TS client: `build.sh` to its pin,
  `test/run.mjs`, `product_test.sh`; `downloader.test.mjs`, `consumer.test.mjs`: all pass.
* Merged `--no-ff` in a scratch tree onto `claude/release-next`'s tip `edf816bd5d`: no conflict; `series-server` 220 pass;
  comment budget ok; every line doc within 12 288 bytes (`transport.md` 12 288).
* `scripts/gate.sh --brief --log`: stops at its prerequisites (`client/transport/wasm/pkg` missing; nothing installed):
  `gate.log`. CI does not run on a PR into `claude/release-next`.

## Mutants (rerun, each against the whole `series-server` or `downloader` suite; `mutants.py`, `rust.log`)

| mutant | finding | result |
| --- | --- | --- |
| R1 the walk at the asks' rank (`take_ask_priority`) | B1 | killed (`a_later_lists_head_outranks_what_earlier_lists_began`) |
| R2 the list's number ignored in its band | B1 | killed (same) |
| R3 the place not reset at a list | B1 | killed (`a_walked_frame_carries_its_lists_number_and_its_place_in_it`) |
| R4 a passed-over frame not counted in the place | B1 | killed (same) |
| R5 a delivered frame named in the read-ahead | m2 | killed (same) |
| R6 a dial with no `list=` told under `--list-default` | M1 | killed (`an_older_pages_first_control_message_decodes_under_list_default`) |
| R7 `list` not said on the opening ask's path | M2 | killed (`the_accept_says_list_only_when_offered_or_by_default`) |
| R8 a stop during the write recorded as delivered | M2 | killed (`a_frame_stopped_during_its_write_is_written_again_for_the_next_want`) |
| P1 the list under a keep preset | B2 | killed ("a keep preset does not offer the list", "no list under a keep preset") |
| P2 `issueFill` not routed to the list | M2 | killed |
| P3 frames a list drops kept in `wanted` | M2 | killed |
| P4 the empty `want` at the server's word restored (`dac7d3784` reverted) | extra | killed |
| P5 a default dial offering `list=1` | M1 | killed |
| P6 `onList` without its keep guard (`cfg.list !== false` only) | B2 | **survives**: n1 |

## Each finding against its source

* **B1 closed (read, rerun).** `Served::Walk { want, place }` → `walk_priority`: list *w*'s band is
  `(w−1)·1024+1 ..= w·1024`, place inside, so every later list's frame outranks every earlier list's; over the fill (≤ 0)
  and under the view asks (from `i32::MAX` down). The form is `Ranks::take` of `claude/list-small-jump`
  (`wants·RANKS_PER_WANT − min(k, RANKS_PER_WANT−1)`, 1 024) without `raise`, `unplaced` or a lever, as the brief asked;
  asks keep `take_ask_priority`. `docs/WIRE.md` §The list's "at the asks' rank" is replaced. Its cost in time is not
  measured (theory: it removes the at-least-one-cwnd wait the review argued); that is the rerun below.
* **B2 closed (read, rerun).** The second form was chosen, "no list under a preset with `keepMs > 0`", named with why
  (the keep part is paced by timed runs; a list has none), in WIRE.md and `presets.js`. Presets are fixed for a visit
  (chosen on the list page, read once by `presetOf`), so no session changes side. Tested and mutated (P1).
* **M1 closed (read, rerun).** The first form: `list` said only to a `list=1` dial, or a `list=default` one under
  `--list-default`; a dial without `list=` (every older page) is never told. The old decoder's test uses the base's four
  ops and kills R6. The page now dials `&list=default` unless `?list=0` or a keep preset: WIRE.md says so ("a new page's
  dial address alone carries its `list=` more"), n4.
* **M2 closed (rerun):** the four mutants the review found surviving are killed (R7, R8, P2, P3).
* **M3 closed (rerun, behaviour).** The fix's rows recomputed: base and `83930c241`, every server and page line kind the
  same; I reran the tip at `13df05f20d` (after the two later commits) against the base's rows: the same
  (`switch-off-trace-13df/`). Limits there: three small frames on loopback, TS client only, the client's calls rather than
  QUIC's bytes.
* **m1, m2 closed** (`send_frame` has its comment back; R5 kills the read-ahead naming a delivered frame). m3 left to the
  gathering row, as said; m4: the fix counts non-blank lines product +83/−46, tests +206/−23, docs +17/−10; git's totals
  for the diff are +323/−83 in 15 files (not split here).
* **Nothing else changed (read).** The diff touches only the list's server path, its page path, the TS client's offer type,
  `presets.js`'s note, `docs/WIRE.md` §The list and the line doc. Beyond the findings: `dac7d3784` (an empty `want` sent
  when nothing was owed, seen in the fix's list-on trace), small, tested, killed by P4; it acts only under the list.

## Minor (for the gathering row; none blocks)

* **n1** `adopt`'s `onList` guard `!listOff()` is redundant: it calls `serveWant`, whose `listed()` already reads
  `listOff()`, and against this server a keep-preset page is never told `list` (P6 is equivalent). Simpler: drop it.
* **n2** WIRE.md and the rank test say a list's frame is "under every ask": beside an exact file an exact ask ranks
  negative, under the walk (as under the asks' rank before the fix, so nothing changed). Wording only.
* **n3** past place 1 023 a list's frames share one rank, and quinn sends equal ranks in turn (theory); under the bound only
  about a cwnd of frames is open, so it reaches only a long list's tail. Not measured.
* **n4** the brief's "every byte on the wire is today's" now holds for frames and messages; the dial address gains
  `&list=default`. Said in WIRE.md; M1's chosen form makes it so.

## The cells

LIST-UNDER-CUBIC (`ad46ded20`, PR 1041) ran set 1 on `9efbea46d`: L, the list, 1.010 × today's r150 small-frame jump, test
2 failed and the trial stopped; its likeliest cause is the walk's rank B1 fixes (theory). Set 1's jump sends a new list
while an older one's frames are unsent, which is exactly what B1 reranks, and sets 2–4 never ran, so no row of that page
stands for this tip: sets 1–4 rerun on it, by the page's protocol as written, as
LIST-IN-THE-PRODUCT-BRANCH's amendment of 12-27 00:20 requires. Appended: LIST-UNDER-CUBIC-ON-FIXED-TIP and its review,
after LIST-UNDER-CUBIC-FIX-REVIEW (that fix merges this tip into the rig's branch).
