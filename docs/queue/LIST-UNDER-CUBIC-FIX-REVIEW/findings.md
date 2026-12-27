# LIST-UNDER-CUBIC-FIX-REVIEW: findings

Blind review (§Reviews of `queue-measure-2026-12-22.md`) of `claude/list-under-cubic` at `25ae007c3`, draft PR 1041 into
`claude/list-in-the-product` (tip `13df05f20`), by a session that wrote none of LIST-UNDER-CUBIC, its review or its fix,
2026-12-27. Fixtures: one cloud container; set 1's rows as the page names them (r150, 600 × 50 000 B, userspace relay
20 Mbit/s, 170-packet queue, headless Chromium); no counted run here.

## What holds

* **Merge (read).** `13df05f20` is an ancestor of `25ae007c3`: the branch merges into its target's tip as a fast-forward.
* **Build and tests (measured, this container).** `cargo test -p series-server --lib`: 220 pass default, 246 with
  `lab-levers`. `under_bound_asks_a_fill_on_a_dark_link_stops_its_begins` passes 3 of 3; two mutants each fail it,
  "40 of 40 frames begun": (a) `Sessions::planner` not reading `bound_asks`, (b) `Planner::listed` not reading `bounded`.
* **Nothing of the walk changed but the lab flag (read).** `git diff 13df05f20 25ae007c3 -- server/`: a `bounded` field,
  its builder and its read in `listed()`, all `#[cfg(feature = "lab-levers")]`; the lever in `lab_levers.rs`; the test;
  `server/README.md`'s list of flags. `listed()` is read at one site, `server.rs` `begin_after().filter(listed)`, so arm B
  is the bound alone. A default build carries none of it.
* **Bytes ratios (derived, recomputed by this review's own script from `under-cubic-small.jsonl`).** `arrivals.bytes ÷
  (600 × 50 000)`, median (range): T 1.0750 (1.0717–1.0817), B 1.0683 (1.0667–1.0700), L 1.0000 (1.0000–1.0000);
  12 visits an arm, none void, `owed` 0. Relay server-to-client packets, median, 23 154 / 23 045.5 / 21 056.5, overflowed
  761 / 821.5 / 757.5: the page's figures, rounded. `under_cubic_test.py` passes.
* **The page otherwise unchanged (read).** `git diff ad46ded20 25ae007c3` on the page: a column added to set 1's table,
  the measures paragraph (written twice named, JUMPS's change marked: N1), test 4's pointer, one sentence for the owner.
  Set 1's other numbers, the stopping tests and the verdict are as they were. N2's rename (`handed_twice`) is in.
* **Comment budget** ok; `docs/lines/transport.md` 12 288 bytes, its link texts shortened to fit.

## Minor

* **m1.** `under_cubic_test.py` does not pin the denominator to the fixture: a mutant that hard-codes `600 × 50 000`
  survives, since set 1 has one fixture. Harmless for set 1; the rerun's other sizes would want one row of another size.

## Not run

The gate stops at its prerequisites (no WASM `pkg`; nothing installed): `gate.log` here. CI does not run on a PR into this base.

## Ends

No blocker. Ready to merge: `claude/list-under-cubic`, `25ae007c3`.
