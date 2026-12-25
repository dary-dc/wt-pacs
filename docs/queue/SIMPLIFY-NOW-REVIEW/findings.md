# SIMPLIFY-NOW-REVIEW: findings on PR 895

Blind review (this session wrote none of the work) of `claude/simplify-now` `41a9c39d9` over `claude/release-v0` `851d5130c`
(unchanged since; the branch merges onto it with no conflict, line docs within 12 288 bytes on the scratch merge). 2026-12-25.

## Rerun (cloud container, Linux x86-64; behaviour only, no time quoted)

Passed: `series-server` tests default (191), `--features lab-levers` (201), `--features telemetry` (197), the image's lab
features `-- lab_lever`; `cargo check` no-default-features and cert-compression; `fod` (7), `window-harness`;
`loopback-relay` built; `transport-wasm` `cargo check` (native target: compiles, no wasm32 build); the TS bundles rebuilt
and `dist/session.js` matching its pin, `ts/test/run.mjs`, `downloader.test.mjs`, `consumer.test.mjs`; the four `tsc`
checks; comment budget; the arms' patches apply; the server absence check. Not run: the browser rigs, the wasm32 build,
the decoders' rebuild, the lab scripts the gate does not run. CI: no check run on `41a9c39d9`.

## Mutants

The author's, redone, each seen to fail: `reaskOwed` dropped from `recycle` (`aRecycleAsksOnlyWhatIsOwed`); the
WebTransport opening ask read as `None` (`an_opening_ask_is_served_behind_the_accept`); `address_with_ask` writing `to-from`
and any `X:` prefix read as `fill:` (`an_opening_ask_reads_back_as_written`). Mine: no `?` split in `ask_in_address`
(fails); the WebSocket's opening ask `None` (fails, `an_opening_ask_rides_the_websocket_upgrade`); `owedAsks` counting
arrived asks (fails); **`issueFill()` dropped from `recycle()` survives** (B2); the last `ask=` read instead of the first
survives (m2).

## Blockers

* **B1. `--hold-sessions` removed against the owner's word.** The owner's paragraph under SIMPLIFY-NOW (12-25): "Step 4
  removes `--fill-resumes-after-asks` alone; `--hold-sessions` stays while the browser's phone arm is owed." Commit
  `e20ce657d` removes both. Its fix is already queued: SIMPLIFY-NOW-REST step (1).
* **B2. The remainder a recycle issues is no longer claimed by any test.** The removed rig clause
  `aSessionNearItsBudgetIsReplaced` claimed, with no ask owed, "the new session is asked for the remainder and nothing
  that arrived" (`stream_frames 3-5`). Its replacement `aRecycleAsksOnlyWhatIsOwed` owes two asks at the change, so its
  `2-3` fill comes after the asks land, not from `recycle()`'s `issueFill()`: that call dropped, the whole suite passes.
  The same test with the asks taken out passes on the code and fails on that mutant (`fills` empty, frames `0,1`): run
  here, not committed. `docs/ARCHITECTURE.md` §Recycling before the stall says the test "holds the two claims the removed
  clause made"; it holds the asks' half. Fix: a no-ask case in that test (or a second check in it), the mutant seen.

## Minors

* m1. `docs/defaults.md:32` points the opening ask at `server.rs:390`; it is `server.rs:381` at the tip.
* m2. `ask_in_address` reads the first `ask=`; no test claims first over last (no client sends two). One address with two
  in the fod test closes it.
* m3. `scripts/settings-owners.txt` on `claude/code-the-product-runs` (PR 858) lists `--stall-after-bytes`,
  `--opening-ask`, `--hold-sessions`, `--fill-resumes-after-asks` and `recycleAtBytes`, some as owned by SIMPLIFY-NOW;
  whichever of 858 and 895 lands second keeps that list true.
* The relay's own test went with its parser; its read is now `fod`'s, tested there, and its encoding `fod::encode_fod_msg`,
  the same `[4B LE len][JSON]` framing as its removed `fod_framed` for this message. Nothing to do.

Nothing a client sends was found removed but `--hold-sessions` (B1): no sender of `ask=frame:`, `recycle=`,
`recycleAtBytes`, `--stall-after-bytes`, `--opening-ask false` or `--fill-resumes-after-asks` in `client/`, `lab/`,
`scripts/`, `.github/` at the tip, nor new on any branch pushed since 12-15 (the stale tool branches' `lab/dial-deadline`
is a harness removed at `e0dd6d4fb`). Every hunk maps to a step of the brief or to a doc that names a removed piece.
