# KEPT-PASS-ON-NEED-REVIEW: findings

Blind review, 2026-12-22 19:47–20:05 UTC, session eP9EnDGY (the row was written by VKAe4mHy). PR 642, `claude/kept-pass-on-need` at
`170fe89bb` (parent `claude/release-v0` `55da266aa`; `claude/release-v0` now at `524e57ed0`, no `client/` change since the parent, merges
without conflict). Read against the brief (a), WASTE-CLIENT-REVIEW M1 and the row's protocol.

## Measurement (*measured*, recomputed)

* The protocol `d2d507d79` was pushed 16:43:06 UTC; the counted run is 16:52–17:03 (`rows/run.log`), its rows first pushed in `cc9a88b8b`
  at 17:03:56. `page.md` is unchanged after the run.
* `python3 -I read.py rows` over the pushed rows reprints `read.txt` byte for byte. 5 count rounds and 7 timing pairs an arm, the arm
  order from `random.Random(seed)` in `run.sh`; every round shown and filled.
* Each prediction holds: cold `owed` 810 776 → 600 (≤ 20 % predicted); cold `serveKept` inclusive samples 536 → 1 (≤ half); reopen
  `owed` 808 216 both (±20 %); frames, decodes, reads equal. The slowdown rule (median > 10 % **and** slower in ≥ 5 of 7) is met by no
  cell: reopen first picture 1.104 in 4 of 7, reopen fill 1.027 in 5 of 7.
* The claims stay inside the fixture (one 600-frame 512² 12-bit lossless HTJ2K CT-like series, loopback, a 4-core container, headless
  Chromium, default preset).

## Code (*measured* where a test ran, *theory* otherwise)

* Tests rerun on the branch: downloader, consumer, cache, controller, window, voi, list, htj2k, decoder all pass.
* Mutants redone, each against the branch's test file: the parent's `downloader.js` (S11: 120 200 looks); `enqueue` → `push` (S12);
  no `keptForWant = true` in `setWant` (an existing test: the kept head dispatched before the queued fill frames); no `forWant` term in the recompute (S14); always pass (S11) — each fails.
  Two of mine: the `queued.sort` removed fails an existing test (the reversed want's order); the `toCache` flag line removed survives,
  as the row declares.
* The flag's soundness, read: `order` grows only in `setWant` (sets the flag) and in `unqueue` (inside the pass, before its
  recompute); `cache.has` turns true for a frame of `order` only by `toCache` (sets it) — `keepAhead`'s frame is not in `order`, so
  the untested line covers `keep` after a decode whose frame a new want put back in `order`. `cache.has` is a closure, safe unbound.
  The listing loads before `cache` is set (`openCache` awaited); a want before then keeps the flag true.
* Nothing outside the brief in code: `decodeAt` (a Map) and `enqueue` are what (a) needs to drop the per-event sort; the beyond-take
  queued frames are now in the want's order rather than arrival order (a deliberate change, documented in §11.17, frames equal).
* Simpler form looked for: none found that keeps M1's re-rank and the §11.16 bound with less.

## Minor (no blocker)

* m1. `page.md` says "Written 2026-12-22 17:15 UTC"; its commit is 16:43. A stamp slip; the commit time is what proves the order.
* m2. `rows/run.log` holds two `ENOTEMPTY` errors from removing a temp browser profile; every round's rows landed, but the result
  does not mention them.
* m3. The result says "CI runs the full gate": `gate.yml` runs on pushes to `claude/release-*` and PRs into `main`, `claude/unified`
  and others, not on a PR into `claude/release-v0`; the browser steps first run after a merge. Here `--quick` stops at its
  prerequisite (`client/transport/wasm/pkg/transport_wasm_bg.wasm` not built, nothing installed), as for the author; the steps
  above and comment budget, personal paths, links (the parent's same 3 unresolved) run by hand: `gate.log`.
* m4. `docs/lines/client.md` loses "All drafts; merging or closing each is the owner's." to stay within 12 288 bytes; CLAUDE.md
  states the same rule.

ready to merge: claude/kept-pass-on-need, 170fe89bb
