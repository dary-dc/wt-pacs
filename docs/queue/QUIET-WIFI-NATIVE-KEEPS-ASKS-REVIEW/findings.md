# QUIET-WIFI-NATIVE-KEEPS-ASKS-REVIEW: findings (2026-12-26)

Blind review of PR 978, `claude/quiet-wifi-native-keeps-asks` `22b319786` over `claude/reconnect-move-by-case` `e7ea56ac5`
(the brief's base, unmoved). The reviewer wrote none of it.

## Against the brief

* Form (1), the page's, as asked: `TRIES`, `tries` and `Outcome::GaveUp` removed; a failed dial or bind sets `retry_at`
  1 s after its start as before; `Retry` dials while anything is owed. Form (2) not taken.
* The spacing question answered *by reading*, confirmed here: before the change, `closed`, `write_error` and
  `send_error` re-dialled at once (`dial` cleared `retry_at`), bounded only by the count; with the count gone they need
  the page's spacing. `redial` now hangs up and sets `retry_at` to 1 s after the last dial began while `spaced` (a dial
  began with asks owed, no frame since); `moved` (the system's word) bypasses it.
* Outside `redial.rs`: one line in `lab/switch-client/src/native.rs` (the `gave_up` row, the variant gone; no reader of a
  `gave_up` row exists in `lab/`, `docs/` or `scripts/`), two evidence files corrected in place with dates, the line doc.
  Nothing else changed.

## Rerun (this container, loopback, fixture `us_cine_smoke`, 3 frames)

* `cargo test` in `client/native`: 31 passed, 1 ignored. `lab/switch-client`: 31 passed. `redial` tests 3 further runs: 9/9 each.
* Mutants redone, each against the branch's tests:
  * M1, `GaveUp` restored (base `e7ea56ac5` code above `#[cfg(test)]`, branch tests): 3 fail, among them
    `dials_failing_past_six_keep_the_asks_owed_until_one_opens` at "an owed ask was dropped" (the brief's check).
  * M2, spacing removed (`if false && ...`): 2 fail.  M3, `spaced = false` at a frame removed: 1 fails.
  * M4 (new here), the deferral without `hang_up`: 1 fails (`a_redial_waits_a_second_after_the_last_until_a_frame`).
* `scripts/gate.sh --brief --quick --no-browser`: stops at its prerequisites (the WASM client unbuilt; building it
  installs tools, not done): `gate.log` here. `scripts/comment_budget.sh` ok. No CI check run on `22b319786` (a PR
  into a line branch). No emulator or phone run: behaviour by test only.

## Simpler form looked for

`spaced` could be folded into `dialled_at` (moved a second back at a frame), but that trades a named flag for an
`Instant` arithmetic trick; the flag is the simpler read. None found simpler.

## Minor (none blocks)

* m1 *(pre-existing)*: `fill` is never cleared when a fill completes; `GaveUp` was its only reset and is gone. A later
  single ask inside an old fill's range is re-asked on a new connection as a run to the old fill's end (`re_asks`).
  Not introduced here for completed fills; worth a line when the fill is next touched.
* m2 *(theory)*: "a dial starts each second" (the row's result) holds for dials refused fast; on a blackholed network
  each dial waits out its deadline, 5 s doubling to 120 s, so they are that far apart. The evidence's "each within its
  deadline" is right; the result's line reads tighter than the code.
* m3: `shared-switch-parts.md` §table, third column, still says "the tries are the browser's".
* m4: `spaced` stays set when the owed frames end by refusal; a fresh ask within 1 s of that dial with no session waits
  out the second. At most 1 s, harmless.

ready to merge: claude/quiet-wifi-native-keeps-asks, 22b319786
