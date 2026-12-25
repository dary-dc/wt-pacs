# Which QUIC stack the server runs

*2026-12-25. Theory and sources only: nothing was built or run. Read at `claude/release-v0` `f238db911`. Labels:
**source** (quoted or read at the version named), **derived** (arithmetic or reasoning from sources, written out),
**measured** (this repository's, linked, with its fixtures). Brings up to date [`../native/quic-compared.md`](../native/quic-compared.md)
§4.8, §5, §9.1 (pinned 2026-10) and [`../ingest/link.md`](../ingest/link.md) §13 for the server's side.*

**The question (the owner's).** Is quinn mature enough for a server whose readers are on wireless links, when its
controller for that is marked experimental?

| outcome | what it leads to |
| --- | --- |
| stay on quinn, Cubic or a controller of ours on its public trait | nothing changes in the stack; the controller question stays with T1 ([`design.md`](design.md) §Open) |
| stay on quinn and carry a pacer patch | a fifth patch on quinn-proto, so a rate-based controller is paced at its rate |
| move to the fork noq | a new WebTransport layer, every quinn-proto patch re-ported, the transport's quinn calls renamed |
| move to another stack | the transport rewritten in another language or around another API |

## 1. The answer

* **What is immature is one controller, not the stack.** quinn-proto 0.11.19's BBR says of itself "Experimental! Use
  at your own risk." (`src/congestion/bbr/mod.rs:19`, **source**); the stack's default controller is Cubic
  (`src/config/transport.rs:400`, **source**), which is not so marked. The stack's own record (§3) is a released crate
  in its eighth year, every 2026 advisory fixed in the version we pin.
* **What quinn denies a controller is two things**, and both bind a BBR, not Cubic (§4): its pacer ignores the rate a
  controller reports, and its `Controller` trait passes no per-packet send or loss record. noq has both (§4).
* **No other stack removes a hard constraint without adding one** (§5): Cloudflare quiche and msquic have no
  WebTransport; the stacks with a production BBRv3 and a WebTransport server (Google QUICHE) are C++ with no
  release; noq's BBRv3 is marked experimental too.
* **Recommendation (theory): stay on quinn for the release, and decide the controller apart from the stack.** If the
  controller rows choose a paced, rate-based controller, the cheapest route is a pacer patch on quinn (§6), not a move.
  §7 says what would change it.

## 2. What the server takes from its stack today

**Source**, at `f238db911`:

* **The crates.** `wtransport` 0.7.2 for WebTransport over HTTP/3, on `quinn` 0.11.12 and `quinn-proto` 0.11.19
  (`server/Cargo.toml`, `Cargo.toml` §`[patch.crates-io]`). One endpoint carries WebTransport's `h3`, the native
  client's `wt-pacs/1` and the probe's `wt-pacs-probe` ALPNs (`server/src/transport/server.rs:86–90`, `:336–341`).
* **What we carry**, 235 lines in `patches/` applied by `scripts/patch_crate.sh`:

  | patch | lines | what it does | why |
  | --- | --- | --- | --- |
  | `wtransport-0.7.2-settings-in-handshake` | 140 | the server's SETTINGS in its handshake flight | [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Early SETTINGS |
  | `quinn-proto-0.11.19-requeue-on-priority` | 34 | `set_priority` on a queued stream moves it to its new rank | [`evidence/ask-behind-fill-headers.md`](evidence/ask-behind-fill-headers.md) §The fix |
  | `quinn-proto-0.11.19-probe-every-space` | 17 | a server's handshake probe repeats every space in flight | [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §What early SETTINGS cost |
  | `quinn-proto-0.11.19-port-only-mapped` | 13 | an IPv4-mapped peer that changes only its port keeps its path state | [`evidence/port-only-change.md`](evidence/port-only-change.md) |
  | `quinn-0.11.11-mtu-gso` | 31 | segments per `sendmsg` capped at 24 and by the MTU | [`transport-conclusions.md`](transport-conclusions.md) §4 |

* **Controllers**, all through quinn's public `ControllerFactory` (`server/src/transport/tuning.rs:12–42`): `bbr`, the
  default since 2026-12-11 ([`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted); `cubic`; `cubic-restart`
  (`restart.rs`, over Cubic); `bbr-bound` (`loss_bound.rs`, BBRv3's loss bound over quinn's BBR).
* **The stack-bound code.** The files that name `wtransport` or `quinn`: `server.rs`, `link.rs`, `tuning.rs`,
  `restart.rs`, `loss_bound.rs`, `wire.rs`, `lab_levers.rs`: **1 618 lines of code and 3 513 of tests** (D: each file's
  lines above and below its `mod tests`). The rest of `transport/` (pipeline, planner, reports, admission, origin,
  banner, the WebSocket path): 1 173 code and 871 test lines, which name no QUIC type.
* **The WebSocket path** (`websocket.rs`, `tokio-tungstenite` 0.28 over hyper) shares no code with the QUIC stack; it
  carries over unchanged in every option below (**derived**: it names no QUIC type).

## 3. quinn the stack

**Source** unless labelled; crates.io and RustSec read 2026-12-25.

* **Releases.** quinn-proto 0.1.0 2018-10-02; six releases in 2026, 0.11.15 (06-22) to 0.11.19 (09-30); quinn 0.11.12
  2026-09-14. No newer quinn-proto on crates.io at this date.
* **Advisories.** RustSec lists twelve for quinn-proto, ten of them 2026 (RUSTSEC-2026-0037, -0185, -0338 to -0343,
  -0523, -0524), every one a denial of service by a remote peer: e.g. -0185 "Remote memory exhaustion in quinn-proto
  from unbounded out-of-order stream reassembly", -0523 "MAX_STREAM_DATA frame can open streams beyond the stream
  limit". Each lists a patched version at or below 0.11.19, the one the server pins. The two newest were issued
  2026-11-13 against fixes released 09-30.
* **Licence.** MIT OR Apache-2.0.
* **What it lacks for us, by our own patches**: a re-rank of a queued stream, a probe of every space, the mapped-address
  case, a larger GSO batch (§2). Each is under 35 lines and was found by a test here.
* **The WebTransport layer is the less mature part.** wtransport's README: "The *WTransport* library, while
  functional, is not considered completely production-ready." Three releases in 2026, the last 0.7.2 on 08-11; RustSec
  lists none. Its alternative on quinn, `web-transport-quinn` (moq-dev), had 26 releases in 2026, the last 0.15.0 on
  2026-12-25, and advertises every WebTransport draft's SETTINGS from before draft 06 to draft 15's `WT_ENABLED`
  (`web-transport-proto` 0.8.0 `src/settings.rs:72–80`, `:252–253`).

**What is immature in one controller of quinn**: its BBR, by its own word and by what was measured here. Through the
relay at 150 ms, quinn's sender under `bbr` offers about 2.0 packets for each that crosses, the kernel's `bbr` 1.03;
under `cubic-restart` none of 80 far-jump sessions overflowed the 100 ms queue, under `bbr` 56 did (**measured**,
runners and cloud hosts through the lab relay, no radio: [`evidence/sent-bytes.md`](evidence/sent-bytes.md) §2, §9;
[`../client/evidence/far-jump-two-modes.md`](../client/evidence/far-jump-two-modes.md)). Its defects in the source are
CONTROLLERS-BY-THEIR-CODE's question; [`transport-conclusions.md`](transport-conclusions.md) §1 *quinn's BBR against
BBRv3* has the reading to 0.11.18.

## 4. What quinn's trait and pacer deny a controller

| | quinn-proto 0.11.19 | noq-proto 1.7.0 |
| --- | --- | --- |
| pacer's rate | 1.25 × window ÷ srtt always: `pacing.delay(smoothed_rtt, bytes_to_send, mtu, self.path.congestion.window(), now)` (`connection/mod.rs:627–633`); the controller's `pacing_rate` reaches only the path's stats (`connection/paths.rs:204`) | the controller's rate when it gives one: "`pacing_rate` (bytes/sec) sets the upper limit of how fast we're sending data, and takes precedence over `congestion_window` when present" (`connection/pacing.rs:89–110`); `send_quantum` bounds a burst (`connection/mod.rs:1358–1366`) |
| per-packet events | `on_sent(now, bytes, last_packet_number)` per transmit, `on_ack`, `on_end_acks`, `on_congestion_event` (`congestion.rs:20–63`) | the same, plus `on_packet_sent(now, bytes, pn)`, `on_packet_lost(lost_bytes, pn, now)`, `on_cwnd_limited`, `on_spurious_congestion_event`, `on_ack_frequency_update` (`congestion.rs:20–109`) |
| units of `pacing_rate` | "Pacing rate (bits/s)" (`congestion.rs:95`) | "Pacing rate (bytes/s)" (`congestion.rs:144`) |
| BBR shipped | `bbr`, BBRv1 after Google QUICHE's, "Experimental! Use at your own risk." | `bbr3`, after draft-ietf-ccwg-bbr-05, 7 155 lines with 24 tests, "Experimental! Use at your own risk." (`congestion/bbr3/mod.rs:271–276`) |
| stream re-rank | `set_priority` sets the field only (patched here) | the same gap: `set_priority` sets the field only (`connection/streams/mod.rs:398–410`); its queue is rebuilt around per-path affinity and incremental streams (`:555–600`) |

**Derived.** On quinn, a controller of ours can set any window it likes, so Cubic, `cubic-restart` and the loss bound
lose nothing. A rate-based controller (any BBR) can set its rate but is paced at 1.25 windows a round trip, so its
pacing gains do nothing and its queue is whatever its window leaves (already on file: *On quinn's pacer any BBR is
window-limited*, [`transport-conclusions.md`](transport-conclusions.md) §1). A full BBRv3 also needs each packet's
delivered and in-flight at send, which quinn's trait does not hand over; noq's `on_packet_sent` and `on_packet_lost`
do. Neither stack's BBR is offered as finished by its authors.

## 5. The options in one frame

*Sources:* §2–§4 for quinn and noq, read now; Cloudflare quiche 0.30.2 and tokio-quiche 0.23.0 read now; the rest from
[`../native/quic-compared.md`](../native/quic-compared.md) §4.8, §5, §9.1 at its 2026-10 pins, **not re-read**.
"WT" is WebTransport over HTTP/3 as Chromium, Firefox and Safari speak it.

| option | how | WT server | priority overtaking queued data | pacing by the controller | migration, multipath, 0-RTT | licence, releases, advisories | rewritten | back |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A. quinn + Cubic** | `--congestion cubic` (or `cubic-restart`), the stack's own default | wtransport 0.7.2 | strict i32 rank + our 34-line patch | window-based, as Cubic expects | server migration on (`server.rs:345`); no multipath; 0-RTT in the crate | MIT/Apache; 6 proto releases in 2026; 10 advisories in 2026, all fixed at our pin | nothing | a flag |
| **B. quinn + our controller** | a `Controller` impl, as `restart.rs` and `loss_bound.rs` are | as A | as A | **denied**: a rate is reported, not used (§4) | as A | as A | the controller's lines (`loss_bound.rs` is 188 code lines); a full BBRv3 ~2 000 (*derived*, transport-conclusions §1) | a flag |
| **C. quinn + a carried pacer patch** | B, plus the pacer reads `pacing_rate` when given: noq's form is one branch (`pacing.rs:109–111`) | as A | as A | yes, with the patch | as A | as A; a fifth patch re-ported at each upgrade | B's lines + a patch of tens of lines (*derived*: noq's `delay_at_rate` and its branch); a full BBRv3 also needs per-packet events, a larger patch | a flag; the patch off |
| **D. noq** | noq 1.7.0 + `web-transport-noq` 0.6.0 in place of wtransport | web-transport-noq (moq-dev), every draft's SETTINGS | `set_priority` has quinn's gap; our patch re-ported onto a rebuilt queue | **yes**, in the stack; `bbr3` shipped, experimental | multipath, address discovery, NAT traversal drafts; 0-RTT | MIT/Apache; 14 releases since 0.16.0 (2026-03-09); RustSec lists none; "running in production" in iroh since v0.96 (the authors, 2026-03-19) | the 1 618 stack-bound code lines re-pointed to two new crates; the early-SETTINGS patch rewritten for web-transport-noq (whether it needs one is **not read**); three quinn-proto patches re-ported; 3 513 test lines' client calls | a revert; the wire is unchanged |
| **E. Google QUICHE** | C++ server with its WT code, our server through FFI or rewritten in C++ | in tree, unreleased (`web_transport_only_client.h`, quic-compared §4.8) | RFC 9218 urgency; a send-order scheduler for WT (§9.1) | its own BBRv3 through `SendAlgorithmInterface` | migration; no multipath | BSD-style ([`../native/quic.md`](../native/quic.md) §2); **no releases**, no C API (§5) | the whole of `transport/` and a C++ build | a revert |
| **F. Cloudflare quiche / tokio-quiche** | Rust, sans-I/O | **none**: extended CONNECT and H3 datagrams only; no WT stream types in `src/h3/` (read now) | RFC 9218 urgency (`stream_priority`, `lib.rs:6350`) | BBR2 paced; Cubic unpaced (quic-compared §4.3) | probed migration; no multipath | BSD-2-Clause; 14 releases in 2026 | the WT layer itself, then all of A's | — |
| **G. msquic** | C library | **none** (quic-compared §4.8) | u16 priority, FIFO at equal | no controller hook | no multipath | MIT | the WT layer and HTTP/3, then all | — |
| **H. picoquic** | C, research-driven | picowt, in tree | strict u8, lower sooner | the richest hook | multipath at draft-20 | MIT; date tags, no releases | all of `transport/`, in C through FFI | a revert |
| **I. neqo, quic-go, s2n-quic** | Firefox's Rust; Go; AWS's Rust | neqo's experimental; webtransport-go; s2n-quic none | neqo `sendorder`; quic-go urgency; s2n-quic none | neqo and quic-go no hook, no BBR; s2n-quic's behind an unstable feature | — | — | all, and for quic-go another language | — |

**Eliminated on a sourced hard constraint:** F and G have no WebTransport server (the browsers' only QUIC); s2n-quic has
none either. **Kept but costed out by theory:** E and H rewrite the whole transport in another language, through a
library with no releases; I gives up a controller hook (neqo, quic-go) or a priority (s2n-quic). That leaves A, B, C
on quinn and D on noq.

## 6. Recommendation, and what would change it

**Theory.** Stay on quinn. Separate the two questions:

1. **The stack (this page):** quinn's record is a mature crate with a steady rate of fixed DoS advisories; its gaps for
   us are four small patches found by our tests. The experimental label is on one controller, and the default
   controller is not experimental.
2. **The controller (T1; CONTROLLERS-BY-THEIR-SPEC, -BY-THEIR-CODE, then the controller decision):** whether the
   release keeps `bbr` is not this page's. If it chooses Cubic or `cubic-restart`, option A costs nothing. If it
   chooses a rate-paced BBR, option C is the cheapest route: a pacer patch the size of noq's branch, plus, for a full
   BBRv3, a per-packet event patch, against D's new WebTransport layer and three re-ported patches.

**What would change it:**

* The controller rows choose a full BBRv3 *and* the per-packet patch onto quinn is too large to carry: D, whose trait
  and pacer already give a BBRv3 what it needs; first a read of whether web-transport-noq needs our early-SETTINGS
  patch, and noq's BBRv3 against draft 07.
* quinn upstream takes a pacer that reads the controller's rate: C becomes A with a newer quinn.
* A quinn advisory left unfixed past a release, or a quinn release stopping for months: D, which inherits quinn's code.
* wtransport stops releasing while a browser changes its WebTransport draft: web-transport-quinn in its place, still on
  quinn (its SETTINGS already cover draft 15).
* A browser's WebTransport needs something only one stack has (none found).

**Not decided here and owed:** none of the options was built; the line counts are the files' sizes, not a port's
estimate; the stacks in rows E–I were not re-read since 2026-10.

## 7. For the owner, in plain words

QUIC is the protocol under WebTransport. A "stack" is the library that speaks it; ours is quinn, in Rust. Inside every
stack sits a congestion controller: the part that decides how fast to send, so that we fill the reader's link without
overflowing the queues in the network. quinn ships three controllers. Two (NewReno, Cubic) are the old, well-understood
kind that slow down when packets are lost; Cubic is quinn's default and is not marked experimental. The third, BBR, tries
to measure the link's speed and round trip instead, which is attractive on wireless links where a packet lost is often
not a sign of a full queue. That third one is the one marked "Experimental! Use at your own risk", and our release uses
it today.

So the immaturity is in one part, not the whole library. quinn itself has been released since 2018; in 2026 it had ten
security advisories, all of the "a hostile peer can crash or exhaust the server" kind, and all fixed in the version we
run. Our own fixes to it are four, each under 35 lines.

quinn does deny a better BBR two things: its pacer (the part that spaces packets out) ignores the speed the controller
asks for and spaces by the window instead, and it does not tell a controller about each packet sent and lost. The fork
noq has both, and ships a BBRv3, but its authors mark that experimental too, and moving to it means replacing our
WebTransport library and re-doing our patches. Other stacks either have no WebTransport for browsers, or are C or C++
with no releases.

So: keep quinn. Choose the controller on its own evidence (the rows running now). If that choice is a BBR that must be
paced at its own rate, a small patch to quinn's pacer is cheaper than moving; move to noq only if a full BBRv3 needs more
of quinn than we can reasonably carry.

## Sources

Read 2026-12-25 by this row, from crates.io's checksum-verified tarballs: quinn-proto 0.11.19, noq-proto 1.7.0, noq 1.7.0,
wtransport 0.7.2, web-transport-quinn 0.15.0, web-transport-noq 0.6.0, web-transport-proto 0.8.0, quiche 0.30.2,
tokio-quiche 0.23.0, h3 0.0.9, h3-webtransport 0.1.3; crates.io's version lists; rustsec.org's package pages for
quinn-proto, quinn, noq-proto, noq, quiche, wtransport, s2n-quic, h3 and the advisory pages named in §3; the noq
announcement, iroh.computer/blog/noq-announcement (2026-03-19). The rest at the pins of
[`../native/quic-compared.md`](../native/quic-compared.md) §11.
