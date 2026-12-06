# The claims, read at their sources

Row WT-STATUS, 2026-12-06. Every source fetched that day (UTC) unless a date says otherwise; quotes verbatim. Verdicts:
**holds**, **corrected** (the corrected statement given), **not found**. *Second-hand* marks a claim whose only source is
not the party it describes. The claims are `claims.md` in this folder.

## S · Status, layer by layer

| id | verdict | the source, verbatim |
| --- | --- | --- |
| S1 | holds | `api/WebTransport.json` on `mdn/browser-compat-data` `main`: `"status": {"experimental": false, "standard_track": true, "deprecated": false}`; Chrome 97, Firefox 114, Safari 26.4. PR 19837's head commit `f8e15acf5d18`, "FF114 WebTransport - shipping", 2023-05-12, turns `"experimental": true` into `false` across the API (its diff read; its merge read from the file as it is today, not from the PR page, which this host refuses). |
| S2 | holds | MDN, <https://developer.mozilla.org/en-US/docs/Web/API/WebTransport>: "Baseline 2026 Newly available … Since March 2026, this feature works across the latest devices and browser versions." `web-features` `features/webtransport.yml.dist`: `baseline: low`, `baseline_low_date: 2026-03-24`. *Widely available* not before 2028-09-24 is **derived**: `docs/baseline.md` there, "The feature's keystone date is on or before today's date minus 30 months". |
| S3 | holds, widened | The same `.yml.dist`, the groups under `baseline: false`: `options_allowPooling_parameter`, `options_congestionControl_parameter`, `options_requireUnreliable_parameter`, `congestionControl`, `createBidirectionalStream.options_sendOrder_parameter`, `WebTransportSendStream.sendOrder`, `getStats` (and both stream classes' `getStats`), `createUnidirectionalStream` and its `byob_readers` and `options_sendOrder_parameter`; also the `WebTransportSendStream` and `WebTransportReceiveStream` interfaces and `getWriter`. Firefox's `createUnidirectionalStream` in BCD: `"partial_implementation": true, "notes": "Returns a WritableStream instead of a WebTransportSendStream."` |
| S4 | holds | <https://www.w3.org/TR/webtransport/>: "W3C Candidate Recommendation Snapshot, 30 July 2026". `congestionControl`: "This configuration option is considered a feature at risk due to the lack of implementation in browsers of a congestion control algorithm, at the time of writing, that optimizes for low latency." "bytesAcknowledged on WebTransportConnectionStats has been identified by the Working Group as a feature at risk due to concerns over implementability." |
| S5 | holds | datatracker, each draft's page: draft-ietf-webtrans-http3-17, -http2-16, -overview-14, "WG state In WG Last Call", "IESG state I-D Exists"; each text dated "2 November 2026". What remains after WG last call (IETF last call, IESG, RFC Editor) is RFC 2418's process, not re-read here. |
| S6 | holds | draft-ietf-webtrans-http3-17 §9.2: "Setting Name:  SETTINGS_WT_ENABLED … Value:  0x20b8933b"; drafts -15 (3 September 2026) and -16 carry `0x2c7cf000`, -14 neither. §7.1: "Both the client and the server MUST send SETTINGS_WT_ENABLED with the codepoint corresponding to their supported draft version.  An endpoint that supports multiple draft versions sends SETTINGS_WT_ENABLED once for each distinct codepoint.  The highest version supported by both endpoints is selected." -17 has no changes section; the move is read by comparing the drafts' texts. Our page (`transport-conclusions.md` §3, 2026-10-11) says "-16" and `0x2c7cf000`: corrected there. |
| S7 | partly holds, *second-hand* | h2o/h2o PR 3657, commit `650bece8759b` (2026-10-15): "Safari that of drafts 07 to 14 (SETTINGS_WEBTRANSPORT_MAX_SESSIONS 0xc671706a, SETTINGS_WT_MAX_SESSIONS 0x14e9cd29)". **Not found** in what this host can read (the PR's commits; its page is refused): "connects only if the server advertises the draft-07 setting" and "tested on Safari 26.6.2". Our server sends `0xc671706a` (`transport-conclusions.md` §3), so a Safari that offers drafts 07–14 finds a shared setting: **derived**, not run. Apple's protocol code is closed (Network.framework), so no first-hand source exists. |

## W · Loss on a wireless link that is not congestion

| id | verdict | the source, verbatim |
| --- | --- | --- |
| W1 | holds | RFC 3155 §2.1: "the sender cannot know whether detected losses are due to congestion or to data corruption.  TCP makes the "safe" choice and assumes that the losses are due to congestion." |
| W2 | holds | RFC 3481 §2.5: "Even in the face of a high probability of physical layer frame errors, 2.5G/3G systems have a low rate of packet losses thanks to link-level retransmissions." … "The loss rate of IP packets is low due to the ARQ, but the recovery at the link layer appears as delay jitter to the higher layers lengthening the computed RTO value." |
| W3 | holds | RFC 3819 §8.1: "Many link-layer protocols use ARQ, usually some flavor of HDLC [ISO3309].  Examples include the X.25 link layer, the AX.25 protocol used in amateur packet radio, 802.11 wireless LANs, and the reliable link layer specified in IEEE 802.2." |
| W4 | holds, located | RFC 3819 §8.4: "Since the most common cause of packet loss is congestion, TCP treats packet loss as an indication of potential Internet congestion along the path between TCP end hosts." §8.5.3: "We have assumed that the packet losses on the link layer are interpreted as congestion by TCP.  This is a "fact of life" that must be accepted." |

## F · What others run beside it

| id | verdict | the source, verbatim |
| --- | --- | --- |
| F1 | holds | <https://doc.moq.dev/concept/layer/web-socket>: "Where UDP is blocked or WebTransport is missing, clients race a WebSocket connection ( wss:// ) and keep whichever wins." |
| F2 | holds; the Firefox reason read in code | The same page: "it uses WebTransport on Firefox only from 153 (earlier releases allow too few incoming streams) and keeps Safari on the WebSocket fallback, since WebKit bugs stall long sessions even though Safari 26.4 ships the API." `moq-dev/moq` `776b4d314a92` (2026-12-06), `js/net/src/connection/browser.ts`: "// WebKit stalls long sessions (bugs.webkit.org/show_bug.cgi?id=319818)." … "// Firefox fixed its two concurrent incoming stream limit in version 153." WebKit bug 319818: "[WebTransport] Flow control never refills". No Bugzilla number in the code. |
| F3 | holds, with its scope | <https://libp2p.io/blog/autotls/>: "As such, browser compatibility breaks as soon as the interoperability target changes." and "we've reoriented our immediate priorities to WebRTC-Direct (which is now available) and Secure WebSockets with AutoTLS." Not a drop: "we continue to work with browser vendors and standard bodies to get WebTransport in libp2p to a stable and interoperable state." |
| F4 | holds, still today | kubo `docs/changelogs/v0.18.md`: "WebTransport enabled by default"; `docs/config.md` on `master`, `Swarm.Transports.Network.WebTransport`: "Default: Enabled". |
| F5 | corrected | <https://chromestatus.com/data/timeline/featurepopularity?bucket_id=3472> (`"property_name":"WebTransport"`); `day_percentage` read as a fraction (×100 for %; our reading). November 2026, 30 days: 0.011–0.046 %, mean 0.031 %; monthly means 0.0009 % (2025-12), 0.0014–0.0024 % (2026-01 to 07), 0.0053 % (08), 0.0079 % (09), 0.0110 % (10), 0.0308 % (11). So **0.01–0.05 %**, rising about 30× in a year, nearly all since August. |
| F6 | holds; the Firefox half inferred | <https://webkit.org/blog/17862/webkit-features-for-safari-26-4/>: "When the underlying network environment doesn't support QUIC, WebTransport can run over HTTP/2 and TCP as a fallback with the same API." Chrome, chromestatus feature 5094058497277952 (proposed, M158): "Since Chromium does not currently support HTTP/2 fallback, WebTransport.supportsReliableOnly returns false". Firefox: only open bugs, 1874097 "WebTransport over HTTP/2" (NEW) and 2071107 (NEW): "does not ship" inferred from them. |

## V · Servers and proxies

Pending.
