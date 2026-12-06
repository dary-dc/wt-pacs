state: done
started: 2026-12-06 12:12 UTC
heartbeat: 2026-12-06 12:42 UTC
by: CtH4gUcT
outputs: claude/link-record at 63041bfb3 (from claude/telemetry-one-step 9e3e25166; 05197b7b7 build, c40de9108 ADR §9 and WIRE.md, a1c698473 the end-to-end check, e66fc1e9e and 63041bfb3 the line doc and the timing); no PR (the row names none); not merged; gate log and the contract's mutant in docs/queue/LINK-RECORD/; LINK-RECORD-REVIEW appended
## Resume

Done 2026-12-06 12:42 UTC. Nothing to resume; LINK-RECORD-REVIEW is due from 13:30 (blind, its brief).

## Result

**The smallest record: the visit's report, joined to the server's path lines by the visit's id** (`docs/adr/telemetry-in-production.md` §9 on the branch).

1. **Built.** Under `?telemetry=1` the page dials with `visit=<its UUID>` (the view's and the exact downloader's dials; a re-dial to the transport file's address keeps it). The server takes it only as a UUID (`visit_of`) and writes it on the `session path` line (every build, once a session) and the lab's path rows (`--features telemetry`, `WTPACS_PATH_TELEMETRY=1`). No report field added; a person's *Send* names no visit.
2. **What it decides** (theory, §9's table): the controller's loss rule (RTT rising before each loss, from the path rows by visit); the WebSocket question's field rate of UDP failures (a visit with `errors.connect` and no `session path` line never reached the server); which delivery on which link (goodput from the report, RTT and loss from the server). Chromium keeps no WebTransport stats, so on a Chromium phone the server's lines are the only RTT and loss.
3. **Removes** nothing yet; proposes removing the order join of `lab/phone/losses.py` (k-th session = k-th visit, `--orphan`) once a round is recorded with visits.
4. **Checked** (measured; one 4-core cloud container, headless Chromium, loopback, nginx 1.24 installed by apt, synthetic grey HTJ2K series of 24 and 256 frames; no phone, no real link, no Firefox or WebKit): server unit test, 2 mutants killed; page test, 2 mutants killed; the contract's re-dial after a restart, its mutant killed over both clients (`LINK-RECORD/contract-mutant.txt`); `lab/visit-report/check.mjs` end to end, the address's `session path` line names the report's visit and the 3 earlier sessions none, the page dialling without it fails (`lab/visit-report/rows/check-1206-link-record*.txt`); off, a tie with the parent, 12 rounds interleaved: fill −4 ms [−17, +16], first picture +2 [−14, +34], inside A/A (`rows/fill-1206-link-record.*`; both arms ran this branch's server); gate --quick green (`LINK-RECORD/gate-quick.txt`, its skips named there). Not run: the path rows' `visit` (read only), a round, a phone.
5. **Not joined**: the controller trace (`WTPACS_CC_TRACE`, `WTPACS_LOSS_TRACE`, its own connection counter), raw QUIC and WebSocket sessions.

**For the owner, in plain words.** On a real link we need two halves of one story: the page knows how long things took, and only the server knows the round trip, the losses and the congestion window, because Chrome does not tell the page. Until now a phone run matched the two by counting (the third server connection is the third visit), which breaks whenever a connection fails or a page re-dials. Now, when a run opens the viewer with `?telemetry=1`, the page adds its random visit number to the address it connects to, and the server writes that number on the line it already prints for each connection and on its detailed lab samples. Matching is then exact: one number, both sides. A person using the viewer normally sends nothing new, and the server accepts only a well-formed random number, so nothing else from the address can reach its `session path` line or its path rows (*corrected 2026-12-06 by LINK-RECORD-FIX*: it read "its log"; the `session refused` line logs the whole address, as it did before this branch). It costs nothing measurable here.

**One decision for you**: the session address gains an optional key, `visit`. It changes nothing a server does and an older server ignores it, but a key on the session URL belongs to the wire, which Amendment 10 keeps yours: keep it (recommended: it is what lets a round decide the controller, the WebSocket and the delivery questions), or drop it and keep the order join.
