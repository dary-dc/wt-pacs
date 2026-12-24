state: done
started: 2026-12-24 02:49 UTC
heartbeat: 2026-12-24 02:57 UTC
by: f7HF9Vqj
outputs: claude/painter-start-lost, 7145610c8, PR 797

## Resume

2026-12-24 02:52 UTC: 7145610c8 pushed, draft PR 797 into claude/release-v0; line doc 12 281 bytes. Next: commit gate log, wait for CI gate, done.
2026-12-24 02:50 UTC: 1991d9d33 pushed: fix, test (mutated: reverts to the spread TypeError), gate step, README, line doc. Next: gate --brief, draft PR into claude/release-v0, done.
2026-12-24 02:49 UTC: claimed. Next: the brief.

## Result

Fixed by plan (1): `start` in `client/paint/paint-worker.js` checks `gl.isContextLost()` after `getContext` and throws "the WebGL2 context was lost", the words `paint` uses; nothing else changed. `claude/painter-start-lost` 7145610c8, draft PR 797 into `claude/release-v0`.
Test (measured, Node stubs only): `client/paint/paint-worker.test.mjs`, added to the gate: a lost stub context (`getParameter` null) gives `lost` with that reason; a live stub gives `ready` with its renderer. Mutated: removing the check fails it with Node's form of the seen TypeError ("gl.getParameter(...) is not iterable").
Fixture and limits: stub contexts in Node, no browser, no GPU; Safari's real loss is not reproduced here (nothing on a runner, as the brief says).
Gate: the full `scripts/gate.sh --quick` stops at its prerequisites here (no `transport_wasm_bg.wasm`; building it needs `wasm-pack`, not installed), log at `docs/queue/PAINTER-START-LOST/gate.log`. The gate's 35 client unit-test commands were run by hand: all pass; comment budget ok; line doc 12 281 bytes, branch at `claude/release-v0`'s tip. No CI runs on this PR (gate.yml does not fire for PRs into `claude/release-*`).
Line doc: `docs/lines/client.md` §PRs gains #797; some dates shortened to keep it under its size limit.
For the owner, in plain words: when Safari threw away its graphics context before the first picture, the viewer showed a JavaScript error where the graphics card's name belongs. It now says "the WebGL2 context was lost", the same message a loss gives later. Nothing changes when the context is fine. Nothing for you to decide; the review row is next.
