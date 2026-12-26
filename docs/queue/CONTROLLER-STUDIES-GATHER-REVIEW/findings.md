# CONTROLLER-STUDIES-GATHER-REVIEW: findings (2026-12-26)

Blind review of draft PR 975, `claude/controller-studies-gather` `68364e04b` into `claude/release-v0`, against the brief
and CONTROLLER-STUDIES-GATHER's Result. One cloud container; nothing timed. Verdict: **no blocker**.

## Checked

* **Each PR at its reviewed commit.** The commit each last review names (941 `ac59e1f0f`, 950 `7aa2cd56f`, 955 `b7ebe7a2f`,
  939 `212c61e99`, 935 `1a1f5c5be`, 960 `7b68ddb2f`, 962 `0c12a0c78`, 963 `75e913092`, 964 `624044379`, 965 `7fe193cac`,
  read from each `*-REVIEW.md`'s Result) equals the PR's head today and is an ancestor of `68364e04b` (`git merge-base
  --is-ancestor`). The tip holds `claude/release-gather-11` `26597eb66` (PR 972) as its base.
* **No result changed in a conflict.** For each PR, every line it adds against its own base (950 against `c83313226`, the
  941 commit it merged; 955 against `ac59e1f0f`), outside `docs/lines/`, was looked up in the tree of its merge commit on
  the gather: all present but one, 963's `tuning.rs` doc line for `CubicClassifyBound`, rewritten because gather 11 (#905)
  had removed `CubicClassify` and the `lab-classify` feature (absent from `26597eb66`'s `server/`): a doc comment, no
  behaviour. No conflict marker in the tree; `design.md`'s unions hold every PR's lines.
* **The minors.** The open items are the latest reviews' (earlier reviews' minors are recorded closed by their fix
  reviews): 941 n1–n3, 950 n1–n3, 955 n1–n3, 939 n1–n3, 935 n1–n4, 960 n1–n2, 962 n1–n2, 963 m1–m3 n1–n4, 964 m1–m9,
  965 m1–m2, and PHONE-SITTING-C-RESTATED-FIX-REVIEW M1–M4. Each is closed in the ten commits after the merges
  (`27dba5e0a`..`68364e04b`) or on the ledger (`f54c4208c`, `99a5cee36`, `5e165c36c`), or answered in the gather's Result.
  Those commits change wording and labels only: no table number moved (candidate-on-a-relay's 1 % and 3 % rows gain a
  band note; reordering's `(−1/+0)`, `(−1/+1)` and 1.15 = 1.16 ÷ 1.01 recomputed here from `end_rtt.txt`).
* **No default changed.** `26597eb66..68364e04b` in `server/`: only `lab-levers` flags (`--packet-threshold`,
  `--time-threshold`, `cubic-classify-bound`), each `None` or absent unless set; the default `Congestion` untouched.
* **958, 959 not in the tree:** `2cb4e2ca1` and `50aacdd88` are not ancestors.
* **`link_facts.py` against `PHONE-SITTING-C.md`:** q* `min(16 ms, max(4 ms, min/8))`; the upper bound with `min_rtt_us > 0`
  (M3); the 2 % bound on the round's `in_flight`; a wake after > 100 ms apart, `<=` pinned (the `<` mutant fails here);
  quiet samples `in_flight_at_send` ≤ 12 000 B; outcomes p90 ≤ q* / > 2 q* + W or more than a quarter of windows; the
  per-round count as losses × `rtt_us` ÷ span (M2). The page's M1 paragraph reinterprets the mobile half; the code is
  the same for both links, as the page says. They match.
* **Reruns:** `cargo test` 197 (default) and 222 (`lab-levers`: the Result's 220 predates `90be42281`'s two tests);
  `link_facts_test.py`, `summary_test.py`, `tally.test.mjs`, `controllers.py` pass. Mutants redone: `on_end_acks` without
  `note_end_acks` and a clone with `round_lost: 0` each fail their new test; summary's DEEP18 `<`/`>` and K1's `>` fail.
  A scratch merge of `68364e04b` onto `claude/release-v0` `2c2fc1849` is clean; its line docs are within 12 288 B
  (transport 12 284); comment budget ok. CI run 51918232576 on `68364e04b`: all six jobs success (read by `gh api`).
  `scripts/gate.sh` not run here (the gather's log shows it stops at the WASM prerequisite in this container).

## Minors (for the next gathering row; none changes a verdict)

* **m1.** K2's band edges are not pinned at equality: `0.75 * predicted <= c["fill"]` → `<` survives `summary_test.py`
  (the tests use 740/760 and 1240/1260 ms, not 750/1250). The registered K2 cells sit at 0.46 and 1.13 of the
  prediction, far from either edge.
* **m2.** `a_clone_keeps_the_round_and_its_losses` says the clone keeps the round trip, but a clone with
  `rtt_latest: Default::default()` passes: the test's losses meet no queue, so a zeroed round trip reads the same. A loss
  that met a queue on the clone would pin it. Lab-only controller, migration path.
* **m3.** The gather's Result gives 220 `lab-levers` tests; the tip has 222.

Why no fix row: m1 and m2 are test gaps on lab code whose recorded verdicts they cannot move, m3 is a count; the file's
rule sends such minors to one gathering row.

ready to merge: claude/controller-studies-gather, 68364e04b (after PR 972)
