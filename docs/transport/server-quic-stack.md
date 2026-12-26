# Which QUIC stack the server runs

*2026-12-25. Theory and sources only: nothing was built or run. Read at `claude/release-v0` `f238db911`. Labels:
**source** (quoted or read at the version named), **derived** (arithmetic or reasoning from sources, written out),
**measured** (this repository's, linked, with its fixtures). Brings up to date [`../native/quic-compared.md`](../native/quic-compared.md)
§4.8, §5, §9.1 (pinned 2026-10) and [`../ingest/link.md`](../ingest/link.md) §13 for the server's side.*

*Corrected in place 2026-12-26, after a blind review: the first reading put every gap quinn has on the controller's
side; one, the undo of a cut that reordering caused, is the stack's and binds Cubic (§1, §4, §5, §6 rewritten). Also
corrected: quinn's version, the release count, a far-jump count, the trait's gap, the WebSocket path's ties, D's patch
count, C's size; added: resets, the tests that carry over, wtransport's draft ids. Sources re-read 2026-12-26, quinn's
`main` read for the first time at `72f03d462` (2026-12-22).*

**The question (the owner's).** Is quinn mature enough for a server whose readers are on wireless links, when its
controller for that is marked experimental?

| outcome | what it leads to |
| --- | --- |
| stay on quinn, Cubic or a controller of ours on its public trait | nothing changes in the stack; the controller question stays with T1 ([`design.md`](design.md) §Open) |
| stay on quinn and carry upstream's spurious-loss undo | a patch backported from quinn's `main` (92 lines), until a quinn release holds it |
| stay on quinn and carry a pacer patch | a further patch on quinn-proto, so a rate-based controller is paced at its rate |
| move to the fork noq | a new WebTransport layer, four quinn patches re-ported, the transport's quinn calls renamed |
| move to another stack | the transport rewritten in another language or around another API |

## 1. The answer

* **What is marked experimental is one controller; what is missing is also in the stack.** quinn-proto 0.11.19's BBR
  says of itself "Experimental! Use at your own risk." (`src/congestion/bbr/mod.rs:19`, **source**); the stack's default
  controller is Cubic (`src/config/transport.rs:400`, **source**), which is not so marked. The stack's own record (§3) is
  a released crate in its ninth year, every 2026 advisory fixed in the version we pin.
* **What quinn 0.11 denies is three things** (§4). Two bind a BBR, not Cubic: its pacer is coupled to the window, not
  the rate a controller reports; its trait does not name the lost packets or the packet acknowledged. **One binds
  Cubic too:** the released stack never tells a controller that a loss it declared was reordering, so a cut it made is
  kept (*corrected 2026-12-26*; the first reading said both gaps "bind a BBR, not Cubic"). quinn's `main` has had that
  signal, and Cubic's undo, since 2025-10-07, unreleased; noq 1.7.0 has all three.
* **No other stack removes a hard constraint without adding one** (§5): Cloudflare quiche and msquic have no
  WebTransport; the stacks with a production BBRv3 and a WebTransport server (Google QUICHE) are C++ with no
  release; noq's BBRv3 is marked experimental too.
* **Recommendation (theory, unchanged in direction, no longer apart from the controller): stay on quinn.** The
  undo is upstream's own code, 92 lines to backport, and earns its place only where readers' paths reorder: on this
  repository's one fixture with ordered jitter, the cost it would remove is not there (§6). A paced, rate-based
  controller still costs a pacer patch on quinn rather than a move. §6 says what would change it.

## 2. What the server takes from its stack today

**Source**, at `f238db911`:

* **The crates.** `wtransport` 0.7.2 for WebTransport over HTTP/3, on `quinn` 0.11.11 and `quinn-proto` 0.11.19
  (`server/Cargo.toml`, `Cargo.lock`, `scripts/patch_crate.sh:20`; *corrected 2026-12-26*, first read as quinn 0.11.12). One endpoint carries WebTransport's `h3`, the native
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
* **The WebSocket path** (`websocket.rs`, `tokio-tungstenite` 0.28 over hyper) names no QUIC type but is tied to the
  WebTransport layer and the QUIC server: `use wtransport::Identity;` (`:40`, its TLS) and `bind_any`, `forward`,
  `parse_opening_ask`, `Sessions` from `server.rs` and `link::Link` (`:6–8`). A move of the WebTransport layer touches it:
  the identity type and those helpers' signatures (*corrected 2026-12-26*; first read as sharing no code).
* **What tests carry over** (**derived**, from each file's `mod tests`): the 871 test lines outside the stack-bound files
  carry over unchanged in every option. Of the stack-bound tests, `server.rs`'s 2 981 lines drive real endpoints through
  wtransport and quinn, so A–C keep them and D re-points every call; `restart.rs`, `loss_bound.rs` and `tuning.rs`'s 402
  lines test controllers through quinn's trait, kept in A–C, ported to noq's trait in D (its rate in bytes/s, §4).

## 3. quinn the stack

**Source** unless labelled; crates.io and RustSec read 2026-12-25.

* **Releases.** quinn-proto 0.1.0 2018-10-02; six releases in 2026, 0.11.14 (03-09) to 0.11.19 (09-30), after 194 days
  with none (0.11.13 2025-08-27); quinn 0.11.12 2026-09-14. No newer quinn-proto on crates.io at 2026-12-26; `main` is
  0.12.0 (`quinn-proto/Cargo.toml` at `72f03d462`), unreleased, and holds changes the 0.11 line lacks (§4). *Corrected
  2026-12-26*: first read as six from 0.11.15.
* **Advisories.** RustSec lists twelve for quinn-proto, ten of them 2026 (RUSTSEC-2026-0037, -0185, -0338 to -0343,
  -0523, -0524), every one a denial of service by a remote peer: e.g. -0185 "Remote memory exhaustion in quinn-proto
  from unbounded out-of-order stream reassembly", -0523 "MAX_STREAM_DATA frame can open streams beyond the stream
  limit". Each lists a patched version at or below 0.11.19, the one the server pins. The two newest were issued
  2026-11-13 against fixes released 09-30. Their shape, from the review's reading of rustsec.org (not re-read here):
  five of the ten rated high, -0341 a bypass of -0185's fix, -0524 client-only.
* **Licence.** MIT OR Apache-2.0.
* **What it lacks for us, by our own patches**: a re-rank of a queued stream, a probe of every space, the mapped-address
  case, a larger GSO batch (§2). Each is under 35 lines and was found by a test here. **And one we do not carry**: the
  spurious-loss undo (§4), in `main` since 2025-10-07, not in any release.
* **The WebTransport layer is the less mature part.** wtransport's README: "The *WTransport* library, while
  functional, is not considered completely production-ready." Three releases in 2026, the last 0.7.2 on 08-11; RustSec
  lists none. It advertises only SETTINGS ids from before draft 14, `SETTINGS_ENABLE_WEBTRANSPORT` `0x2b60_3742` ("used before
  draft 06", `web-transport-proto` 0.8.0 `src/settings.rs:72–77`) and `SETTINGS_WEBTRANSPORT_MAX_SESSIONS` `0xc671_706a`
  (draft-ietf-webtrans-http3-07 and -08 register it) (`wtransport-proto` 0.7.2 `src/settings.rs:247–248`): neither draft
  14's `0x14e9cd29` nor draft 15's `WT_ENABLED` (*corrected 2026-12-26*: this said only the pre-draft-06 ids); Chrome and
  Firefox negotiate with it today (**measured**, [`design.md`](design.md) §Open *Browsers beyond Chromium*). Its alternative on quinn, `web-transport-quinn` (moq-dev), had 26 releases in 2026, the last 0.15.0 on
  2026-12-25, and advertises every WebTransport draft's SETTINGS from before draft 06 to draft 15's `WT_ENABLED`
  (`web-transport-proto` 0.8.0 `src/settings.rs:72–80`, `:252–253`).

**What is immature in one controller of quinn**: its BBR, by its own word and by what was measured here. Through the
relay at 150 ms, quinn's sender under `bbr` offers about 2.0 packets for each that crosses, the kernel's `bbr` 1.03;
under `cubic-restart` none of 40 far-jump sessions overflowed by 1 000 datagrams or more (the most 797), under `bbr`
29 and 27 of 40 in its two arms (`far-jump-two-modes.md` §4.1; *corrected 2026-12-26*, first given as 0 and 56 of 80) (**measured**,
runners and cloud hosts through the lab relay, no radio: [`evidence/sent-bytes.md`](evidence/sent-bytes.md) §2, §9;
[`../client/evidence/far-jump-two-modes.md`](../client/evidence/far-jump-two-modes.md)). Its defects in the source are
an open reading of the controllers by their code; [`transport-conclusions.md`](transport-conclusions.md) §1 *quinn's BBR against
BBRv3* has the reading to 0.11.18.

## 4. What quinn's trait, pacer and loss detection deny a controller

| | quinn-proto 0.11.19 | noq-proto 1.7.0 |
| --- | --- | --- |
| pacer's rate | 1.25 × window ÷ srtt always: `pacing.delay(smoothed_rtt, bytes_to_send, mtu, self.path.congestion.window(), now)` (`connection/mod.rs:627–633`); the controller's `pacing_rate` reaches only the path's stats (`connection/paths.rs:204`) | the controller's rate when it gives one: "`pacing_rate` (bytes/sec) sets the upper limit of how fast we're sending data, and takes precedence over `congestion_window` when present" (`connection/pacing.rs:89–110`); `send_quantum` bounds a burst (`connection/mod.rs:1358–1366`) |
| per-packet events | `on_sent(now, bytes, last_packet_number)` per transmit (`congestion.rs:20`); `on_ack` once per acknowledged packet with its send time and size (`connection/mod.rs:1618–1624`); `on_end_acks`; `on_congestion_event(now, sent, is_persistent_congestion, lost_bytes)`, bytes only (`congestion.rs:54–60`). Not given: the lost packets' numbers, the packet number on an ack | the same, plus `on_packet_sent(now, bytes, pn)`, `on_packet_lost(lost_bytes, pn, now)`, `on_cwnd_limited`, `on_spurious_congestion_event`, `on_ack_frequency_update` (`congestion.rs:20–109`) |
| a loss reordering caused | **none**: no `spurious` in `src/congestion*`; a cut stays. `main` at `72f03d462`: `on_spurious_congestion_event`, "Packets were incorrectly deemed lost … (for instance because of packet reordering)" (`quinn-proto/src/congestion.rs:63–67`), raised when an ack covers every packet deemed lost (`connection/mod.rs:1537–1539`, `:1636–1660`), Cubic restores its pre-cut state (`congestion/cubic.rs:239–245`); added 2025-10-07 (`531ca90e`, 92 lines in 6 files), unreleased | the same signal (`congestion.rs:82–86`), raised by `detect_spurious_loss` (`connection/mod.rs:2995`); Cubic, not marked experimental, saves its state at each cut and restores it (`congestion/cubic.rs:203`, `:243–249`) |
| stream resets | RESET_STREAM and STOP_SENDING (RFC 9000); no RESET_STREAM_AT (none in `src/`, nor in `main`); wtransport's `reset` (`wtransport` `src/stream.rs:92`), `stopped` (`:102`), `stop` (`:152`) | RESET_STREAM and STOP_SENDING; no RESET_STREAM_AT; web-transport-noq's `reset`, `stop`, `stopped` (`src/send.rs:55`, `:63`; `src/recv.rs:66`), as web-transport-quinn's (`send.rs:70`, `:80`; `recv.rs:70`) |
| units of `pacing_rate` | "Pacing rate (bits/s)" (`congestion.rs:95`) | "Pacing rate (bytes/s)" (`congestion.rs:144`) |
| BBR shipped | `bbr`, BBRv1 after Google QUICHE's, "Experimental! Use at your own risk." | `bbr3`, after draft-ietf-ccwg-bbr-05, 7 155 lines with 24 tests, "Experimental! Use at your own risk." (`congestion/bbr3/mod.rs:271–276`) |
| stream re-rank | `set_priority` sets the field only (patched here) | the same gap: `set_priority` sets the field only (`connection/streams/mod.rs:398–410`); its queue is rebuilt around per-path affinity and incremental streams (`:555–600`) |

**Derived.** On quinn, a controller of ours can set any window it likes, but on 0.11 it never learns that a cut was
spurious, so Cubic, `cubic-restart` and the loss bound keep every cut that reordering causes (*corrected 2026-12-26*:
first read as "lose nothing"). Our wrappers (`restart.rs`, `loss_bound.rs`) would have to pass the signal on to their
inner controller to gain from it. A rate-based controller (any BBR) can set its rate but its pacer is coupled to the
window, 1.25 windows a round trip, so its pacing gains do nothing and its queue is whatever its window leaves (already
on file: *On quinn's pacer any BBR is window-limited*, [`transport-conclusions.md`](transport-conclusions.md) §1).
`main` adds a configured cap, `max_outgoing_bytes_per_second` (`dc864005`, 2026-04-08), still not the controller's rate
(`connection/mod.rs:654–660` passes the window). A full BBRv3 keeps per-packet state; quinn's trait gives send time and
size per acked packet but not the packet numbers lost or acked, which noq's `on_packet_sent` and `on_packet_lost` do.
Neither stack's BBR is offered as finished by its authors.

**What the missing undo costs, measured on quinn's Cubic.** Through the lab relay at an 80 ms round trip and 20 Mbit, a 1 500-packet queue, a 40 × 64 KB fill, five
rounds, against Cubic's own no-jitter fill: 8.22× at ±2 ms of reordering jitter, 23.68× at ±10 ms; with the same
jitter delivered in sequence, 1.01× and 1.03×; and at ±2 ms with a threshold that removes the spurious losses, still
4.2×, "because *one* congestion event is worth that much" (**measured**, lab relay, no radio:
[`transport-conclusions.md`](transport-conclusions.md) §3 *Reordering, not jitter*). The relay reorders across up to
seven packets per packet independently; one LTE, 5G or Wi-Fi leg delivers in sequence (same section). **Theory**, not
measured: the undo fires when every packet deemed lost is later acknowledged, so where the relay drops none it restores
the window after the cut, and recovers part of that cost, never the time spent at the cut window; a path that also
drops a packet in that window does not trigger it.

## 5. The options in one frame

*Sources:* §2–§4 for quinn and noq, read now; Cloudflare quiche 0.30.2 and tokio-quiche 0.23.0 read now; the rest from
[`../native/quic-compared.md`](../native/quic-compared.md) §4.8, §5, §9.1 at its 2026-10 pins, **not re-read**.
"WT" is WebTransport over HTTP/3 as Chromium, Firefox and Safari speak it.

*Corrected 2026-12-26*: the columns *a reordering's cut undone* and *resets* added; A's, C's and D's cells corrected.
E–I's two new cells are **not read**.

| option | how | WT server | priority overtaking queued data | pacing by the controller | a reordering's cut undone | resets | migration, multipath, 0-RTT | licence, releases, advisories | rewritten | back |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A. quinn + Cubic** | `--congestion cubic` (or `cubic-restart`), the stack's own default | wtransport 0.7.2, ids from before draft 14 only (§3) | strict i32 rank + our 34-line patch | window-based, as Cubic expects | **no** at 0.11.19; yes with `main`'s 92-line commit carried, or a release that holds it | RESET_STREAM, STOP_SENDING; no RESET_STREAM_AT | server migration on (`server.rs:345`); no multipath; 0-RTT in the crate | MIT/Apache; 6 proto releases in 2026, after 194 days without one; 10 advisories in 2026, all fixed at our pin | nothing; with the undo, a patch re-ported at each upgrade until released | a flag |
| **B. quinn + our controller** | a `Controller` impl, as `restart.rs` and `loss_bound.rs` are | as A | as A | coupled to the window: a rate is reported, not used (§4) | as A, and our controller passes it on | as A | as A | as A | the controller's lines (`loss_bound.rs` is 188 code lines); a full BBRv3 ~2 000 (*derived*, transport-conclusions §1) | a flag |
| **C. quinn + a carried pacer patch** | B, plus the pacer reads `pacing_rate` when given: noq's form is a branch (`pacing.rs:109–111`) over `delay_at_rate` (`:179–229`) and `rate_capacity` (`:237–252`) | as A | as A | yes, with the patch | as B | as A | as A | as A; one more patch re-ported at each upgrade | B's lines + a patch of about 70 lines and a change to `delay`'s signature and its caller, which pass a window, not the metrics (*derived*, *corrected 2026-12-26* from "tens of lines"); the bits/s to bytes/s unit and a `send_quantum` not counted; a full BBRv3 also needs the lost and acked packet numbers, a larger patch | a flag; the patch off |
| **D. noq** | noq 1.7.0 + `web-transport-noq` 0.6.0 in place of wtransport | web-transport-noq (moq-dev), every draft's SETTINGS; its server API is web-transport-quinn's (`Server::accept`, `Request::accept`: `src/server.rs:163`, `:197`; web-transport-quinn's `:170`) | `set_priority` has quinn's gap; our patch re-ported onto a rebuilt queue | **yes**, in the stack; `bbr3` shipped, experimental | **yes**, released, Cubic included (§4) | RESET_STREAM, STOP_SENDING; no RESET_STREAM_AT | multipath, address discovery, NAT traversal drafts; 0-RTT | MIT/Apache; 14 releases since 0.16.0 (2026-03-09), 1.0.0 on 2026-06-15; RustSec lists none, which for a crate 1.x for six months is no evidence either way; 31 reverse dependencies on crates.io against quinn's 803 (2026-12-26); "running in production" in iroh since v0.96 (the authors, 2026-03-19) | the 1 618 stack-bound code lines re-pointed to two new crates, `websocket.rs`'s identity and helpers with them (§2); the WebTransport move is the same change as wtransport to web-transport-quinn on quinn (§6); the early-SETTINGS patch rewritten for web-transport-noq (whether it needs one is **not read**); **four** quinn patches re-ported: the three on quinn-proto, and `mtu-gso`, since noq keeps `MAX_TRANSMIT_DATAGRAMS = 20` and `MAX_TRANSMIT_SEGMENTS` 10 (`noq` `src/connection.rs:2050`, `:2057`; *corrected 2026-12-26* from three); `loss_bound.rs`'s `metrics()` passes its inner rate through (`:141–145`), so in bits/s read as bytes/s it would pace 8× fast (*derived*): its rate converted; the tests as §2 | a revert; the wire is unchanged |
| **E. Google QUICHE** | C++ server with its WT code, our server through FFI or rewritten in C++ | in tree, unreleased (`web_transport_only_client.h`, quic-compared §4.8) | RFC 9218 urgency; a send-order scheduler for WT (§9.1) | its own BBRv3 through `SendAlgorithmInterface` | not read | not read | migration; no multipath | BSD-style ([`../native/quic.md`](../native/quic.md) §2); **no releases**, no C API (§5) | the whole of `transport/` and a C++ build | a revert |
| **F. Cloudflare quiche / tokio-quiche** | Rust, sans-I/O | **none**: extended CONNECT and H3 datagrams only; no WT stream types in `src/h3/` (read now) | RFC 9218 urgency (`stream_priority`, `lib.rs:6350`) | BBR2 paced; Cubic unpaced (quic-compared §4.3) | not read | not read | probed migration; no multipath | BSD-2-Clause; 14 releases in 2026 | the WT layer itself, then all of A's | — |
| **G. msquic** | C library | **none** (quic-compared §4.8) | u16 priority, FIFO at equal | no controller hook | not read | not read | no multipath | MIT | the WT layer and HTTP/3, then all | — |
| **H. picoquic** | C, research-driven | picowt, in tree | strict u8, lower sooner | the richest hook | not read | not read | multipath at draft-20 | MIT; date tags, no releases | all of `transport/`, in C through FFI | a revert |
| **I. neqo, quic-go, s2n-quic** | Firefox's Rust; Go; AWS's Rust | neqo's experimental; webtransport-go; s2n-quic none | neqo `sendorder`; quic-go urgency; s2n-quic none | neqo and quic-go no hook, no BBR; s2n-quic's behind an unstable feature | not read | not read | — | — | all, and for quic-go another language | — |

**Eliminated on a sourced hard constraint:** F and G have no WebTransport server (the browsers' only QUIC); s2n-quic has
none either. **Kept but costed out by theory:** E and H rewrite the whole transport in another language, through a
library with no releases; I gives up a controller hook (neqo, quic-go) or a priority (s2n-quic). That leaves A, B, C
on quinn and D on noq.

## 6. Recommendation, and what would change it

**Theory.** Stay on quinn. Separate the two questions:

1. **The stack (this page):** quinn's record is a mature crate with a steady rate of fixed DoS advisories; its gaps for
   us are four small patches found by our tests, and one it has fixed upstream and not released: the spurious-loss
   undo, which binds Cubic as much as a BBR (*corrected 2026-12-26*: first read as no gap binding Cubic). The
   experimental label is on one controller, and the default controller is not experimental.
2. **The controller (T1; the controllers read by their specification and their code, then the controller decision):**
   whether the release keeps `bbr` is not this page's. If it chooses Cubic or `cubic-restart`, option A costs nothing
   on a path that delivers in sequence, and on one that reorders costs what §4 measured until the undo is carried
   (92 lines backported from `main`, and `restart.rs` passing it on). If it chooses a rate-paced BBR, option C is the
   cheapest route: a pacer patch of about 70 lines, plus, for a full BBRv3, a per-packet event patch, against D's new
   WebTransport layer and four re-ported patches.

**Does B1 move it?** *Theory.* Not to D. What D gives at once (the undo, the pacer, the per-packet events, released)
A–C reach with up to three carried patches, one of them upstream's own; D costs the WebTransport move, four re-ported
patches and a younger crate with a smaller user base. What moves is that A is no longer "nothing": whether to carry
the undo turns on how often readers' paths reorder, which this repository has not measured on a radio; on its one
ordered-jitter fixture the cost the undo removes is 1.01×–1.03×. *Decides:* a reordering cell on quinn's Cubic with
`main`'s commit backported against without, and how often a reader's path reorders.

**What would change it:**

* The controller decision chooses a full BBRv3 *and* the per-packet patch onto quinn is too large to carry: D, whose
  trait and pacer already give a BBRv3 what it needs; first a read of whether web-transport-noq needs our
  early-SETTINGS patch, and noq's BBRv3 against draft 07.
* Readers' paths are found to reorder and the undo does not backport cleanly, or patches pile up past three: D.
* quinn releases `main` (0.12): the undo comes with it, no patch. quinn upstream takes a pacer that reads the
  controller's rate (not at `72f03d462`, §4): C becomes A with a newer quinn.
* A quinn advisory left unfixed past a release, or a quinn release stopping for months while a fix we need waits: D, which inherits quinn's code. The one
  such stop so far, 194 days to 2026-03-09 (§3), ended with its fixes released, so it does not fire this (*added 2026-12-26*).
* wtransport stops releasing while a browser changes its WebTransport draft (it speaks only ids from before draft 14
  today, §3): web-transport-quinn in its place, still on quinn (its SETTINGS already cover draft 15). Its server API is
  web-transport-noq's, so this move is most of D's WebTransport cost paid on quinn.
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

The label is on one part, but one gap is in the library itself. quinn has been released since 2018; in 2026 it had ten
security advisories, all of the "a hostile peer can crash or exhaust the server" kind, and all fixed in the version we
run. Our own fixes to it are four, each under 35 lines.

The gap the first reading missed: when a link delivers packets out of order, the sender can wrongly decide some were
lost and slow down. The released quinn never notices the mistake, whichever controller we use, Cubic included. quinn's
unreleased development line does notice and undoes the slowdown, and so does the fork noq. Our lab measured that one
such mistake can make a transfer about four times slower on a relay that shuffles packets; on the same relay delivering
in order, there was no cost. So it matters where readers' paths reorder, which we have not measured on a radio.

quinn also denies a better BBR two things: its pacer (the part that spaces packets out) follows the window, not the
speed the controller asks for, and it does not tell a controller which packets were lost. noq has all three, and ships a
BBRv3, but its authors mark that experimental too; it is younger and far less used, and moving to it means replacing our
WebTransport library (which we may have to do anyway, since ours speaks only drafts from before 14) and re-doing four
patches. Other stacks either have no WebTransport for browsers, or are C or C++ with no releases.

So: keep quinn. Copy quinn's own undo (about 90 lines) if readers' paths turn out to reorder, until a quinn release
carries it. Choose the controller on its own evidence. If that choice is a BBR that must be paced at its own rate, a
patch of about 70 lines to quinn's pacer is cheaper than moving; move to noq if the patches we would carry pile up.

## Sources

Re-read 2026-12-26 from crates.io's tarballs: quinn-proto 0.11.19, noq-proto 1.7.0, noq 1.7.0, wtransport 0.7.2,
wtransport-proto 0.7.2, web-transport-quinn 0.15.0, web-transport-noq 0.6.0; quinn's `main` at `72f03d462` (2026-12-22),
github.com/quinn-rs/quinn; crates.io's version and reverse-dependency API. Read 2026-12-25 from crates.io's checksum-verified tarballs: quinn-proto 0.11.19, noq-proto 1.7.0, noq 1.7.0,
wtransport 0.7.2, web-transport-quinn 0.15.0, web-transport-noq 0.6.0, web-transport-proto 0.8.0, quiche 0.30.2,
tokio-quiche 0.23.0, h3 0.0.9, h3-webtransport 0.1.3; crates.io's version lists; rustsec.org's package pages for
quinn-proto, quinn, noq-proto, noq, quiche, wtransport, s2n-quic, h3 and the advisory pages named in §3; the noq
announcement, iroh.computer/blog/noq-announcement (2026-03-19). The rest at the pins of
[`../native/quic-compared.md`](../native/quic-compared.md) §11.
