# QUIC-PATCH-OUT-REVIEW: findings (blind, 2026-12-22)

Reviewed `claude/quic-patch-out` at `fd0798a64` (draft PR 673 into `claude/release-v0`, base `524e57ed0`) against the
brief (COMPLEXITY-SUMMARY item 7) and §Reviews. The reviewer wrote none of the work.

## Claims rerun (one cloud container, 4 cores)

* `cargo test -p series-server`: 168 passed, 4 ignored (default); 175 passed, 4 ignored (`--features lab-levers`).
* `a_lost_first_flight_is_repeated_whole`: 3 of 3 passed.
* Other patches untouched: `scripts/patch_crate.sh {quinn,quinn-proto,wtransport} --check` apply; `patches/` loses one file only.
* Patched quinn-proto source, `524e57ed0` → `fd0798a64` (`patch_crate.sh quinn-proto DIR` on each tree, `diff -r`):
  two files differ, 38 lines removed (36 non-blank), none added, all of them the patch's. **Derived**: the default
  build's handshake code is the old one less a field, a per-CRYPTO-frame comparison and a call that returned at once.
* The rows `docs/queue/QUIC-PATCH-OUT/handshake-rows.txt` recomputed: 30 dials a cell; medians 58.4 / 58.7 ms clean,
  1 059.2 / 1 059.1 ms swallowed; min–max and per-repeat bytes as the page says; the 24 blocks alternate old/new by round.
  **Measured** on a loopback relay with a quinn client and debug builds: it compares the two trees only.
* The probe can see the patch when it is on: on `524e57ed0` the two removed tests pass (`repeated_initial`, 2 of 2),
  so the same relay gives a handshake under 700 ms with the flag on against ~1 059 ms off.
* Default release binary: `server/scripts/check_telemetry_absent.sh` and `scripts/check_lab_absent.sh` OK; no
  `repeated.initial` string left in it. `comment_budget.sh` ok. `check_links.py`: 3 unresolved, the same 3 as on `524e57ed0`.
  Output: `checks.log` here.

## Not run

* `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no WASM client; the `wasm32` target is absent and
  installing it is ruled out): `gate.log` here. No CI run exists on `fd0798a64`: the branch is not `claude/release-*`, and
  this review's push of that commit to `claude/release-quic-patch-out` (§Merges of the network-change queue) was refused
  by the session's permission check. CI's gate on the merged tree is owed before the merge.
* Mutants: the change adds no test, so none is owed; the removed tests' power was shown on the old tree (above).

## Nothing outside the brief

Every changed line is the patch, its `WHAT` word, build.rs/Cargo.toml lines, the flag, the tuning field, the two tests and
helper, their docs. `lab/short-transfer-gap/build.sh`'s `sed` pattern changes too: on `524e57ed0` it no longer matched
(`WHAT` had gained `port-only-mapped`), so its `grep -q` check failed; the new pattern matches today's line. In scope.
Simpler form: none found; the patch is removed whole, not gated.

## Findings (no blocker)

* **m1** `docs/paths-inventory.md` table B still states the removed code as present: B5 lists `TransportTuning`'s
  `reply_repeated_initial`, and B6 says the patch is "applied by `patched/quinn-proto/build.rs` to every build" and
  "**yes**: the patched handshake code is in the prod binary". S6 was marked done; B5 and B6 were not (CLAUDE.md §Docs:
  corrected in place). Action: at the merge, append to B6 "*Removed 2026-12-22 (at `524e57ed0`), transport-conclusions
  §3.*" and to B5 "*`reply_repeated_initial` removed 2026-12-22.*" — two doc lines, no code; the coordinator applies them
  in the merge commit, or a fix row if it prefers.
* **n1** "36 lines" (transport-conclusions §3, the rows' README): the patch adds 38, two of them blank. True of the code
  lines; no number moves.
* **n2** `docs/native/evidence/native-migration.md` §2 names `-reply-repeated-initial.patch` among the shims at the
  lab's pin; it is a dated reading at that pin, so it stays as written.

Verdict: ready to merge: `claude/quic-patch-out`, `fd0798a64`, with m1's two lines, after CI's gate on the merged tree.
