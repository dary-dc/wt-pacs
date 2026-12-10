state: done
started: 2026-12-10 19:43 UTC
heartbeat: 2026-12-10 19:46 UTC
by: oPBz3ws1
outputs: findings here; docs/queue/TCP-WAYS-BUILD-REVIEW/mutants.txt; claude/tcp-ways 6e200dc50 (docs/lines/transport.md, one line); nothing merged, nothing run against the host
## Resume
2026-12-10 19:43 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; H3-ASK-FILL-RUN running, holding HOST-LOCK; HOST-OUTAGE-REVIEW's and HOST-ASK-QUEUE-L's input, HOST-OUTAGE's done at 19:42, moved under 20 minutes ago; this row next in table order, its input claude/tcp-ways unmoved since 19:21).
2026-12-10 19:46 UTC: done. Nothing to resume. Next: TCP-WAYS-RUN (after H3-ASK-FILL-RUN; holds HOST-LOCK), with the minors below.
## Result
Read: claude/tcp-ways 67806d92f..56282f589 (10 files) against docs/transport/delivery-prior-art.md §8.2 *The arms plan* item 2
and *The TCP ways*, and docs/queue/TRANSFER-ARMS-PLAN-REVIEW.md's m3. Fixtures: this container, Node and Python only; no browser
run, no host, no nginx; the build's loopback check (no number) taken as written, not repeated.
1. **No blocker.** Arms and cells match the protocol: T0 (W, WS, H2), T1 and T2 (W, W′, WS, H2); C2a5 is frame 40 again
   IDLE_ASK_MS after the 1 s ask's last byte (h3.mjs `w`, `sRange`), H2's with its own `?check=…-idle`; every reading
   read against W of the round with §8.2's floors (C2a5 the wider of T2's C2r and C2a A/A). **m3 closed**: WS is the
   product's `client/transport/ts/ws-session.ts` (bundled by `build.sh --product`, one file, served by Playwright's
   route), timed at `FrameResult.timing.lastChunkMs` like W, not through `client/viewer/check.mjs`.
2. **Traced for the run, holds**: `deploy.sh … published` exports `WS_URL=wss://<lab name>/`, so each transport file's
   `ws_url` goes through nginx's 443 (`deploy/server-start.sh`); the server's same-host origin rule compares hosts, not
   ports, so the harness page on S's 4434 is admitted (`server/src/transport/origin.rs` `admit`); a missing
   `dist/ws-session.js` or a failed dial voids WS, never runs W in its place. The product untouched (no diff under
   `server/`, `client/`, `deploy/`); comment budget ok; both test files pass.
3. **Mutants** (`TCP-WAYS-BUILD-REVIEW/mutants.txt`): 4 of 6 new ones killed.
4. **m1**: C2a5's reading is not pinned: reading the C2a field for C2a5 survives, because `tcp_run` gives every reading
   the same factor. A test with C2a5 alone different would kill it. Not a blocker: the code reads `C2a5`, checked by eye.
5. **m2**: IDLE_ASK_MS = 1000 survives; one check that it is 5000 (the protocol's 5 s) would pin it.
6. **n1**: h3_read.py prints "S worse" / "S better" for the WS ÷ W and H2 ÷ W rows (`verdict` is §8.1's wording); the
   run's Result should say WS or H2 there. **n2**: T1, nginx's 443 tunnel, nginx's HTTP/2 and Chromium 141 are first
   exercised by the run: it should read round 0's void reasons (WS dial, H2's `nextHopProtocol`) before going on.
7. **For the owner, in plain prose.** A second session read the test that will compare our WebTransport with the two ways a
   browser falls back when UDP is blocked (our WebSocket, and ordinary HTTP/2 downloads), and found it measures what the
   plan says: the same bytes, the same clock, our own WebSocket code rather than a stand-in, and every reading voided rather
   than mislabelled if the browser quietly used the wrong protocol. Two small gaps in its self-tests are noted for whoever
   runs it; neither changes a number. Nothing has been measured yet and nothing needs deciding now.
