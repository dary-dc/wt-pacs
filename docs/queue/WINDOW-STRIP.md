state: started
started: 2026-12-03 15:10 UTC
heartbeat: 2026-12-03 15:19 UTC
by: 1xLRC1am
outputs: claude/window-strip a8c25caf1 (from claude/eval-release c5b811b9b)
## Resume
Done: the strip built and unit-tested (16 mutants of the new tests, all killed); the viewer check `--strip` and a strip
step at the end of `--tabs` (on demand, the rest kept); lab/window-strip/time.mjs (arms A, A2 parent c5b811b9b with this
branch's lab/viewer/levers.js copied in, B off, S on; fill and asks; the 25/s sawtooth); README and glossary.
Next: builds finish (wasm pkg, series-server); run check.mjs --strip (+ --window v0, --fill 0) and --tabs; run time.mjs
(PARENT=/home/user/parent, worktree at c5b811b9b); rows to lab/window-strip/rows/; line doc; gate; pr-body.md.
## Result
