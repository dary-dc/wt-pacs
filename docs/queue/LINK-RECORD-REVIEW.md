state: done
started: 2026-12-06 13:30 UTC
heartbeat: 2026-12-06 13:59 UTC
by: ZWgYxa2c
outputs: findings here; claude/link-record 4a0c408dd (docs/lines/client.md, one entry; nothing else changed); gate log, check.mjs log and six mutants in docs/queue/LINK-RECORD-REVIEW/; LINK-RECORD-FIX and LINK-RECORD-FIX-REVIEW appended (blocker B1); nothing merged, no PR
## Resume

Done 2026-12-06 13:59 UTC. Nothing to resume; LINK-RECORD-FIX is due from 14:00.

## Findings

Reviewed blind: `git diff 9e3e25166..63041bfb3` on `claude/link-record`, and `docs/adr/telemetry-in-production.md` §9, against the code.

**B1 (blocker): §9's second table row overclaims what a missing line means.** It reads: "a visit with `errors.connect` and none
never reached the server, the field rate of UDP failures". In `server/src/transport/server.rs` `handle_incoming`, the
`session path` line is written only by `ended(...)`. Three earlier exits write no path line although the client's packets
reached the server: `IncomingSessionFuture::with_quic_connecting(connecting).await.context("incoming session")?` and
`session_request.accept().await.context("accept session")?` (a handshake that fails, such as a pinned certificate hash that
no longer matches after a restart, or TLS or ALPN), and the series refusal (`log_series_refusal(refusal, &url); ... return Ok(())`,
whose line carries the visit only inside the raw URL). Counted as §9 says, each of these is a "UDP failure", which biases the
WebSocket question toward the WebSocket. Derived from the code, not run. Fix: LINK-RECORD-FIX.

**S1: the exact downloader's dial is untested.** By reading, `connectExact` dials `dialUrl(pair.transport.wt_url, visit.id, visit.by)`,
which is correct, and its restart path goes through the same `followTransportFile`. But mutant M6, which removes it, survives
`check.mjs` (49 ok) and `telemetry.test.mjs`: no check serves a pair.

**S2: the result's plain words claim too much.** "the server accepts only a well-formed random number, so nothing else from the
address can reach its log". That holds for the `session path` line and the path rows. `log_series_refusal` logs the whole URL,
on both the QUIC and the WebSocket paths. This predates the branch.

**N1.** `visit_of` accepts any 36 characters of hex digits or `-` (36 dashes pass). That is not a UUID's shape, but no text can
get in, so it is harmless. Only the name overclaims.
**N2.** `followTransportFile` drops the visit silently when the file's `wt_url` has a query. No deploy writes one today
(`deploy/server-start.sh`, `banner.rs`).
**N3.** A WebSocket session is dialled with the visit (`ws-session.ts` keeps the query), but the server writes no line naming it
except a refusal. §9's "Not in it" says so, for the path line only.

**Checked and holding.** The visit reaches the view's dial, a re-dial, and a restart's dial to the transport file's address
(contract, both clients). No dial names a visit without `?telemetry=1` (`dialUrl` with `by` null or "user" returns the URL as
given; M5 killed). The default path is unchanged by reading: with no visit, the page's own URL is the transport file's, which has
no query, so `search` is "". The server takes the visit only through `visit_of`. `store_for` reads the path and `digest`, and
`parse_opening_ask` reads `ask`, so the new key changes nothing a server does. The loss rule's fields are in the path row
(`rtt_us`, `min_rtt_us`, `lost_packets`, `congestion_events`). The timing's arms compare only the page and the downloader, as
§9 says. The server's added work (one query parse, one absent field) is untimed: theory says it is negligible. I did not re-run
the timing.

## Result

1. **Gate** `scripts/gate.sh --quick` green on 63041bfb3, 56 steps (`LINK-RECORD-REVIEW/gate-quick.txt`; its skips are named there).
   Prerequisites I added: the WASM client built by its build.sh, the openjph and xxh3 vendors fetched, nginx from apt, and python
   xxhash and numpy.
2. **End to end** `node lab/visit-report/check.mjs`: 49 ok, 0 FAIL. The `?telemetry=1` visit's `session path` line names the
   report's visit, and the 3 sessions before it are unnamed (`check-mjs.txt`).
3. **Mutants** (`mutants.txt`): M1 (the line without `visit`) killed by check.mjs; M2 (no length check) and M3 (no character
   check) killed by the unit test; M4 (the query not carried on a restart) killed by the browser contract, both clients (it
   survives `client/contract/run.mjs` alone); M5 (`dialUrl` ignoring `by`) killed by `telemetry.test.mjs`; M6 (the exact
   dial without the visit) **survives**.
4. Fixtures and limits: one 4-core cloud container, headless Chromium, loopback, nginx from apt, the synthetic grey 24-frame
   series of check.mjs. No pair served, no phone, no real link, no Firefox or WebKit. The path rows (`--features telemetry`)
   were not run.
5. One blocker, B1, so the fix loop is appended. The owner's decision on the `visit` key stays as LINK-RECORD asked it.

**For the owner, in plain words.** The branch lets a test run match what the page saw with what the server saw, by a random visit
number the page adds to the address it connects to. I checked that the number reaches every connection the viewer makes and none
when telemetry is off. I broke each piece on purpose, and the tests caught it, with one exception: the connection used for the
lossless frames. Its code is right by reading, but no test covers it. The real problem is in the explanation, not the code. The
design says that if a page reports a connection error and the server has no line for that visit, the connection never got
through, and that is how the WebSocket-versus-UDP question would be counted. But the server also writes no line when it refuses
the series, or when the secure handshake fails (for example, a stale certificate after a restart). Those would be counted as UDP
failures and would push the answer toward the WebSocket. The fix is small: correct the sentence, or make the server's lines tell
the cases apart. It is queued as LINK-RECORD-FIX.
