# OVERTAKEN-FALLBACK-NO-EFFECTS-REVIEW: findings (2026-12-27, blind)

Reviewed: `claude/overtaken-fallback-no-effects` `e7741e8b71` (PR 1051), against its parent `5002d55a3` and a scratch merge onto
`claude/release-gather-13` (`e9c0f49dcb`, not pushed; clean).

Fixtures (all runs): a cloud container, Node 22.24.0, the suite's stand-in transports and a fake `navigator.connection`.
Behaviour and order only; no time is quoted.

## Claims rerun (measured)

* The diff is what the brief decided: one line in `dialEither` (`if (ep !== epoch) return next;` after the fallback's connect,
  before the flip and `remember`), the new test, `docs/lines/client.md`. Nothing else changed.
* `client/transport/downloader.test.mjs` at `e7741e8b71`: green, three runs.
* The new test on the parent's `downloader.js` (byte-identical to the fix with the line dropped, so this is also the worker's
  mutant): 2 checks fail, `{"kind":"carrier","overWebSocket":true}` and dials `quic,quic,tcp,quic,tcp`.
* A second mutant (the line moved after the flip, so the flip runs and only `remember`/the probe are skipped): the same 2 fail.
* All 30 `client/**/*.test.mjs` exit 0 at `e7741e8b71` and on the scratch merge, including the tests of a first dial's
  fallback, a remembered host and its two ways back, a re-dial's fallback not remembered, and the probe.
* `scripts/comment_budget.sh`: ok. Line doc 12 288 bytes on the branch and on the merge.
* Not run: `scripts/gate.sh --quick --brief` stops at its prerequisites (no `transport_wasm_bg.wasm` in the container;
  `gate.log`). CI does not run on a PR outside `claude/release-v0`.

## Read (theory)

* `dialOnce` closes the overtaken session (`if (ep !== epoch) return void next.close()`), and `connect` re-dials on
  `OVERTAKEN`: the early return leaks nothing.
* Simpler form: none. Form (a) is one line; form (b) would wrap two lines in a test for the same behaviour.
* m1 (minor, no fix row): an overtaken *first* dial whose WebSocket fallback lands now neither remembers the host nor
  starts the probe; before, it did both. Consistent with the brief (a reading from a network that changed mid-dial
  is not acted on), but a first dial overtaken this way leaves the host unremembered for the page's life, since the
  next dial is not `first`. Stated so the owner knows; not a defect.
* m2 (wording): the line doc dropped a full stop at the end of its `12-25` line.

Blockers: none. Ready to merge: `claude/overtaken-fallback-no-effects`, `e7741e8b71`.
