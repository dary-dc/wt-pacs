state: done
started: 2026-12-24 13:20 UTC
heartbeat: 2026-12-24 14:00 UTC
by: 2bKsTQtB
outputs: ready to merge: claude/server-bound-address 7145fc00b (PR 817); gate run 51594217656 on claude/release-server-bound-address

## Plan

Decided by the brief: a blind review of PR 817 (`claude/server-bound-address` 7145fc00b) against its brief and plan.
1. Read the diff against its merge base with `claude/release-v0`; list every file touched, flag any outside the brief.
2. Form: is `BoundServer::bind`/`local_addr`/`serve` the simplest split? Look for a simpler one (e.g. a free function
   returning `(SocketAddr, impl Future)`); a blocker only if the simpler one is clearly simpler and removes code.
3. `main.rs` behaviour: same flags, same banner bytes for a nonzero port, same exit; `run_server` = bind then serve.
4. Probes: grep the branch for every bind-then-drop of a port (`TcpListener::bind`/`UdpSocket::bind` on `:0` then a number
   passed on) in `client/native`, `lab/switch-client`, `server/tests/probe.rs`; the server's own fixture is SERVER-TEST-PORTS's.
5. Rerun the claims: series-server, native-client and switch-client tests; redo the two port-0 mutants and the banner mutant.
6. `--websocket` with port 0: read what TCP binds and check the claim. Line doc size on the merged scratch tree.
7. CI's gate on the PR's head, read. Ends "ready to merge: branch, commit" or fix rows + review rows appended.

## Resume

2026-12-24 13:55 UTC: gate run 51594217656 still: lab and product jobs running. Next: read them.
2026-12-24 13:36 UTC: gate run 51594217656: deploy, parts, native green; lab and product running. Next: read them; green -> done ready to merge.
2026-12-24 13:26 UTC: findings.md pushed, no blocker so far. Waiting on gate run 51594217656 (claude/release-server-bound-address at 7145fc00b): gh api repos/dary-dc/wt-pacs/actions/runs/51594217656. Green: done, ready to merge. Red: read the failing step.
2026-12-24 13:24 UTC: tests rerun (169/17/25 pass), 3 mutants killed, banner at a fixed port identical to base (with and without --websocket), line doc 11543 B. No CI had run on 7145fc00b: pushed it as claude/release-server-bound-address per §Merges. Next: read that gate run (gh api actions/runs?head_sha=7145fc00b...), then done.
2026-12-24 13:21 UTC: diff read (8 files: server.rs BoundServer, banner port, probe.rs banner port, native/switch-client tests, line doc). Next: rerun series-server/native/switch-client tests in /tmp/wt-sba (worktree of 7145fc00b), redo mutants, websocket port-0 check, line-doc size on merged tree, CI read.
2026-12-24 13:20 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/server-bound-address`, `7145fc00b` (PR 817, into `claude/release-v0`).
Form: `BoundServer::bind` / `local_addr` / `serve`, with `run_server` = bind then serve; no simpler form found (a free function returning the address and a future carries the same state). Nothing outside the brief changed.
Measured (behaviour only, loopback, cloud container, `us_cine_smoke`): series-server, native-client 17 and switch-client 25 tests pass. Three mutants redone and killed: the address read back as the asked port 0, the WebSocket on the asked port (the new test fails), the banner naming the asked port (all 5 probe.rs tests fail; the author recorded 3).
`main.rs` unchanged in behaviour: the binary's banner at a fixed port, base against PR, with and without `--websocket`, is identical but for timestamps. With `--port 0 --websocket`, TCP takes the QUIC endpoint's port and both URLs name it.
Probes: both in-process ones are gone; the server's own fixture's are SERVER-TEST-PORTS's, already queued.
CI: no gate had run on the PR's commit (a PR into `claude/release-v0` gets none), so it was pushed as `claude/release-server-bound-address` per §Merges: gate run 51594217656 is green in every job. Line doc 11 543 bytes on the merged tree.
Minors (no fix row): m1 `server/README.md`'s flow still names only `run_server`; m2 two doc comments repeat one sentence. `docs/queue/SERVER-BOUND-ADDRESS-REVIEW/findings.md`.
No line doc changed: a review adds no commit to the branch under review.
For the owner, in plain words: the change lets a test start the server on any free port and ask it which one it got, instead of guessing a free port and hoping. I checked that running the server for real prints and does exactly what it did before, that the tests catch the change being broken on purpose, and that the full automatic check passes. It is ready for you to merge.
