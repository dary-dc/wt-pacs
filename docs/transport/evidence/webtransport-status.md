# How finished is WebTransport, and what do others run beside it?

*2026-12-06, row WT-STATUS. **Sources only: nothing was run.** Every claim was read at its source that day, quoted
verbatim with its verdict in `claude/work-ledger:docs/queue/WT-STATUS/verified.md` (the ids S1–F6 below are that
table's). Labels: **source** (quoted there), **second-hand** (a source that is not the party described), **derived**
(our reading of sources), **code** (source code read, not run).*

## 1 · The layers, on 2026-12-06

| layer | status | date | source |
| --- | --- | --- | --- |
| Browser API | not experimental in MDN's data; Chrome 97, Firefox 114, Safari 26.4 | Baseline *newly available* 2026-03-24; *widely available* not before 2028-09-24 (derived: +30 months) | S1, S2 |
| Parts not yet Baseline | `congestionControl`, `sendOrder`, `getStats`, `allowPooling`, `requireUnreliable`, `createUnidirectionalStream` (Firefox returns a plain `WritableStream`), the send and receive stream classes | 2026-12-06 | S3 |
| W3C specification | Candidate Recommendation Snapshot; at risk: the `congestionControl` option and `bytesAcknowledged` | 2026-07-30 | S4 |
| IETF protocol | draft-ietf-webtrans-http3-17, -http2-16, -overview-14, in WG last call; IESG not started | 2026-11-02 | S5 |
| Draft negotiation | -17 moved `SETTINGS_WT_ENABLED` to `0x20b8933b` (-15, -16: `0x2c7cf000`); one codepoint per draft offered, the highest shared wins | 2026-11-02 | S6; [`../transport-conclusions.md`](../transport-conclusions.md) §3 corrected |
| Safari's wire | the draft-07 to -14 SETTINGS (`0xc671706a`, `0x14e9cd29`); our server sends `0xc671706a`, so a dial should find a shared setting (derived, not run) | 2026-10-15 | S7, second-hand: Apple's stack is closed |
| Safari over TCP | Safari 26.4 runs the same API over HTTP/2 where QUIC fails; Chromium does not ("does not currently support HTTP/2 fallback"); Firefox has only open bugs | 2026-12-06 | F6 |
| Server libraries | none calls itself stable: `wtransport` (ours) "not considered completely production-ready"; aioquic experimental from 1.8.0; Kestrel behind an `Experimental` switch; Deno "unstable"; webtransport-go "still evolving" | 2026-11-12 (aioquic) to 2026-12-06 | V1, V2 |
| Reverse proxies | none passes a session through in a release: nginx has no ticket; Caddy's experimental passthrough (2026-10-13) is in no tag up to v2.11.9; HAProxy only lets the token through; Envoy's PR 47270 adds server-opened streams, unmerged | 2026-12-06 | V3 |
| Our CONNECT stream | bounded: a frame over 4 096 B ends the connection, unknown capsules are dropped one at a time, so the webtransport-go advisory (unknown capsules buffered without bound) has no counterpart here | `wtransport` 0.7.2 | V4, code |
| Use | 0.011–0.046 % of Chrome page loads a day in November 2026 (mean 0.031 %), about 30× a year earlier, most of the rise since August | 2026-11 | F5 |

## 2 · What others do when it fails

* **Race a WebSocket.** moq-dev's client: "Where UDP is blocked or WebTransport is missing, clients race a WebSocket
  connection ( wss:// ) and keep whichever wins." (F1) It keeps Safari on the WebSocket because WebKit bug 319818,
  "[WebTransport] Flow control never refills", stalls long sessions, and Firefox before 153 for its limit of two
  concurrent incoming streams (F2, code).
* **Leave the browser path.** libp2p moved its browser priority to WebRTC-Direct and secure WebSockets, "browser
  compatibility breaks as soon as the interoperability target changes", while still working on WebTransport (F3).
  IPFS Kubo keeps it on by default, from 0.18 to today (F4).

## 3 · What this changes here (recommendations; no default changed)

* **Our WebSocket and the race.** F1 is the shape already built behind `--websocket` and the opt-in
  `client/transport/ts/race-session.ts` ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The TCP fallback, §Race it).
  Another client shipping it as its default is a precedent, not a failure rate: §9 item 10's question (whether to
  enable it) still waits on our own field rate. *Recommended:* keep it off, unchanged.
* **Safari.** F2 names the same bug our iOS paragraph rests on (WebKit 319818), now as the reason a deployed client
  keeps Safari off WebTransport entirely; S7 says a Safari dial should succeed on our SETTINGS (second-hand). Both
  are read, neither run. *Recommended:* when a Safari or iPhone is to hand, the one session and one frame of
  [`../design.md`](../design.md) §Open *Browsers beyond Chromium*; until then a Safari viewer is the race's case,
  not WebTransport's.
* **`deploy/`.** V3 means no proxy in front of the WebTransport port: `deploy/compose.yml` already publishes the
  server's UDP and TCP port directly and its nginx serves files only. *Recommended:* no change; a proxy that passes
  sessions through is a later question, after Caddy's lands in a release.
* **Drafts.** S5 and S6 move nothing today: every browser read on 2026-10-11 dials draft-02 or draft-07
  ([`../transport-conclusions.md`](../transport-conclusions.md) §3), both of which the server offers. What following -17
  would take is §3's *Proposed, not built*, now with -17's codepoint.
