# ASK-DEPTH-BY-LINK-FIX-2-REVIEW: findings (2026-12-25, blind)

Reviewed: `claude/ask-depth-by-link` `db6ba13f3` (fix `c163d6318`, PR 839, draft into `claude/release-v0`) against the
brief of ASK-DEPTH-BY-LINK-FIX-2 and its plan (option 1, `Math.max(1, …)` on both times). No blocker.

## Can any input give a depth outside [4, 16] or not whole?

*Derived.* `askDepth()` reads the lab's `cfg.askDepth` first (outside the product: the deployed host refuses `?opts`),
else 4 until 4 gaps and a trip exist. `headMs` is then finite (the `Infinity` check) and ≥ 0, the gaps ≥ 0
(`performance.now()` is monotonic). With both floored at 1 the quotient is finite and > 0, so `ceil` is whole and the
clamp puts it in [4, 16]. A clock that went backwards (negative times) is floored too. NaN would need a NaN clock reading.
*Checked (node, the formula alone):* 3 375 combinations of trip and gaps from {0, 1e-12, 0.3, 0.999, 1, 1.0001, 4, 20, 150,
1e3, 1e6, 1e12, 1.7e15, MAX_VALUE/8, −5}: every depth a whole number in [4, 16].

## Did the existing depth tests' readings move?

*Measured* (node 22.24 in this cloud container; the test file's fake served link, a stand-in, not a reader's link; times
only between variants interleaved on this machine): the downloader suite with each depth test's depth, peak and frames
logged, 3 rounds, 4 variants in a seeded order per round (`run.sh`, rows `interleaved-rows.txt`):

| variant | link 150 ms / 20 ms (want 8–10) | big frames shared (want 4) | bound (want 16) | coarse 4 ms clock (want 4, 48 of 48) | suite |
|---|---|---|---|---|---|
| fix (`db6ba13f3`) | 9, 8, 8 (peaks 9, 9, 8) | 4, 4, 4 | 16, 16, 16 | 4, 4, 4; 48 of 48 ×3 | pass 3 of 3 |
| floors removed (the mutant) | 9, 8, 8 | 4, 4, 4 | 16, 16, 16 | NaN, 4, NaN; 20, 48, 20 | fail 2 of 3 |
| frame-time floor only | 9, 8, 9 | 4, 4, 4 | 16, 16, 16 | 4, 4, 4; 48 ×3 | pass 3 of 3 |
| trip floor only | 8, 8, 9 | 4, 4, 4 | 16, 16, 16 | 16, 16, 16 | fail 3 of 3 |

The three depth tests' readings did not move. The new test passes on the fix and fails on the mutant.

## Gate

On `6912a5d30` (`claude/release-v0` with `claude/ask-depth-by-link` merged `--no-ff` in a scratch tree) the gate stops at
prerequisites: `client/transport/wasm/pkg/transport_wasm_bg.wasm` missing (`gate.log`); not built here. Its affected steps
pass (`affected-steps.log`): comment budget, line docs within 12 288 bytes, the downloader, consumer, cache and controller
suites. CI did not run on PR 839 (no check run on `db6ba13f3`).

## Minors (none blocks; for the gathering row)

* **m1 (test).** The mutant is not killed every run: it passed 1 of 3 here (round 2: the want landed, depth 4); the
  evidence page says 4 of 4. A run's clock phase decides it. The page should say "2 of 3 to 4 of 4", or the test pin the
  clock's phase.
* **m2 (simpler form, measured above).** The frame-time floor alone removes the 0/0 (0/1 = 0, depth 4) and passes every test;
  the trip's floor adds nothing the tests see. The trip floor alone is not enough (depth 16 on the coarse clock).
* **m3 (scope, derived).** The floors also change a depth when both times are under 1 ms on a fine clock: trip 0.8 ms,
  gaps 0.2 ms read 5 before and 4 after. Nothing to fix: such a link sends 5 000 frames a second, and one ask fewer in
  flight costs about 2 ms on a 32-frame want (*derived*, an ideal pipe, not measured), below anything a reader sees. The
  evidence page's "rerun 2's depths cannot move" is right, but it should also say this.

ready to merge: claude/ask-depth-by-link, db6ba13f3

## For the owner

The fix keeps the number of frames asked at once a whole number between 4 and 16 whatever the clock reads: when the
clock is too coarse to see either the round trip or the gap between frames, the downloader now asks 4 at a time instead of
none. The other depth tests read what they read before. Two small points: one of the two minimum values in the fix is not
needed, and on an extremely fast local link the fix can ask one frame fewer than before, which costs about 2 ms, too
little to matter. Neither needs a fix of its own.
