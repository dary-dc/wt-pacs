# Should the transport be chosen by the link?

*Theory from what is measured, 2026-12-23, by a session that ran nothing; no run is part of this page. Every number is
labelled **measured** (a row on file, cited), **derived** (arithmetic on those rows, shown), **source** (an official
reference, quoted verbatim, read 2026-12-23) or **theory**. It starts from
[`fast-link.md`](fast-link.md) §7 as its review leaves it (`claude/fast-link-run` `2d42a6871`: no blocker, provisional
at 40 ms). Amended in place 2026-12-23 by its review's fix, still with no run; §4's table of misleading cases written by
the fix's review, theory only.*

## 1 · The decision

The owner's idea (2026-12-22): *perhaps a WebSocket from the start on a wired, clean link, QUIC with its fallback on a
wireless one.* The question: **does any rule that picks the transport by the link earn its code, for a page and for a
native app?**

| outcome | leads to |
| --- | --- |
| no cell parts WebTransport (WT) and the WebSocket (WS) by more than the bar in WS's favour, or none a client can recognise in time | no rule; WT stays the default, WS stays the fallback; say which test would reopen it |
| a cell parts them, and a client can tell it from its link before the choice costs more than it gains | the simplest rule that recognises it, with its harm table and a test |

**The bar** is the project's 5 % (`aa_rule.py`'s, [`fast-link.md`](fast-link.md) §7). **The answer (§6): no rule earns
its code today, for a page or for an app.** WS leads by more than the bar on two cells on file (*corrected 2026-12-23,
the page's review: was "the one clean cell"*). On the clean one QUIC's own start makes the lead, and the start varies
from visit to visit on one link, not by the link. On the other, a jitter model that reorders packets, it is (*theory*)
how quinn's loss detection meets reordering, which only the server sees. No page on a desktop can see whether it is wired,
and what a native client sees is the first hop, not the path.

## 2 · What each transport wins and loses (measured, then derived)

Arms: **WT**, the product's WebTransport session and server; **WS**, the product's WebSocket over kernel TCP. Metrics:
**F** the fill of `dbts_b1` frames 0–15 (34.4 MB), **J** a jump to frame 40 during it, **G** the largest wait between
two frames. A ratio is WS ÷ WT (below 1: WS sooner).

| link (rate · round trip · loss) | F | J | G | where measured |
| --- | --- | --- | --- | --- |
| 1 Gbit/s · 5 ms · clean | ×1.01, not conclusive | — | — | [`fast-link.md`](fast-link.md) §7, CI runner, one run |
| 1 Gbit/s · 40 ms · clean | ×1.27 (WT fast start ×0.55 of WS, slow ×1.01), not conclusive | — | — | the same |
| 1 Gbit/s · 150 ms · clean | ×1.00, WS **worse** by 2.6 % against the A/A | — | — | the same |
| 300 Mbit/s · 40 ms · clean | **×0.88**, WS **better** (WT fast start ×0.82 of WS, n = 1; slow ×1.14, n = 9) | — | ×0.37–0.38 (G 63–64 for H2 and WS together, against WT's 169 ms) | the same |
| 90 Mbit/s · 2 ms · clean | tie; scroll tie | — | — | [`../../design/wire.md`](../../design/wire.md) §1 *Timed since*, the relay, 11 rounds |
| 90 Mbit/s · 2 ms each way (4 ms round trip, *derived*) · a uniform 10 ms jitter that reorders, 2 000-packet queue (ENT, `stacks.md` §3's "enterprise Wi-Fi") | **×0.842**, WS **better** (H2-fill ×0.847); cut by the 12 h stop at 42 of 64 visits, **unbalanced**, five paired rounds | — | — | [`stacks.md`](stacks.md) §6.1, §6.3, §6.5 item 2, the relay, Chromium 157, the 11-18 build |
| 90 Mbit/s · 10 ms each way (PUB), and 50 Mbit/s · 19 ms each way, 0.1 % loss (LTE without its blackout) (AD) | — | an ask for the last frame during a fill, ask → its last byte: ×0.718 (PUB), ×0.448 (LTE), WS **better** | — | [`stacks.md`](stacks.md) §6.1 (AD), the same run |
| 20 Mbit/s · 40 ms · 1–3 % loss, random or bursts, both senders `bbr` | ×1.01–1.06, WS **worse** | ×0.81–0.94 (better at `r3-40` only) | not conclusive | [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11, the relay's model, two runs |
| 20 Mbit/s · 150 ms · 1–3 % loss, both `bbr` | ×1.05–1.14, WS **worse** | ×0.49–0.57, WS **better** | WS better at all four lossy forms | the same |
| 20 Mbit/s · 20 ms · 1 % loss in bursts, both `cubic` (quinn's `cubic-restart`) | ×0.962, WS **better** | — | worst gap's p99 ×0.871, WS better | [`stacks.md`](stacks.md) §6.1 (LOSS, HOL), the relay, Chromium 157 |
| 50 Mbit/s · 19 ms · 0.1 % loss, a 40 ms blackout every 30 s | ×0.859, not conclusive | — | — | the same (LTE) |
| 20 Mbit/s · 40 ms · 1 % loss | first picture ties (777 against 830 ms); fill not conclusive | — | — | `wire.md` §1, the relay |

**The scroll** has one row on file with both transports, the 90 Mbit/s · 2 ms tie; `a-jump-during-a-fill.md`'s S is WT
against itself, with no WS arm (`docs/transport/` and `docs/design/` searched, 2026-12-23).

**The jump is WT's release, not WebTransport.** WS's J lead under loss is WT's server finishing the frames it had
started before the asked one; it shows on the clean forms too. The fix in review stops those frames and brings WT's J
0.7–0.9 s sooner (**measured** on its own forms, `claude/jump-wait:docs/transport/evidence/a-jump-during-a-fill.md`, not
in one run with WS). So J is not a property of the link and does not enter a rule. AD's lead (×0.718 and ×0.448) is an
ask during a fill as well, on the 11-18 build. *Theory, not read from AD's rows:* the same cause, the ask waiting for
quinn's default send window (10 MB, unchanged since) to free behind the fill's frames. The fix reaches AD only where
the ask drops those frames from the want, as J's jump does. Where they stay wanted, the stop does not run, and the next
change that page names, the server's send window, is the one that would.

**The server's CPU** (**measured**, [`stacks.md`](stacks.md) §6.1, one 4-core container, Chromium 157 headless, the relay
at ≤ 90 Mbit/s, clean): WS costs the server ×0.145 of WT's ticks a GB (WT 573 ticks a GB, 5.73 s of a core at 100 ticks a second), the
browser ×0.695. *Derived*: at 1 Gbit/s (0.125 GB/s) WT holds ~0.72 of that box's core per reader, WS ~0.10. This is a
cost per byte whatever the reader's link: it argues about how many readers one server holds, not about which link gets
which transport.

**Under loss the sign follows the senders, not the link** (**measured**): with both senders on Cubic (11-18) WS filled
×0.962 of WT's time at 20 ms; with both on `bbr` (12-22) ×1.01–1.06 at 40 ms and ×1.05–1.14 at 150 ms, where quinn's
`bbr` overflowed the queue an order of magnitude more than the kernel's ([`exact-frames-under-loss.md`](exact-frames-under-loss.md)
§11). Neither gap exceeds the bar in WS's favour at 20–40 ms (with both on `bbr` WS is up to 6 % behind, past the bar in
WT's favour), and both are owned by the controller questions
([`../design.md`](../design.md) T1), not by a choice of transport.

**Where they part by more than the bar, in WS's favour, on F:** two cells (*corrected 2026-12-23, the page's review:
was "only 300 Mbit/s · 40 ms"; ENT was on file in [`stacks.md`](stacks.md) and left out*).

* **300 Mbit/s · 40 ms, clean, one run** (**measured**). There, after frame 0 the two starts take about the same time;
  WT's loss is a start ~300 ms late in 9 of 10 visits (F0 534 against WS's 442 ms) (**measured**, `fast-link.md` §7). At
  1 Gbit/s · 40 ms the same slow start was 5 of 10 visits and WS still trailed (×1.27 of WT's median). **What makes the
  slow start is not isolated** and has its own run in flight; until it lands, every 40 ms verdict is provisional.
* **ENT, a uniform 10 ms jitter that reorders, at 90 Mbit/s** (**measured**, with the limits `stacks.md` gives it):
  WS ×0.842, H2-fill ×0.847, both senders Cubic. Every arm's fill took ~18× the prediction (WT 176 s against ~9.6 s),
  and the kernel's TCP arms bore it better (×0.84–0.86). The run was cut by its 12 h stop at 42 of 64 visits:
  **unbalanced**, five paired rounds, each arm's n = 5 (§6.5 item 2). The page that measured it calls it "a property of
  this jitter model, not of a radio: the enterprise row is not decided here" (§6.3). Chromium 157, the 11-18 build, the
  TUN relay. The 90 Mbit/s · 2 ms tie above is that rate without the jitter: it settles nothing about reordering.

The second cell is a wireless form (**measured**, with ENT's limits): the one WS lead on file that is not WT's start is
on the opposite side of the owner's split, "a WebSocket on a wired, clean link, QUIC on a wireless one".

**What sees reordering.** What parts the arms at ENT is read as the reorder, not loss (`stacks.md` §6.3): its form has
no loss term, so any drop is the 2 000-packet queue's (*theory*, from the form).
* *A page:* nothing. `navigator.connection` has no such field (§3), Chromium's WebTransport has no `getStats`, and a
  WebSocket has none. A page sees only a slow fill, which does not say why (*theory*).
* *The system:* none of §4's fields describes the path past the first hop (**source**, §4).
* *The server* (**source**, quinn-proto 0.11.19 as `Cargo.lock` resolves it, read 2026-12-23): quinn declares a packet
  lost when `packet_too_old || largest_acked_packet >= packet + packet_threshold`, with `packet_threshold: 3` and
  `time_threshold: 9.0 / 8.0` by default, "Maximum reordering in packet number space before FACK style loss detection
  considers a packet lost. Should not be less than 3, per RFC5681." (`src/config/transport.rs`,
  `src/connection/mod.rs` `detect_lost_packets`). Nothing in the crate changes either value during a connection, and
  the server sets neither (`server/src/`, searched). Each such loss adds to `lost_packets` and, for an ack-eliciting
  packet, calls `on_congestion_event`. The kernel adapts (**source**, `Documentation/networking/ip-sysctl.rst` as
  docs.kernel.org renders it, read 2026-12-23; the C source was not read, git.kernel.org refused this container):
  `tcp_reordering` "Initial reordering level of packets in a TCP stream. TCP stack can then dynamically adjust flow
  reordering level between this initial value and tcp_max_reordering", defaults 3 and 300; `tcp_recovery` 0x1 "enables
  RACK loss detection, for fast detection of lost retransmissions and tail drops, and resilience to reordering", and
  0x2 "makes RACK's reordering window static (min_rtt/4)", off by default. `tcp_info` reports it per socket:
  `tcpi_reordering` and `tcpi_reord_seen` "reordering events seen" (`linux/tcp.h`, this container's 6.8 headers).
* *Theory from these sources:* under ENT's reorder, quinn takes reordered packets for lost and cuts its window at each,
  and the kernel widens its reordering window and does not. That fits ENT's sign; it is not shown by ENT's rows, which
  carry no loss counts. The server could see it: the kernel's `tcpi_reord_seen` on the WebSocket side, quinn's
  `lost_packets` against what the relay dropped on the QUIC side. From quinn's counters alone the server cannot tell
  reordering from loss, and on the lossy rows WS is not ahead with both on `bbr`.

*Derived, the stake:* on the clean cell, ~190 ms on a 1.5 s fill in each of 9 visits in 10, none in the tenth (300 · 40,
WT's slow start 1 532 against WS's 1 339 ms; *corrected 2026-12-23, the page's review: was "~175 ms" from the cell's
medians, which `fast-link.md` §7 says describe neither start*). A rule must also tell that link from 1 Gbit/s · 40 ms,
where WS loses ~375 ms in a fast start (843 against 468) and ties in a slow one (843 against 849). On ENT, ~16 % of a
fill that took minutes on the relay, a number of that jitter model, not of a reader's wait.

## 3 · What a page can know

**The link's type** (**source**, the Network Information API, WICG draft): "The type attribute, when getting, returns
the connection type that the user agent is using." Which browsers expose it (**source**, MDN's
browser-compat-data 8.1.14, `api.NetworkInformation.type`, quoted):

| browser | `type` | `downlink` / `rtt` |
| --- | --- | --- |
| Chrome desktop | `"version_added": "61", "partial_implementation": true, "notes": "Only supported on ChromeOS"` | 61; "The value is never greater than 10 Mbps, as a non-standard anti-fingerprinting measure." / "never greater than 3000 ms" |
| Chrome Android | 38 | 38, the same notes |
| Edge | `false` | mirrors Chrome |
| Firefox | added 31, removed 32 (desktop); removed 99 (Android) | `false` |
| Safari, Safari iOS | `false` | `false` |
| WebView Android | 50 | 50 |

So **a page on Windows, macOS or Linux cannot learn that its computer is wired**, in any browser; Chrome on Android
and ChromeOS can. What the spec rounds: `downlink` "rounded to nearest multiple of 25 kilobits per second", `rtt`
"rounded to nearest multiple of 25 milliseconds", both "excluding connections made to private address space"
(**source**, the spec). Chromium caps `downlink` at 10 Mbit/s (**source**, MDN above): it cannot tell 300 Mbit/s from
1 Gbit/s, the one distinction §2 would need.

**When it would mislead even where it exists** (*theory*): the type is the first hop's. A wired computer behind a lossy
or long path reads `ethernet`; there §2's lossy rows put WS at ×0.96–1.14 of WT's F, by sender. A clean Wi-Fi reads `wifi`; nothing
on file says WT gains there over WS, and the phone's Wi-Fi loss was congestive ([`../design.md`](../design.md) T1).

**What a page can measure** (*theory*, from the product as built): the first frames' arrival rate and the time to
frame 0, in the downloader, with no API; the round trip only as the dial's time to first byte, since Chromium's
WebTransport has no `getStats` ([`../design.md`](../design.md) §Gaps). The server sees more: quinn's round-trip
samples, losses and window per connection, the kernel's `tcp_info` per WebSocket; the visit report carries none of it
today (the same §Gaps).

## 4 · What a native client knows (source)

| system | link type | the system's rate | metered | the change event | permission |
| --- | --- | --- | --- | --- | --- |
| Android | `NetworkCapabilities.hasTransport`: `TRANSPORT_ETHERNET` "Indicates this network uses an Ethernet transport.", `TRANSPORT_WIFI`, `TRANSPORT_CELLULAR`, `TRANSPORT_VPN` "Indicates this network uses a VPN transport." | `getLinkDownstreamBandwidthKbps()`: "This always only refers to the estimated first hop transport bandwidth." | `NET_CAPABILITY_NOT_METERED` "is set for networks that do not bill the user for consumption of bytes"; `isActiveNetworkMetered()` | `NetworkCallback.onCapabilitiesChanged`: "Called when the network corresponding to this request changes capabilities but still satisfies the requested criteria."; `onLost`, `onAvailable` | `registerDefaultNetworkCallback`: "Requires `Manifest.permission.ACCESS_NETWORK_STATE`", protection level "normal" |
| Apple (iOS 12, macOS 10.14 on) | `NWPath.usesInterfaceType(_:)`; `NWInterface.InterfaceType` `.wiredEthernet`, `.wifi`, `.cellular`, `.other` "used for communication over virtual networks or networks of unknown types" | none; from iOS and macOS 26, `NWPath.linkQuality`, "Represents the link quality measurement of the link layer network attachment": `unknown`, `minimal`, `moderate`, `good` | `isExpensive`: "an interface that is considered expensive, such as Cellular or a Personal Hotspot"; `isConstrained`: "an interface in Low Data Mode" | `NWPathMonitor.pathUpdateHandler`: "A handler that receives network path updates." | none named on these pages |
| Windows (10 on) | `NetworkAdapter.IanaInterfaceType`: "6: Ethernet", "71: IEEE 802.11 wireless LAN", "243: WWAN (cellular/mobile broadband)" | `InboundMaxBitsPerSecond`: "represent the maximum theoretical speeds of the network adapter hardware, not the actual available bandwidth on the current connection" | `NetworkCostType` `Unrestricted`, `Fixed` "unrestricted up to a specific limit", `Variable` "costed on a per-byte basis" | `NetworkInformation.NetworkStatusChanged`: "Occurs when the network status changes for a connection." | none named on these pages |
| Linux (NetworkManager) | `PrimaryConnectionType`: "The connection type of the "primary" active connection being used to access the network." | `Device.Wired.Speed`: "Design speed of the device, in megabits/second (Mb/s)." | `Metered`: "Indicates whether the connectivity is metered." | `StateChanged`: "NetworkManager's state changed." | not read |

Sources: developer.android.com `NetworkCapabilities`, `ConnectivityManager`, `ConnectivityManager.NetworkCallback`,
`Manifest.permission`; developer.apple.com `Network` (`NWPath`, `NWPathMonitor`, `NWInterface.InterfaceType`, read as
their documentation JSON); learn.microsoft.com `Windows.Networking.Connectivity` (`NetworkAdapter`, `NetworkCostType`,
`NetworkInformation.NetworkStatusChanged`); networkmanager.dev D-Bus API (`org.freedesktop.NetworkManager`,
`.Device.Wired`). Android itself advises against the type: "Generally, apps should normally have little reason to check
for the type of transport".

**Every system reports the first hop** (its own words: "first hop", "maximum theoretical speeds of the network adapter
hardware", "Design speed", "link layer network attachment"). What §2 turns on is the path: its loss, its round trip,
its bottleneck, and whether it passes UDP. So, *theory*: a wired computer behind a slow line reads Ethernet at 1 000
Mb/s; Wi-Fi before a mobile router reads Wi-Fi at the radio's rate (Apple marks a Personal Hotspot `isExpensive`, the
others' words read here do not say they detect one); behind a VPN, Android adds `TRANSPORT_VPN` and Apple `.other`,
and the tunnel decides what QUIC meets, which no field above describes.

**When the link's type misleads** (*added 2026-12-23 by the fix's review, at the owner's word; theory only, no run*).
Rule B reads Ethernet as "WS" and anything else as "WT, WS on failure". *Real for our readers* is a **judgement**: no
field data says who reads from where (§6, *Scope*). *What it costs* uses §2's rows and their fixtures only.

| case | what the type reads | real for our readers? (**judgement**) | how one would know | what the wrong choice costs |
| --- | --- | --- | --- | --- |
| a wired computer behind a slow or lossy line (a small site's DSL, a WAN to a central server) | Ethernet, at the adapter's rate (§4) | likely: a reading room off the server's own site | the server's round-trip and loss per connection (quinn's, `tcp_info`); the visit report carries neither today (§3) | WS on a lossy path: ×1.01–1.14 of WT's F with both on `bbr`, a tie with both on Cubic (**measured**, relay, §2); and a port change then ends the session (*theory*), which WT survives (**measured**, §5) |
| Wi-Fi before a mobile router (a 4G or 5G router, a phone's hotspot) | Wi-Fi; Apple alone marks a Personal Hotspot `isExpensive` (§4) | likely for a reader on call away from a site | the same server counters; nothing on the reader's side names the cellular hop | rule B picks WT, rule A's choice; on LTE's form WS is ×0.859 of WT's F, not conclusive (**measured**, relay): no cost shown, none ruled out |
| a VPN | Android `TRANSPORT_VPN`, Apple `.other`; Windows and Linux report the tunnel's adapter (*not read* for its type value) | likely: remote access to a hospital network often runs through one | whether QUIC's dial completes (the field UDP-failure rate, §6) | a tunnel that drops UDP and does not read as Ethernet: WT first, a 4 s blank with a timeout fallback (4 004 ms, **measured**), no picture with it off; that is rule A's cost too, and the fallback, not the type, removes it |
| a dock (a laptop wired at a desk, on Wi-Fi when moved) | flips Ethernet ↔ Wi-Fi mid-session (§5, rule B) | likely: a laptop that moves between desk and ward | the change event (§4) | usually one network behind both: two transports for one path. The address changes either way and both re-dial in a page (§5); no row says either choice loses |
| a wired hospital network behind a proxy or a firewall that blocks UDP | Ethernet | likely: a managed network that allows HTTPS out and little else | the dial outcome, remembered per host (rule A's fallback); a TLS-inspecting proxy that breaks the WebSocket's upgrade is *not read* | WS by type is right here, for the firewall's reason, not the cable's; where the proxy breaks the upgrade too, neither transport reaches the server |

What the table says (*theory*): in each case the cost is set by the path (its loss, its UDP filtering, a change of
address), which the type does not carry; where rule B is right, it is right for a reason the fallback already handles.

## 5 · The rules, simplest first (theory on §2's rows)

| rule | the reader it harms, and by how much | a change of link mid-session |
| --- | --- | --- |
| **A. Always WT, WS on failure** (the race already built, `ARCHITECTURE.md` §The TCP fallback, off) | 300 · 40 clean, in a slow start: up to ×1.14 of WS's F, ~190 ms (**measured**, one run); with the fallback off, a network that impairs UDP: no picture; with a timeout fallback, 4 s blank (**measured**: a swallowed dial costs 4 004 ms); with the race, one extra dial | a new address ends either transport in a page (Chromium's WebTransport does not migrate, source read; TCP is its 4-tuple); the re-dial is paid either way |
| **B. By link type** | a page on a desktop cannot apply it (§3): it is rule A there. On Chrome Android, `ethernet` is rare (*theory*); `wifi` → WT is rule A. In an app: wired behind a lossy path gets WS, ×0.96–1.14 of WT's F by sender (**measured**, relay) | the type flips on a dock or an undock; the session is re-dialled anyway, so the choice is re-made for free |
| **C. By a measurement in the first second, remembered for the host** | switching inside the visit: after frame 0 WT's slow start costs only its F − F0 lead, 991 against 897 ms at 300 · 40 (≤ 94 ms, **measured**), and a WS dial with the opening ask costs ~3 round trips, 120 ms at 40 ms, plus TCP's ramp (**derived**): it loses. Remembered: WT's start was fast or slow visit by visit on one link, in no order of rounds (**measured**, `fast-link.md` §7), so the memory learns the last visit's start, not the link | a moved computer carries a remembered choice to a link it was not measured on, until the next measurement |
| **D. The server's choice** (it sees the round trip and losses, §3) | for a start, the same as C, one visit late, and code on both ends. One row on file is a link where the server's view could pick WS and be right: ENT, reordering, which the kernel's `tcp_info` counts and quinn's counters do not tell from loss (§2; *corrected 2026-12-23, the page's review: was "no row on file shows a link where the server's view would pick WS and be right"*). It harms whoever it misreads: a lossy path taken for a reordering one gets WS at ×1.01–1.14 of WT's F with both on `bbr` (**measured**, relay) | as C |

**A race to frame 0** (both dialled, both servers pushing frame 0, the transport whose frame 0 lands first kept, the
other closed; *derived* on §2's rows unless marked). It is not the race built: that one keeps the session ready first and
puts the opening fill on one URL alone, "since in both URLs both servers would push it"
([`../../CLIENTS.md`](../../CLIENTS.md) §The race), and a ready session predicts nothing about WT's start.
* *What it wins.* At 300 · 40, slow start (9 visits in 10): WS's F0 442 beats WT's 534, so WS is kept, F 1 339 against
  1 532 ms. While both push frame 0 they share the bottleneck: 2.15 MB is 57 ms of a 300 Mbit/s link, so the race wins
  ~135–190 ms on such a visit. Fast start (1 in 10): WT's F0 204 wins, WT is kept, and the shared link costs it up to
  57 ms. At 1000 · 40, slow (5 in 10): WS's F0 447 beats WT's 514, WS is kept at 843 against WT's 849, a tie, less up to
  17 ms of shared link; fast: WT is kept and pays up to 17 ms. At 5 ms and 150 ms, and on the lossy rows, F0 per arm is
  not on this page's rows; the lossy first pictures tie (777 against 830 ms), so frame 0 picks nearly at random while F
  parts by sender. ENT's lead builds over a fill of minutes (*theory*): its frame 0 need not show it.
* *What it costs.* The server: a second handshake every visit (QUIC, and TCP, TLS 1.3 and the upgrade), and the
  loser's frame 0 until its close lands, up to one frame, 2.15 MB, ~6 % of the 34.4 MB fill. At WT's 573 ticks a GB
  that is ~1.2 ticks, ~12 ms of a core, when WT loses, ×0.145 of it when WS loses. The wire: the same ≤ 2.15 MB on the
  reader's link every visit, a metered reader's included. The client: `race-session.ts` taught to keep the first frame's
  transport and drop the other's frames, against the design it states.
* *Why it does not earn its code (theory).* Its whole win is WT's slow start at 300 · 40, a sender defect with its own
  run in flight. Once that is fixed, WT's fast-start F0 (170–237 ms) beats TCP's (438–468 ms) on every clean 40 ms row,
  so the race keeps WT every time and pays a doubled frame 0 on every visit. It is worth costing again only if the
  start-mode fix leaves WS ahead (§6's test).

**A computer on Wi-Fi moving between access points** (*theory*): within one network the address is usually kept and
both transports survive a pause and a burst of loss, and the lossy rows (§2) part them by sender, not by link. Between subnets the
address changes and both are re-dialled in a page. A NAT that changes only the port keeps WT alive (**measured**,
16 of 16 at 40 ms, one server endpoint, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival) and ends a
TCP connection (*theory*): the one change of link that favours WT.

## 6 · The verdict, with its scope

**A page: no rule; the verdict is kept with ENT in the table.** Rule B cannot be read on a desktop. C learns a
per-visit start, not a link, and switching inside a visit, or racing to frame 0, costs more than it wins on the rows on
file. D is the one rule with a row behind it, ENT (*corrected 2026-12-23, the page's review: was "C and D learn a
per-visit start"*), and three things hold it back. ENT is a jitter model its own page calls not a radio, measured
unbalanced on the 11-18 build. The server cannot tell reordering from loss on the QUIC side. And the cause ENT points
to is the stack's, not the transport's (*theory*, §2): quinn's fixed reorder thresholds (`packet_threshold`,
`time_threshold`, both `TransportConfig` settings) against the kernel's adaptive one. A change there reaches every
reader on the QUIC server; a switch reaches only those the server guesses right. Rule A stays; whether its fallback is
on waits, as before, on a field rate of UDP failures.

**An app: no rule by link type either.** The system's fields describe the first hop and the bill, not the path; the
change event is worth having for survival (re-dial or re-bind at once, rather than after a 6.55 s loss detection,
`ARCHITECTURE.md` §Session survival), not for choosing the transport. `NOT_METERED`, `isExpensive`, `isConstrained` and
`NetworkCostType` belong to the asking policy ([`../../adr/asking-policy.md`](../../adr/asking-policy.md)), not here.

**Scope.** Every comparison is from one CI runner model with Chrome 158 headless (clean, one run), the relay's
20 Mbit/s model (lossy, two runs) or its 90 Mbit/s jitter model (ENT and AD, Chromium 157, the 11-18 build, ENT
unbalanced), one series; no phone, no real Wi-Fi, no Safari or Firefox, no field data. The
40 ms clean verdicts are **provisional** until the QUIC start is explained.

**What would reopen it, and the smallest test.** *Prediction (theory):* once WT's slow start is removed, WT fills no
slower than WS on every clean cell, as its fast starts already do (×0.55 at 1000 · 40, ×0.82 at 300 · 40, one visit).
*Refuted if* the start-mode run's fix leaves WS ahead of WT by more than 5 % by `aa_rule.py` at 300 · 40 or 1000 · 40.
The smallest test is that run's own after-arm with WS interleaved: the two 40 ms cells, ten rounds, one runner, and
one reordering cell, ENT's form (90 Mbit/s, 2 ms each way, a uniform 10 ms reorder, 2 000 packets) on the relay that has
it (`stacks.md` §5), WT against WS, balanced, on today's build. *Refuted at ENT if* WS still leads by more than 5 %; then
the first change to cost is quinn's reorder thresholds on the server, for every reader, and rule D only if WS still leads
after it. Only a refutation reopens a rule, and then rule D, the only one that sees the path.

## 7 · For the owner, in plain words

The idea was to use a plain WebSocket on a good wired link and our QUIC connection on wireless. Three things stand in
the way. First, the WebSocket is clearly ahead on two of the links we have measured, not one as this page first said.
On a clean 300 Mbit/s link with a 40 ms round trip it wins by about 0.19 s on a 1.5 s load, nine loads in ten, only
because our QUIC connection started about 0.3 s late. That late start comes and goes from one load to the next on the
same link, so it is a fault of our sender to fix (a run is looking for it), not a fact about the link. The other is a
simulated office Wi-Fi that shuffles the order of packets. There the WebSocket was about 16 % faster. Our reading of the code, not yet
measured, is that Linux's TCP learns to tolerate shuffled packets while the QUIC library we use treats them as lost
and slows down. That points
to a setting of our server, not to the link type, and it is a wireless link, the opposite of the idea. That test was
also cut short and uneven, on an older build, so we will repeat it before changing anything. Starting both
connections and keeping whichever delivers the first image first would win only while the late start lasts, and costs
an extra image's worth of data on every load. On lossy links the winner changed with how each server
paces its sending (the WebSocket 4 % faster in one run, 1–14 % slower in another), and the WebSocket's lead on a jump
was our server's own delay, which a fix in review removes. Second, a web page cannot
tell whether a desktop is wired: no browser on Windows, macOS or Linux tells it, and Chrome rounds any speed above
10 Mbit/s down to 10. Third, a native app can tell, but only about the first cable or radio: a wired PC behind a slow
hospital line looks as fast as one next to the server. So no rule is worth its code now. The WebSocket stays as the
fallback for networks that block UDP. If, after the late start is fixed, the WebSocket still wins a clean link by more
than 5 %, or still wins the shuffled-packet link after our server's setting is tried, we look again, with the server
choosing from what it sees of the path.
