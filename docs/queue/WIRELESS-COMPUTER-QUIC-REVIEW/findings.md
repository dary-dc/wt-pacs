# WIRELESS-COMPUTER-QUIC-REVIEW: findings

*Blind review, 2026-12-25, of `docs/native/evidence/native-quic-on-wifi.md`, `docs/native/design.md` §Open 7 and
`docs/lines/native.md` on `claude/wireless-computer-quic` at `048c515a2` (PR 898), against the brief and the row's plan.
Read by a session that wrote none of it. Nothing run; sources re-read at the page's versions: Chromium `158.0.8127.88`
(googlesource, `?format=TEXT`), QUICHE `132bfd90ea37` (its `DEPS` line 455), quinn-proto 0.11.19 and quinn-udp 0.5.16
(their `.crate` files from crates.io), and Zhang et al., WWW '24 (arXiv 2310.09423, the PDF).*

**Verdict: not ready to merge. One blocker (B1), one major (M1), four minors. Fix row WIRELESS-COMPUTER-QUIC-FIX and its
review appended.** The page's direction survives B1 (a native receive path above the bar on paper, a cell decides),
but the one published size it rests on was quoted without the words that say what it compares.

## Blocker

**B1. The 45.2 % is QUIC against HTTP/2, not a browser against a native QUIC client.** The page (§3.2 c, §6, §8, and
`design.md` §Open 7) quotes "the UDP+QUIC+HTTP/3 stack suffers a data rate reduction of up to 45.2%" and uses it to
size the browser's receive path against a native one. The abstract's sentence goes on: "up to 45.2% compared to the
TCP+TLS+HTTP/2 counterpart" (source, the abstract). The body (source, the PDF): "When the bandwidth reaches 1 Gbps,
QUIC becomes 45.2% slower than HTTP/2" (Chrome, §1); the paper's non-browser QUIC clients lost too: "the throughput of
cURL running QUIC and that of quic_client is 7-16% and 8-12% lower, respectively, compared to cURL with HTTP/2" (§3.2);
"Both machines run Ubuntu 18.04" (§3.1); "We repeat the above experiments on Mac OS and Windows for the receiver, and
observe similar results"; Chrome "approaches 100% CPU usage when the throughput is only 200 Mbps". So:
* the browser-against-native gap the paper does size is Chrome's 478 Mbit/s against non-browser QUIC clients 7–16 %
  under a near-1 Gbps HTTP/2 (*derived*, about ×1.7–1.9, on one Ubuntu 18.04 i7-6700 desktop, 2023's Chrome and
  quic_client, an LSQUIC server); still above the bar, so the verdict's direction holds;
* it was measured on Linux first, so it is not the "one datagram a call on Windows and macOS" mechanism the page names;
  today's Chrome 158 on a Linux runner held its IO thread at ≤ 0.48 of a core at 1 Gbit/s (`fast-link.md` §7), which
  the paper's Chrome near 100 % at 200 Mbps does not describe: the paper's browser is not today's, on Linux at least;
* §8's "browsers losing up to 45 % of their speed on fast links for that reason" tells the owner something the source
  does not say.
Fix: quote the sentence whole; size the native gap from §3.2 and §1 of the paper as above, with its fixture; say the
paper's main OS is Linux and that its Mac and Windows runs are reported as "similar" without figures; correct §6, §8
and `design.md` §Open 7 in place.

## Major

**M1. URO is off by default in quinn-udp 0.5.16 on Windows.** The page says "A native client on Windows gets URO" (§6;
§3.1 c "Windows `UDP_RECV_MAX_COALESCED_SIZE`"). The source: "Disabled by default on Windows due to
<https://github.com/quinn-rs/quinn/issues/2041>." (`src/windows.rs` 128, on `set_gro`). A native client has it only by
turning it on, and the reason it is off is not read here. Fix: say it is opt-in and why it is off (that issue, read, or
**not found**); the COMPUTER-RECEIVE-COST review checks that the Windows arm prints it on and that the issue does not
make that arm one no shipped client could use.

## Minors

* **m1.** quinn's receive ACK policy is cited to `config/transport.rs` 546, which is `AckFrequencyConfig`, what a quinn
  endpoint asks *of its peer*. Its own default is `PendingAcks::new`, `ack_eliciting_threshold: 1`
  (`connection/spaces.rs` 651; "Once the count _exceeds_ `ack_eliciting_threshold`, an immediate ACK is required",
  618) and `max_ack_delay` 25 ms (`transport_parameters.rs` 60). The conclusion (one ACK in 2) holds.
* **m2.** In a column headed Chromium 158 source, "does not advertise `min_ack_delay`" is cited at Chromium 141. At
  158's QUICHE it holds: a client sets it only on the `kAFIA` option (`quic_session.cc` 233–236). Cite that.
* **m3.** §3.2 c puts Chromium's network service at 0.42–0.65 of a core at 1 Gbit/s by rate × cost per MB;
  `fast-link.md` §7 measured that thread at "at most 0.48 of a core" at 1 Gbit/s and says "its cost per MB at saturation
  is not measured". Quote the 0.48. "A third to a half of the CPU" mixes two runs: within `quic.md` §6 N1's one run quinn
  with GRO is 0.17–0.34 of Chromium's every-process cost.
* **m4.** On a scratch merge onto `claude/release-v0` at `f238db911`, `docs/lines/native.md` conflicts (its first line
  and §In flight); with both entries kept it is 12 652 bytes, over the gate's 12 288. Trim it when bringing the branch
  up to the release. `check_links.py` on that merge: 3 unresolved, the base's same 3.

## Checked and holding

* Chromium 158: `kQuicStreamMaxRecvWindowSize = 6 * 1024 * 1024` and the session's 15 MiB (`quic_context.cc` 21–22),
  sent at 95–97 and used by WebTransport (`dedicated_web_transport_http3_client.cc` 852); the 1 MiB socket buffer and
  its comment (`quic_context.h` 101–105, set at 910); `kQuicUseReadMultiple` Linux/ChromeOS/Android only and
  `kEnableUdpGro` off (`features.cc` 910–923). QUICHE: `kDefaultMaxPacketSize = 1250`, the 10-after-100 decimation and
  the quarter-RTT delay (`quic_constants.h` 297–305, `quic_received_packet_manager.cc` 251–276), `ACK_FREQUENCY`
  obeyed (460–466), no client auto-tune (`quic_session.cc` 184), the half-window update (`quic_flow_controller.cc` 198–199).
* quinn-proto: `STREAM_RWND` 1.25 MB, `receive_window: VarInt::MAX` (`transport.rs` 366–378); a client advertises
  `min_ack_delay` always (`transport_parameters.rs` 174), so it obeys the server's `ACK_FREQUENCY`. quinn-udp: GRO set
  opportunistically on Linux (`unix.rs` 129), `BATCH_SIZE` 1 under `apple_slow` = Apple without `fast-apple-datapath`
  (`unix.rs` 806–809, `build.rs` 30).
* Every derived number recomputed: the window rates and BDPs of §3.2 a; 86 088 and 25 826 packets a second and their
  ACK counts; every cell of §3.2 c's table; 1.5–2.4 Gbit/s from 3.4–5.2 ms/MB.
* The pages on file say what they are cited for (`fast-link.md` §7, `quic.md` §6 N1 ×1.089 and ×1.054 and the per-MB
  costs, `native-window-against-browser.md` ×1.005–1.073 and 161–206 ms, `CLIENTS.md` 445).
* The brief's two questions are kept apart; each receiver knob has its value at a tag and its arithmetic at
  100/300/1 000 Mbit/s and 5–40 ms; the laptop events give "not found" where nothing was found; the page says what
  `native-window-against-browser.md` does not cover. Labels hold apart from B1 and m3.
