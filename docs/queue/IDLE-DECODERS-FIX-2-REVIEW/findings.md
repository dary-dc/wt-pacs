# IDLE-DECODERS-FIX-2-REVIEW: findings

Blind review (wrote none of the work) of `b89f93e58` on `claude/idle-decoders` (draft PR 646), 2026-12-22, against
`docs/queue/IDLE-DECODERS-FIX-REVIEW/findings.md` B1, m1, m2. Verdict: **ready to merge: claude/idle-decoders, b89f93e58**. No blocker, no minor.

* **Scope**: `b89f93e58` alone changes `client/transport/downloader.js` (one clause in `idle()`, one `clearTimeout` dropped
  from `dispatch`, one doc line), its test (three tests), the page's §The settings and scope, one line of `docs/lines/client.md`.
  Nothing else. Later commits on the branch (`832e5840c`, EXACT-DECODER-ON-ASK-FIX) touch none of these files and are not judged here.
* **Suite** (container, pass/fail only): `node client/transport/downloader.test.mjs` green at `b89f93e58`; 28 client `*.test.mjs` node suites exit 0; comment budget ok.
* **Mutants redone here**, each fails exactly the new test named:
  * B1 reverted (`&& !holdsAGroup(d)` removed): "frame 1 late past idleDecoderMs is decoded (2 decoders, decoding , failed 1)".
  * m1, the timer's `if (!idle()) return` removed (with `dispatch`'s `clearTimeout` already dropped): "a frame queued inside idleDecoderMs is decoding past it (ended)".
  * m2, `count = cfg.decoders`: "the next frame starts 1 new decoder and is decoded (2 new)".
* **Simpler form**: one guard kept, as the finding asked; `endPoolWhenIdle` clears the timer itself, so a stale timer only rechecks. The B1 clause reuses `holdsAGroup`, which also covers a continuation held in `order` (the finding's theory case).
* **Page**: the correction dated in place, the rows' `groupLength` 1 named as unchanged; the group case "shown by test only" in its scope. Right.
* **Gate**: `scripts/gate.sh --quick --no-browser` stops at its prerequisite `client/transport/wasm/pkg` (wasm-pack absent; not installed by rule): `gate.log` here. Not run: the TS-built suites, the browser steps.
