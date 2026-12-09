state: done
started: 2026-12-09 00:49 UTC
heartbeat: 2026-12-09 00:50 UTC
by: cHFdYHg3
outputs: claude/transport-host-results bd42e5e59 (from claude/release-v0 4c07d34da: claude/host-exact-4434 and claude/host-first-run-fix merged --no-ff, then one docs commit), draft PR 511 into claude/release-v0; docs/queue/V0-INVENTORY.md T6, T7 and §Gaps on claude/work-ledger (f9db8da63). Nothing merged.
## Resume
Done. For TRANSPORT-HOST-RESULTS-REVIEW: the docs commit is bd42e5e59 (docs/lines/transport.md, docs/transport/network-mode.md §7,
docs/transport/design.md); every number is from the eight HOST-* status files of 12-08 on this ledger. The gate was not run
(scripts/gate.sh --quick --no-browser stops at its prerequisites: no WASM client build here); lab/host/runner_test.py 19 pass,
node --check on lab/net-client/exact.mjs and rounds.mjs, comment budget ok.
## Result
* **Folded in** (*measured*, from the rows and their blind reviews, re-read not re-run): UDP 4433 by both WebTransport clients and
  the WebSocket reached from off the host, 18 of 18 checks every frame exact; the exact server on UDP/TCP 4434 under the pair, 9 of 9
  presses exact and labelled, 9 of 9 tampered digests refused (that 4434 carried them is *derived*, not logged); T7: rootful publish
  against host networking 54 of 54 exact, the one matched pair a tie (2 768 against 2 770 ms), no cost detectable at that rate.
* **T6**: the WebSocket's fill no slower on these clean datacenter paths, reported, not decided; it waits for the cellular sitting's
  cell T. **T7**: answered for rootful publish only; rootless publish, the theory's subject, needs a host running rootless podman.
* **What the host cannot answer**: above about 50 Mbit/s, rootless publish, loss, radio, jitter, a UDP-blocked network, a device's
  paint or decode times, a field failure rate. The cellular sitting brings cells T (T6), D (T11), J, then survival H1/H2 and migration (T8).
* The two host branches merged into one branch for the gather; network-mode.md gets §7 as the result's evidence home (CLAUDE.md §Docs).
* Fixtures: one small lab host (about 50 Mbit/s up, rootful Docker), image claude/release-v0 4c07d34da, GitHub-hosted runners in US
  regions at 114-197 ms, headless Chromium on SwiftShader, usb_cine (and dbts_b1-q8-g8 with dbts_b1 for 4434), 3-6 rounds a cell.
* Open: HOST-FIRST-RUN-FIX-REVIEW's m1 (deploy/README.md never sets $WHOLE) not carried; one line for a later row.

**For the owner, in plain words**: yesterday's tests against your lab host now live in the transport documents, each number
marked as measured and with the setup it came from. In short: from GitHub's machines across the US, every way the viewer talks
to the server works through your host's ports and delivers every slice exactly, including the separate lossless server. Running
the server behind Docker's port forwarding instead of on the host's own network made no difference we could see. What these tests
cannot tell us is how things behave on a phone's real mobile link: losses, radio wake-ups, a network that blocks UDP. That is what
the cellular sitting with your phone will measure next, starting with WebTransport against the WebSocket. Nothing to decide now.
