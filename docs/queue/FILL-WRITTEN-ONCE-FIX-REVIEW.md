state: done
started: 2026-12-22 21:58 UTC
heartbeat: 2026-12-22 22:02 UTC
by: FZ7jsiaF
outputs: claude/fill-written-once a86e91d9b ready to merge (PR 667, not merged); docs/queue/FILL-WRITTEN-ONCE-FIX-REVIEW/findings.md

## Resume

2026-12-22 21:59 UTC: 2026-12-22 21:59 UTC: claimed; reviewing claude/fill-written-once a86e91d9b against de4f1f7bc: tests, mutants, WIRE.md claims; next findings.md in docs/queue/FILL-WRITTEN-ONCE-FIX-REVIEW/
2026-12-22 21:58 UTC: claimed. Next: the brief.

## Result

Ready to merge: `claude/fill-written-once`, `a86e91d9b` (PR 667, draft, not merged), once the merged tree's gate runs green (no container here builds the WASM client).
* B1 closed: the new downloader test fails on `de4f1f7bc`'s code (runs `[[0,7],[10,17],[12,17]]`) and with the guard cut to `filling` or `true`; passes at `a86e91d9b`.
* M1 closed: WIRE.md's older-client clause read against the base: TS ignores the op, WASM's control reader stops at it, native ends its session.
* m1 closed: the native test fails with the `FillEnded` arm removed or turned to `return`; 17 pass.
* Nothing else changed; consumer and cache tests pass; comment budget ok.
* n1 (minor, no fix row): either half of the guard alone passes every test; by reading, a late message always names `(to, to)`, where the halves agree.
* Not run: the gate past its prerequisites (log in the status dir), WASM build, browser steps.
For the owner: the fix makes the client check that a "the fill ended" message is about the run it is waiting on before acting; a stale one no longer cancels the next run, so frames in flight are not sent twice. The wording on older clients is now right: only the default TypeScript page ignores the new message; an older WASM page stops hearing refusals and an older native client disconnects. Whether the server may meet those older clients remains your call.
