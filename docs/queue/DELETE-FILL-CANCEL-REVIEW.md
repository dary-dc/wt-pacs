state: started
started: 2026-12-06 10:06 UTC
heartbeat: 2026-12-06 10:09 UTC
by: jSF48fEY
outputs: findings in this file; nothing merged
## Resume
Read the product diff (cbe09b522) and the ported node tests; node tests green on 2bb2bfe76; mutants run by hand (downloader.test,
av1.test, consumer.test). Found so far: aFillOfKeptFramesAsksNothing no longer kills its own named mutant (addToFill ignores the
cache): killed on abc59e2c7, survives on 2bb2bfe76. Stale `gen` left in 7 test and rig files. Next: build the WASM transport
(client/transport/wasm/build.sh, wasm-pack 0.15.0), run scripts/gate.sh on the tip in a worktree, the browser rig's chain check and
index -1 mutants, then write findings here.
