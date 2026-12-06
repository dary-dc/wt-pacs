state: done
started: 2026-12-06 03:10 UTC
heartbeat: 2026-12-06 03:38 UTC
by: kh31dDok
outputs: claude/endpoint-origin f865dfd5f (a20f02c6f failing test, 0f803e5ae fix, f85a44eaa m1-m3, f865dfd5f docs); draft PR 499 into claude/release-2026-12-07, body docs/queue/ENDPOINT-ORIGIN/pr-body.md §Fix added; not merged
## Resume
Done 2026-12-06 03:38 UTC. Nothing to resume; ENDPOINT-ORIGIN-FIX-REVIEW is due.

## Result

* **B1 closed where the mismatch is made** (*measured*): `scripts/demo-pair.sh` passes `--allow-origin` for `http://${BIND}:8765`, `http://127.0.0.1:8765` and `http://localhost:8765` to both servers whenever `DIAL` differs from `BIND`; with them equal nothing is passed and the same-host default holds. The server's default is not widened. `lab/viewer/frame-copy.mjs` goes through the script; no other harness in `lab/`, `scripts/` or `client/viewer/` serves a page on one host and dials another (searched).
* **Test first**: `scripts/demo-pair_test.sh` asserts both servers' arguments under `DIAL=10.9.8.7`; 4 FAIL lines before the fix (`a20f02c6f`), 2 with `localhost` dropped (mutant), ok after.
* **Reproduced** (release build, one container, loopback, `us_cine_smoke`, raw TLS WebSocket upgrades with the script's arguments plus `--websocket`, 127.0.0.2 standing in for the laptop): `DIAL=127.0.0.2`: Origin 127.0.0.1:8765 and localhost:8765 → 101; 127.0.0.2:8765 and evil.example → 403. `DIAL=BIND=127.0.0.1`: 127.0.0.1:8765 → 101, the rest → 403. WebTransport: same function on `:authority` (*derived*, no phone run).
* **m1** doc comment names the unchecked WebTransport status; **m2** `--allow-origin` refuses a scheme's default port, tested and mutated; **m3** one case-insensitive compare, the uppercase case kills the exact-compare mutant.
* Server suite green (157 + 7 + 1); comment budget ok; `scripts/gate.sh --quick` at `f865dfd5f`: 57 steps, exit 0 (this container needed `cargo install wasm-pack`, `fetch_openjph.sh`, `fetch_xxh3.sh` and `pip install xxhash` first; skips as named in the PR body).

**For the owner, in plain words.** The new rule lets the server talk only to a web page served under the same name the page connects to. Our phone setup breaks that on purpose: the phone loads the page as "this phone" (127.0.0.1, through the USB cable) but connects to the laptop by its network address, so the review saw the server refuse it. Rather than loosen the rule for everyone, the script that starts the demo now tells both servers exactly which page addresses to accept, and only when the page's address and the dialled one differ; the deployment, where they always match, is untouched. A test checks this, and failed before the change. Draft PR 499 waits for its review; nothing is merged.
