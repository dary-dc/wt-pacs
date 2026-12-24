state: done
started: 2026-12-24 03:13 UTC
heartbeat: 2026-12-24 03:16 UTC
by: cpxLsdeX
outputs: claude/painter-restored-limits 0b9e372e2, draft PR 800

## Resume

2026-12-24 03:16 UTC: 0b9e372e2: fix, test, line doc pushed; draft PR 800 into claude/release-v0. Next: done.
2026-12-24 03:15 UTC: ad5196b11: limits read in prepare(), test 3 in paint-worker.test.mjs (mutant: limits in start fails with M1's message). Next: gate --brief, line doc, draft PR into claude/release-v0.
2026-12-24 03:13 UTC: claimed. Next: the brief.

## Result

Done by plan (1): the texture and viewport limits are read in `prepare()`, which `start` and the restore both run; `start`'s lost-context check stays before it. One line moved, nothing added (`client/paint/paint-worker.js`, ad5196b11).
Test (behaviour, Node stubs, a Proxy WebGL2 context; no GPU): in `client/paint/paint-worker.test.mjs`, a context lost at start and then restored paints a 2 × 2 frame without error. Mutated by reading the limits in `start` again (the base's code): it fails with "a 2 × 2 frame is over this GPU's largest texture, 0 pixels a side", M1's message.
Found on the way: the module keeps its limits between starts, so the mutant first survived behind the earlier live-start test; the new test runs before any live start, and its doc comment says why.
Gate: in this container it stops at its prerequisites (`wasm-pack` absent; not installed, by the procedure). The paint and view tests (voi, paint-worker, view-worker, view, depth-cut, controller) and the comment budget ran by hand, all green: `docs/queue/PAINTER-RESTORED-LIMITS/gate.log`. CI's gate on PR 800 is the full run.
Merged in a scratch tree onto `claude/release-v0`: no conflict, every line doc within 12 288 bytes (client.md 12 276, trimmed by four PR-table wordings).
Not measured: whether Safari restores a context lost before its first paint.
Outputs: `claude/painter-restored-limits` 0b9e372e2, draft PR 800 into `claude/release-v0` (based on #797's branch, so it carries #797's change too).
For the owner, in plain words: if the browser took the graphics context away just as the viewer started and later gave it back, the viewer used to refuse every image, claiming each was too big for a graphics card of size zero. Now the viewer reads the card's size again whenever it gets the context back, so images draw after the return. Nothing changes when the context is never lost. Nothing to decide; PAINTER-RESTORED-LIMITS-REVIEW is next.
