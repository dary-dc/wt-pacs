# EXACT-DECODER-KEPT-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/exact-decoder-kept` `3b1d81a37` (PR 1032, draft, into `claude/release-gather-13` `f85ee6319`, an ancestor:
the merged tree is the branch). Against the brief and plan of EXACT-DECODER-KEPT in `docs/queue-measure-2026-12-22.md`.

Fixtures, all runs: Node 22.24.0 in a cloud container, `client/transport/downloader.test.mjs` with its stand-in transport
(`changeWorld`, `cacheWorld`) and stand-in decoders (`handDecoders`); the committed `xxh3.wasm`, so the cache tests ran.
No browser, network, phone or real decoder; no time measured. Behaviour only.

## Claims rerun (measured)

* The suite at `3b1d81a37`: exit 0, its four exact tests in it (the hunt's T3 and T4 run without `DEFECTS`, and the two new ones).
* All 30 tracked `client/**/*.test.mjs` suites exit 0 (`suites.txt`).
* `DEFECTS=1`: only the three checks of T1 and T2 (one dial at a time, sessions closed) fail: DIAL-ONE-SESSION's, not this row's.
* `scripts/gate.sh --quick --brief` stops at its prerequisites: `missing client/transport/wasm/pkg/transport_wasm_bg.wasm`
  (no `wasm-pack` here; nothing installed). No check-run on `3b1d81a37` was found: CI did not run.

## Mutants redone (measured; `mutants.py`, output `mutants.txt`)

| Mutant | Tests that fail |
|---|---|
| T3's guard removed (the chain test applies to the exact decoder) | failed-exact-frame 11 not failed, its decoder terminated |
| T4's exact block in `replace` removed | crash's frame unanswered; next frame to a dead decoder; failed-then-crash |
| T4: no respawn | next frame to a dead decoder |
| T4: held not failed | crash's frame unanswered; failed-then-crash |
| `held` emptied on `done` only | failed-then-crash (10 failed twice: `10,10,11`) |
| F3's `cache.drop` removed | a kept bad copy read again (asks `10`, not `10,10`) |
| `askExact` reads the decoder before its wire wait | **none** (m1) |

## Scope

Nothing outside the exact decoder changed: every new line in `downloader.js` is under `d === exact?.decoder`, `exactOn` or
`askExact`; for a view decoder the `failed` branch is the same test as before (`else if` after an exact-only `if`). The tests and
one line of `docs/lines/client.md` are the rest. The simpler form: none found; `held` needs the indices, which `outstanding` lacks.

## Findings

No blocker in this branch: each brief claim reruns and each brief mutant fails.

* **F1 (pre-existing, not this branch's): a hung exact decoder is never replaced.** `askExact` does `d.outstanding += 1` and
  never `arm(d)`; the view's dispatch arms at `outstanding === 1` (`downloader.js:209`). A decoder that answers nothing
  leaves its exact frame waiting with nothing that ends it. Probe `reviewExactHang` (`probes.diff`, `decodeMs: 50`, 400 ms
  wait) fails at `3b1d81a37`: not terminated, no `failed` (measured, stand-in). Base `ec0c3786c` has the same `askExact` (read).
  Action: EXACT-DECODER-HANG and its review, appended.
* **m1: the decoder read moved after the wire wait is untested.** Probe `anExactFrameOnTheWireWhenItsDecoderCrashesReachesTheNewOne`
  (`probes.diff`) passes at `3b1d81a37` and fails on the mutant (`dead:10,live:`): the code is right. Folded into EXACT-DECODER-HANG.
* **m2: an exact decoder that never came up strands its frames.** A crash before `ready` goes to `lose`, which returns
  (the exact decoder is not in the pool) after `d.ready()`; `askExact` then posts to it. Probe `reviewExactNeverUp` fails at
  `3b1d81a37` (measured, stand-in). How a reader meets it is theory: the decoder worker's script failing to load, which takes
  the view's decoders too. Folded into EXACT-DECODER-HANG as its "ruled out if".

ready to merge: claude/exact-decoder-kept, 3b1d81a37
