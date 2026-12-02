# Claims to verify: how finished WebTransport is, and what runs beside it

Input of row WT-STATUS. **Nothing here is verified in this repository.** The claims come from a web survey read on
2026-11-13; versions, draft numbers and shares move, so each is read again at its source before any document uses it.
Left out because the repository already holds it: QUIC against TCP (`docs/queue/QUIC-TCP-SOURCES/notes.md`), migration,
0-RTT, head-of-line blocking, setup round trips, and what each browser offers on the wire
(`docs/transport/transport-conclusions.md` §3 *Will a browser update break the server?*).

## S · Status, layer by layer

| id | claim | source |
| --- | --- | --- |
| S1 | MDN's data lists the API `"experimental": false, "standard_track": true`; the flag went in May 2023, when a second engine shipped it | <https://raw.githubusercontent.com/mdn/browser-compat-data/main/api/WebTransport.json>; mdn/browser-compat-data PR 19837 |
| S2 | Baseline *newly available* since 2026-03-24 (Safari 26.4); *widely available* not before 2028-09-24 | <https://developer.mozilla.org/en-US/docs/Web/API/WebTransport>; web-platform-dx/web-features `features/webtransport.yml.dist` |
| S3 | Not yet Baseline: `congestionControl`, `sendOrder`, `getStats`, `allowPooling`, `requireUnreliable`, and `createUnidirectionalStream` (partial in Firefox) | the same web-features file |
| S4 | The W3C API is a Candidate Recommendation Snapshot of 2026-07-30; at risk: the `congestionControl` constructor option and `bytesAcknowledged` in the connection's statistics | <https://www.w3.org/TR/webtransport/> |
| S5 | The IETF drafts webtrans-http3-17, -http2-16 and -overview-14, all of 2026-11-02, are in working-group last call; still ahead: IETF last call, the IESG, the RFC Editor | <https://datatracker.ietf.org/doc/draft-ietf-webtrans-http3/>; RFC 2418 §7.4, §8 |
| S6 | Draft-17 moved `SETTINGS_WT_ENABLED` from `0x2c7cf000` (drafts 15, 16) to `0x20b8933b`; each side sends one value per draft it supports and the highest common one wins. Our page still says -16 and the older codepoint | the draft's §7.1 and its changes section |
| S7 | Safari 26 offers draft-07 to -14 settings and connects only if the server advertises the draft-07 setting. **Ours does** (`0xc671706a`), so it would dial. Our page has Safari as not readable and not measured | h2o/h2o PR 3657 (second-hand: tested by its author on Safari 26.6.2) |

## V · Servers and proxies

| id | claim | source |
| --- | --- | --- |
| V1 | No server library declares its WebTransport support stable. `wtransport`, ours: "while functional, is not considered completely production-ready" | <https://github.com/BiagioFesta/wtransport> |
| V2 | aioquic marks it experimental since 1.8.0; ASP.NET Core's Kestrel keeps it behind an `Experimental` switch; Deno calls it unstable; webtransport-go calls the specification "still evolving" | aiortc/aioquic PR 806; Microsoft Learn, Kestrel security considerations; docs.deno.com; <https://quic-go.net/docs/webtransport/> |
| V3 | No mainstream reverse proxy or CDN passes a WebTransport session through: nginx has no support; Caddy merged an experimental proxy on 2026-10-13, in no release on 2026-11-13; HAProxy and Envoy have open requests | caddyserver/caddy PR 7669; haproxy/haproxy issue 2256; envoyproxy/envoy PR 47270 |
| V4 | A 2026 advisory, GHSA-g35j-m5xg-vh3q: webtransport-go ≤ 0.11.0 could be made to exhaust memory by buffering unknown capsules. The question for us: does `wtransport` 0.7.2 bound what it buffers on a CONNECT stream? A first read of `wtransport-proto` 0.7.2 `src/frame.rs` finds `MAX_PARSE_PAYLOAD_ALLOWED: usize = 4096` checked before both payload reads; not traced through `wtransport`'s own driver, nor for many frames in a row | the advisory; the crate's source |

## F · What others run beside it

| id | claim | source |
| --- | --- | --- |
| F1 | moq-dev's client races a WebSocket against WebTransport where "UDP is blocked or WebTransport is missing" and keeps whichever wins | <https://doc.moq.dev/concept/layer/web-socket> |
| F2 | The same client keeps Safari on the WebSocket because "WebKit bugs stall long sessions", and uses WebTransport in Firefox only from 153 (the reason was not read) | the same page |
| F3 | libp2p's browser side moved away from it, to WebRTC-Direct and secure WebSockets: "browser compatibility breaks as soon as the interoperability target changes" | <https://libp2p.io/blog/autotls/> |
| F4 | IPFS Kubo has it on by default since 0.18 | ipfs/kubo `docs/changelogs/v0.18.md` |
| F5 | Chrome's own counter puts it on about 0.01–0.04 % of page loads in November 2026, rising | <https://chromestatus.com/metrics/feature/timeline/popularity/3472> |
| F6 | Safari 26.4 can carry the same API over HTTP/2 and TCP where QUIC is not supported; Chrome and Firefox do not ship that | <https://webkit.org/blog/17862/webkit-features-for-safari-26-4/> |

## W · Loss on a wireless link that is not congestion

Our controller question turns on this (`docs/transport/transport-conclusions.md` §1 *The deciding fact: the loss mix*),
and none of these four is cited in the repository.

| id | claim | source |
| --- | --- | --- |
| W1 | On links with errors, "TCP makes the 'safe' choice and assumes that the losses are due to congestion" | RFC 3155 §2.1 |
| W2 | 2.5G and 3G links show a "low rate of packet losses thanks to link-level retransmissions", so random loss reaches the transport as delay variation | RFC 3481 §2.5 |
| W3 | 802.11 is named among the links that retransmit on their own | RFC 3819 §8.1 |
| W4 | The same RFC on why loss from errors misleads a loss-based controller | RFC 3819 §8 |
