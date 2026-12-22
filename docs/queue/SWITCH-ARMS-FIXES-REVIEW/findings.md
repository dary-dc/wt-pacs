# SWITCH-ARMS-FIXES-REVIEW: PR 602, `claude/switch-arms-fixes`, read blind

*2026-12-22, by a session that wrote neither PR 583, PR 590 nor PR 602 nor the advocates' page. Read from the code and run on the
fake transport in this cloud container (node 22.24.0): **source** = code at the commit named; **run** = run here; **theory** = not run.*

**Verdict: no blocker. Ready to merge: `claude/switch-arms-fixes`, `ecd39bce5`** (the code commit). The branch tip `90e692e50` adds a
line-doc row that conflicts with `claude/lab-tools` (`20fbb0c42`) in `docs/lines/transport.md`, and the row cannot be added there as
written: `claude/lab-tools`'s file is 12 265 bytes, 23 under the gate's 12 288 limit (run). Merge `ecd39bce5`; whoever merges writes
PR 602's line-doc row within the limit (m3).

## What was checked

1. **The page's three faults, against `41066cd87`** (source). `networkChanged()` there calls `lost(true, {idle: true})` or
   `startRecycle()` on every `change` and every `online`, with no read of `navigator.connection.type`: confirmed. `lost()` returns
   `false` while `session` is `null`, which `resume()` sets before its dial and keeps through its `sleep(deadlines.redialMs)`, so a
   change during that sleep is dropped: confirmed. `startRecycle()` is `recycling ??= recycle()…`, so a change during a recycle's
   dial is dropped: confirmed. The failed dial's `catch` awaited `followTransportFile()` before `throw e`, so the read sat in front of
   `resume()`'s sleep: confirmed. The same file at `claude/lab-tools` `e305829c4` is byte-identical to `41066cd87`'s (run: `diff`).
2. **The four mutants, redone** on `ecd39bce5`'s tree (run), each killed by the test the page names:
   every event acts (`moved = true`): 4 checks fail; `none` counted as a network: 2 fail; the gate on `redial` only: 2 fail
   (`recycle`'s); the read awaited (`async (e)` + `await`): 1 fails. Two more of my own, both killed: `linkType` never updated
   (1 fails); the unknown-type fallback removed (the four existing change tests fail, so the lab's emulated `change` keeps acting).
3. **`O` and `follow=always` unchanged** (source). With `networkChange` unset `networkChanged()` still only calls `watch()`; the
   read before a dial (`!cfg.transportFileOnFailure`, `openSession()`'s first line) is untouched; every pre-existing test passes.
4. **Nothing outside the brief** (run: `git diff --stat`): `client/transport/downloader.js` (+11 −5), its test, `docs/lines/transport.md`.
5. **On the merged tree** (`ecd39bce5` merged `--no-ff --no-commit` into `claude/lab-tools` `20fbb0c42`, no conflict; run): the 30 node
   tests the gate runs that need no build pass; the comment budget passes; every line doc is within 12 288 bytes. **Not run:** the
   gate's first step (`require_transport_wasm`): `client/transport/wasm/pkg/transport_wasm_bg.wasm` is absent and this container
   has neither `wasm-pack` nor the `wasm32` target, which would have to be installed (the procedure forbids it); the four node
   steps that need the TypeScript build (`client/transport/ts/test/run.mjs`, `lab/client-telemetry/test/{run,session}.mjs`,
   `client/contract/run.mjs`), none of which imports `downloader.js`'s change; the browser steps; any CI.
6. **The simpler form, looked for.** `moved = type === undefined || (type !== linkType && type !== "none")` is one expression
   over one remembered value; a listener-side gate would need the same state. `void followTransportFile()` is the smallest form of
   "not awaited", and `followTransportFile()` already swallows every error, so no rejection goes unhandled (source). None simpler found.

## Minor findings (no blocker)

* **m1** (theory) `type === "unknown"`, a value Chromium's `NetworkInformation.type` can report, is treated as a known type: a
  run whose `type` stays `"unknown"` would act on no `change` at all, not fall back to every event as `undefined` does. The phone's
  C2 rows (`observe.js`'s `link.type`) show the value; if it reads `unknown`, the result must say the option did not act, not that
  it lost. A one-word fix (`type === undefined || type === "unknown" || …`) is the option alone, if wanted.
* **m2** (theory) A move that keeps the type (Wi-Fi to another Wi-Fi without a `none` between) or a loss seen only as `offline` /
  `online` with no `change` is no longer acted on. Outside the cell's Wi-Fi ↔ cellular switch, so not a fault for the round; the
  result should not generalise past that switch.
* **m3** (run) The line-doc commit `90e692e50` conflicts with `claude/lab-tools` and the conflicted `transport.md` is 13 981 bytes
  as it stands with both sides, over the gate's 12 288. The code commit merges cleanly.
* **m4** (source) The new comment in `networkChanged()` points at `docs/queue/SWITCH-ARMS-ADVOCATES/page.md` on `claude/work-ledger`,
  a queue row's name in client code (`CLAUDE.md` §Names, §Comments: the pointer belongs in `docs/`). Move it to
  `network-change.md` §7 when that evidence records the advocates' reading; not worth a row before the phone sitting.

## For the owner, in plain words

Someone who wrote none of it checked the three fixes made so the phone's network-switch comparison is fair. The faults the fixes
answer are real in the old code, every test that should catch an undone fix does catch it, the default behaviour and the other
option are untouched, and the fix touches only the one file it should. The code is ready to go into the lab build. Two small
cautions for reading the phone's results: if the phone reports its connection type as "unknown", the two reacting options will
not react at all, and the fixes only notice a move between different kinds of network (Wi-Fi to mobile and back), which is the
switch being measured. The branch's note in the line document clashes with newer notes and would push that file over its size
limit, so only the code commit should be merged, and the note written short by whoever merges.
