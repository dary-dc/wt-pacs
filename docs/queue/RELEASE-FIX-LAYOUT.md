state: started
started: 2026-12-01 16:46 UTC
heartbeat: 2026-12-01 16:48 UTC
by: XvvSbqY6
outputs: `claude/release-fix-layout` `820e9b3e2`
## Resume
Done: test (fails on parent 1fdb51eb7, both directions), fix in `client/decode/av1.js` (`group`), three mutants each
fail; pushed `820e9b3e2` on `claude/release-fix-layout`. Next: time interleaved (route cost per frame, parent vs fix),
gate, draft PR into `claude/eval-release`, `docs/lines/` update. Commands: `node client/decode/av1.test.mjs`.
## Result
