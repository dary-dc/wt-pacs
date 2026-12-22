# LAB-OUT-OF-PRODUCT-REVIEW: findings, 2026-12-22

Blind review (this session wrote none of the work) of PR 637, `claude/lab-out-of-product` b1c7a996f (merged with
`claude/release-v0` 55da266aa; it merges cleanly with the release's tip 524e57ed0, whose seven later commits touch only the
phone tools). Against §The removals brief, COMPLEXITY-SUMMARY item 3 and the row's plan.

Fixture: a 4-core cloud container, Chromium's SwiftShader, Node 22; no wasm-pack, no docker, so the TS and WASM steps of the
gate and the full `scripts/gate.sh` were not run here either; no CI check run exists on b1c7a996f (read via the API).

## Claims rerun (measured, here)

| claim | rerun |
| --- | --- |
| `cargo test --lib` default 159, `lab-levers` 177 | 159 passed, 177 passed |
| default build warns of nothing new | one warning, `uring_reader.rs` `AsyncFd::with_interest` deprecated, not this change |
| `lab/frame-clock/sources.test.mjs`, `client/view/clock.test.mjs`, `view.test.mjs`, `lab/viewer/levers.test.mjs`, `deploy/web-files_test.sh`, `comment_budget.sh` | all pass |
| `lab/paint-settle/check.mjs` | passes (fence, read and none counted as the README says) |
| `check_lab_absent.sh` passes here, fails at 822bfd511 | passes here; at 822bfd511 with this branch's script: two breaches, the stall literal and `client/paint/painter.js` |

## Mutants redone

* `lab/frame-clock/sources.js`: no slice bound in `wait` caught; `raf` not re-armed caught; `channel` ticking before due
  survives (3/3); `raf`'s `if (c.stopped) return;` removed survives (3/3), though the test is named "…, and stops" (m2).
* `lab/paint-settle/check.mjs mutants`, three runs: 5/5 caught, then 4/5 and 4/5; "one turn, no poll" was caught once (m3).

## Read

* Server: each `cfg(not(feature = "lab-levers"))` path is the old path with the lever off: `unserved_from` with an empty
  served set, `ends_the_fill = true`, `window = FILL_WINDOW`, no advice past the slots, `Link::quic` with no stall or
  window. `LinkLevers::before_send` keeps the old order (window set, then the budget). The `lab_levers` module was already
  gated, so every lab flag needed a `lab-levers` build before; every lab script passing one builds with it. No behaviour
  of the default build changes.
* Client: in the product `lab.settle` is unset, so `startPainter` reaches no `await` and runs as before; the
  `{ ...data }` spread in `paint-worker.js`'s message handler is on the path only `painter.js` (lab) uses.
* Nothing outside the brief changed. The three items left (range pass, progress throttle, deferred GL start) are named
  with reasons; the throttle and GL start are product timing, which the brief forbids changing.

## Findings

No blocker.

* **m1, the simpler form.** `lab/frame-clock/sources.js` (`raf`, `channel`, `wait`) has no caller but its own test:
  `git grep LAB_SOURCES` finds only the test; the harness that ran them was removed 2026-11-19
  (`docs/client/evidence/frame-clock-in-a-worker.md` line 12, `git revert 24b80bcd`), and `docs/paths-inventory.md` C8
  already found "no product or `lab/` caller". The row's own plan says "delete outright where nothing in `lab/` or
  `scripts/` uses it". Deleting it and its test (149 lines and a gate step) also removes the `wait` clock that is the
  stated reason for `connect`'s isolation refusal (ISOLATION-NEED).
* **m2.** If kept: `raf`'s stop is not tested (its mutant survives).
* **m3.** `client/paint/README.md`'s correction says the "one turn, no poll" mutant survives; here it survived 2 runs of 3
  and was caught once. Say "survives most runs; the check cannot be relied on to catch it".
* **m4, docs.** `docs/paths-inventory.md` C8 still places the sources in `client/view/clock.js`.
* **m5, nit.** `Fill::new` in `planner.rs` uses two `cfg`'d returns; `#[cfg(feature = "lab-levers")] served: BTreeSet::new()`
  inside one literal is the plainer form.

Verdict: ready to merge: `claude/lab-out-of-product`, b1c7a996f. m1 to m5 go to LAB-OUT-OF-PRODUCT-FIX on the same
branch (PR 637 updated) and its review; if the merge comes first, that row starts from `claude/release-v0` instead.
