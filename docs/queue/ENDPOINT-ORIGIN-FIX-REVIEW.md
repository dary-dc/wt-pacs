state: done
started: 2026-12-06 04:06 UTC
heartbeat: 2026-12-06 04:27 UTC
by: AYLiSu1Q
outputs: findings here and in PR 499's body (§Review of the fix); the reproduction docs/queue/ENDPOINT-ORIGIN-FIX-REVIEW/run.sh and wt.cjs; not merged (RELEASE-V0-GATHER carries the branch)
## Resume
Done 2026-12-06 04:27 UTC. Nothing to resume. No blocker: RELEASE-V0-GATHER may carry claude/endpoint-origin at f865dfd5f.

## Result

Read `claude/endpoint-origin` `f35ed571e..f865dfd5f` (4 commits) blind against the review's B1 and m1-m3. **No blocker; B1 closed.**

* **B1 closed, both wires** (*measured*: release build, one container, loopback, `us_cine_smoke` as both series, headless Chromium 158, 127.0.0.2 standing in for the laptop; `run.sh`). With `DIAL=127.0.0.2 scripts/demo-pair.sh`, WebTransport from the pages `http://127.0.0.1:8765` and `http://localhost:8765` (the script's own host) to both servers: **open** (4 of 4); from a page on `http://127.0.0.3:8799`: refused, "Opening handshake failed.", logged `origin not allowed` (2 of 2). Raw WebSocket upgrades with `Host 127.0.0.2:4435` to a twin started with the script's arguments plus `--websocket`: Origin `http://127.0.0.1:8765` and `http://localhost:8765` → 101; `http://127.0.0.2:8765` and `https://evil.example` → 403. **With the fix reverted** the same run gives the two loopback pages refused on every server (WT 6 of 6 refused, WS 403), which is B1. This measures over WebTransport what the fix row left *derived*; not run on a phone. `frame-copy.mjs` starts its pair through the script and its page is on 8765 (8790 only receives posts), so it is covered.
* **The test fails without the fix**: `scripts/demo-pair_test.sh` with `0f803e5ae` reverted: 4 FAIL lines, exit 1; with it: ok.
* **Nothing else changed**: the diff since `f35ed571e` is `demo-pair.sh`, its test, `origin.rs` (m2, m3), a test's doc comment (m1), `docs/WIRE.md` and `docs/lines/release.md`. m2 and m3 mutated here: the default-port check dropped, `http`'s default port dropped, the list's compare made exact: 3 of 3 killed.
* **Gate**: `scripts/gate.sh --quick` at `f865dfd5f`: 57 steps, exit 0, no `origin not allowed` in its log (after `cargo install wasm-pack`, `client/transport/wasm/build.sh`, the two fetch scripts and `pip install xxhash numpy`). Skipped by name: the ingest build's steps, nginx, Firefox, lavapipe, the fetched stacks, the decoders' rebuild. Server suite 157 + 7 + 1.
* **n1** (minor): with `BIND` unset the list carries `http://127.0.0.1:8765` twice; harmless.
* **n2** (minor, *measured*): dropping `http://${BIND}:8765` from the list survives the test, which runs with `BIND` unset; a phone path with `BIND` set and `DIAL` different is not tested. Not a blocker.

**For the owner, in plain words.** The earlier change made the server accept a web page only if the page came from the same address the page connects to. The phone setup breaks that on purpose: the phone opens the page as "itself" (127.0.0.1, through the USB cable) but connects to the laptop's network address, so the server said no. The fix has the demo's start script tell both servers which page addresses to accept, only when the two differ. I checked it in a real browser this time, not only by reasoning: with the fix, the browser's connection from the phone-style page opens on both servers and a page from anywhere else is still refused; with the fix taken out, the phone-style page is refused again. The new test fails without the fix, and the whole quick gate is green. Nothing is merged; the release-gathering row takes the branch.
