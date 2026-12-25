# VIEWER-START-STALL-REVIEW: findings (2026-12-25)

Blind review of VIEWER-START-STALL: `claude/app-shell-tauri-arm` at `1b848dfc9`, draft PR 847 into `claude/release-v0`.
This session wrote none of it. Verdict: **no blocker. Ready to merge: `claude/app-shell-tauri-arm`, `1b848dfc9`.** Not merged (the brief).

## Checked

1. **The page before the run.** The protocol `5687b66b2` (03:39:49 UTC) is the parent of `c1926eb45` (03:40:03), the head of counted
   run 51718621527 (created 03:40:08, push, success). `c1926eb45` changes no line of the protocol, only lab code. The earlier runs at
   `f3c2659c7` (cancelled) and before are not counted.
2. **The rows.** `start-51718621527-c1926eb45/android-rows.jsonl` is byte-identical to the run's artifact `viewer-tauri-android` (`rows.jsonl`).
   Recomputed from the rows (*derived*): localhost-serial 6 timeouts in 45 visits (stock: round 4's return, round 7's first and second; snapshot:
   rounds 3, 4 and 5's first, then stopped); localhost-own 0 of 60; the plain shell 0 of 60. As the page says.
3. **The step named from the trace, not assumed.** For each of the 6 stalls (*derived* from the rows): `pending` names 1 or 2 modules,
   9 in all; the `/proc/net/tcp` rows hold, for each pending file, one connection whose server end (local port 47200) has 723 to 729 bytes in
   its receive queue, and no client end has any. From `trace.txt` (*derived*): 105 processes; the 6 that never ask `view-worker.js` are
   exactly the 6 stalls, and each lacks an `asked` line for exactly its pending files. The brief's theory (the digest check, the WebAssembly
   start) is refuted by the trace, not by assumption.
4. **The mechanism.** The quoted `task_pool.rs` `spawn` matches tiny_http 0.12.0's source verbatim; `MIN_THREADS` is 4 there.
   The host repro (`pool-host-2026-12-25/repro.rs.txt`) rerun here (*measured*, behaviour only; this session's cloud container, 4 cores):
   `6 100 0` 67 of 100 trials with a connection never answered (the page: 72); `4 30 0` 0 of 30; `6 30 50` 0 of 30.
5. **The fix and its test.** The plugin's `serve`, `tiny`, `per_connection`, `answer` and the test copied out verbatim with Tauri's types
   left out (no GTK here; `cargo test` on the plugin itself fails at `gdk-sys`): `PerConnection` passes (1 passed, 2.03 s); the two mutants
   (the test's server set to `Serial`, then `Threaded`) fail with "an answer within 5 s: WouldBlock". The runner's step *The localhost
   plugin's own test, on the runner* succeeded in run 51718621527.
6. **Only the change it needs.** The branch since `2dce165c0` touches `lab/`, `docs/` and its own workflow only: no `client/`, `server/`
   or product change, as the page argues (the page is not the cause).
7. **The simpler form looked for.** A `Connection: close` response header through the plugin's `on_request` (no fork) would free tiny_http's
   threads, but tiny_http 0.12.0 drops it (`src/response.rs` `with_header`: "ignoring forbidden headers", `Connection` first), and it closes
   only on the request's header. So replacing the server, or patching tiny_http, is the least; the ~40-line server is the simpler of the two.
8. **The plain shell at the same visits:** 60, interleaved round by round in the order seed 1225 draws, on both WebViews. Its 20 returns
   asked `?fill=0` and were refused at `viewer.js`'s start, so `verdict.py` gives it jump, scroll and back 0 of 10 per WebView: they count
   only as module graphs that finished, which is what the stall question needs; disclosed on the page as a fixture limit.
9. **No emulator time quoted as a phone's.** The page's times are the host's timeouts and the trace's clock; the plain words say no time is a phone's.
10. **Gate.** On a scratch merge onto `claude/release-v0` (`bf7b39065`, no conflict): `scripts/gate.sh --quick --no-browser --parts lab,native`
    green (`gate.log`, five steps skipped for missing tools, named there); the product part stops at its prerequisites (the WASM client's
    build, `client/transport/wasm/build.sh`, whose tools this container lacks); the branch changes no product file. Line docs within
    12 288 bytes (`native.md` 12 270); comment budget ok. **CI did not run** on `1b848dfc9` (no check run on the commit).

## Minors (none blocks)

* **m1.** `answer` sets no read timeout: a connection the WebView opens and never sends on (a preconnect) holds its thread until the app
  ends, and any method is answered as a GET. Harmless in the lab; the page's "about 40 lines" for a shipped server should add both.
* **m2.** The test would also pass on a per-connection server that answers connections one at a time (each closes after one answer), so it
  guards the pool's loss, not concurrency; enough for the claim made.
