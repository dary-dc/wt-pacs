state: started
started: 2026-12-03 18:46 UTC
heartbeat: 2026-12-03 18:51 UTC
by: Xz9xXfPH
outputs: (pending) findings here
## Resume
Done so far (not pushed beyond this file): check.mjs --strip run 11 times on 2a2e071cf (3 spurious FAILs, the check measuring a frame before the
bar's second resize; 40 samples at 50 ms show the line settled at the bar every time); both of the fix's mutants killed; N2 and N1 mutants killed
(N1 by --tabs); shots at phone and 1280 for 2a2e071cf and c0c6eab18. Next: gate --quick on 2a2e071cf (running), then the findings.
Rebuild: git worktree add /tmp/ws origin/claude/window-strip; cargo build --release; 200 copies of client/contract/frames/grey-16.j2c packed by
pack-series; NODE_PATH=$(npm root -g) node client/viewer/check.mjs --series s.sbnd --decoder htj2k --strip [--fill 0|--window v0].
## Result
(pending)
