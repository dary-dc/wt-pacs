# Should the transport be chosen by the link?

*Theory from what is measured, 2026-12-23, by a session that ran nothing; no run is part of this page. Every number is
labelled **measured** (a row on file, cited), **derived** (arithmetic on those rows, shown), **source** (an official
reference, quoted verbatim, read 2026-12-23) or **theory**. It starts from
[`fast-link.md`](fast-link.md) §7 as its review leaves it (`claude/fast-link-run` `2d42a6871`: no blocker, provisional
at 40 ms).*

## 1 · The decision

The owner's idea (2026-12-22): *perhaps a WebSocket from the start on a wired, clean link, QUIC with its fallback on a
wireless one.* The question: **does any rule that picks the transport by the link earn its code, for a page and for a
native app?**

| outcome | leads to |
| --- | --- |
| no cell parts WebTransport (WT) and the WebSocket (WS) by more than the bar in WS's favour, or none a client can recognise in time | no rule; WT stays the default, WS stays the fallback; say which test would reopen it |
| a cell parts them, and a client can tell it from its link before the choice costs more than it gains | the simplest rule that recognises it, with its harm table and a test |

**The bar** is the project's 5 % (`aa_rule.py`'s, [`fast-link.md`](fast-link.md) §7). **The answer (§6): no rule earns
its code today, for a page or for an app.** The one clean cell where WS leads is made by QUIC's own start, which varies
from visit to visit on one link, not by the link; no page on a desktop can see whether it is wired; and what a native
client sees is the first hop, not the path.

## 2 · What each transport wins and loses (measured, then derived)

Arms: **WT**, the product's WebTransport session and server; **WS**, the product's WebSocket over kernel TCP. Metrics:
**F** the fill of `dbts_b1` frames 0–15 (34.4 MB), **J** a jump to frame 40 during it, **G** the largest wait between
two frames. A ratio is WS ÷ WT (below 1: WS sooner).

| link (rate · round trip · loss) | F | J | G | where measured |
| --- | --- | --- | --- | --- |
| 1 Gbit/s · 5 ms · clean | ×1.01, not conclusive | — | — | [`fast-link.md`](fast-link.md) §7, CI runner, one run |
| 1 Gbit/s · 40 ms · clean | ×1.27 (WT fast start ×0.55 of WS, slow ×1.01), not conclusive | — | — | the same |
| 1 Gbit/s · 150 ms · clean | ×1.00, WS **worse** by 2.6 % against the A/A | — | — | the same |
| 300 Mbit/s · 40 ms · clean | **×0.88**, WS **better** (WT fast start ×0.82 of WS, n = 1; slow ×1.14, n = 9) | — | ×0.37 (G 63 against 169 ms) | the same |
| 90 Mbit/s · 2 ms · clean | tie; scroll tie | — | — | [`../../design/wire.md`](../../design/wire.md) §1 *Timed since*, the relay, 11 rounds |
| 20 Mbit/s · 40 ms · 1–3 % loss, random or bursts, both senders `bbr` | ×1.01–1.06, WS **worse** | ×0.81–0.94 (better at `r3-40` only) | not conclusive | [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11, the relay's model, two runs |
| 20 Mbit/s · 150 ms · 1–3 % loss, both `bbr` | ×1.05–1.14, WS **worse** | ×0.49–0.57, WS **better** | WS better at all four lossy forms | the same |
| 20 Mbit/s · 20 ms · 1 % loss in bursts, both `cubic` (quinn's `cubic-restart`) | ×0.962, WS **better** | — | worst gap's p99 ×0.871, WS better | [`stacks.md`](stacks.md) §6.1 (LOSS, HOL), the relay, Chromium 157 |
| 50 Mbit/s · 19 ms · 0.1 % loss, a 40 ms blackout every 30 s | ×0.859, not conclusive | — | — | the same (LTE) |
| 20 Mbit/s · 40 ms · 1 % loss | first picture ties (777 against 830 ms); fill not conclusive | — | — | `wire.md` §1, the relay |

**The jump is WT's release, not WebTransport.** WS's J lead under loss is WT's server finishing the frames it had
started before the asked one; it shows on the clean forms too. The fix in review stops those frames and brings WT's J
0.7–0.9 s sooner (**measured** on its own forms, `claude/jump-wait:docs/transport/evidence/a-jump-during-a-fill.md`, not
in one run with WS). So J is not a property of the link and does not enter a rule.

**The server's CPU** (**measured**, [`stacks.md`](stacks.md) §6.1, one 4-core container, Chromium 157 headless, the relay
at ≤ 90 Mbit/s, clean): WS costs the server ×0.145 of WT's ticks a GB (WT 573 ticks a GB, 5.73 s of a core at 100 ticks a second), the
browser ×0.695. *Derived*: at 1 Gbit/s (0.125 GB/s) WT holds ~0.72 of that box's core per reader, WS ~0.10. This is a
cost per byte whatever the reader's link: it argues about how many readers one server holds, not about which link gets
which transport.

**Under loss the sign follows the senders, not the link** (**measured**): with both senders on Cubic (11-18) WS filled
×0.962 of WT's time at 20 ms; with both on `bbr` (12-22) ×1.01–1.06 at 40 ms and ×1.05–1.14 at 150 ms, where quinn's
`bbr` overflowed the queue an order of magnitude more than the kernel's ([`exact-frames-under-loss.md`](exact-frames-under-loss.md)
§11). Neither gap exceeds the bar at 20–40 ms, and both are owned by the controller questions
([`../design.md`](../design.md) T1), not by a choice of transport.

**Where they part by more than the bar, in WS's favour, on F:** only 300 Mbit/s · 40 ms, clean, one run (**measured**).
There, after frame 0 the two starts take about the same time; WT's loss is a start ~300 ms late in 9 of 10 visits
(F0 534 against WS's 442 ms) (**measured**, `fast-link.md` §7). At 1 Gbit/s · 40 ms the same slow start was 5 of 10
visits and WS still trailed (×1.27 of WT's median). **What makes the slow start is not isolated** and has its own run
in flight; until it lands, every 40 ms verdict is provisional.

*Derived, the stake:* the most a perfect rule could win on these rows is ~175 ms on a 1.5 s fill (300 · 40, WT's median
1 514 against WS's 1 339 ms), on links of a rate it must also tell from 1 Gbit/s, where the same rule loses ~180 ms
(WS 843 against WT 664).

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

## 5 · The rules, simplest first (theory on §2's rows)

| rule | the reader it harms, and by how much | a change of link mid-session |
| --- | --- | --- |
| **A. Always WT, WS on failure** (the race already built, `ARCHITECTURE.md` §The TCP fallback, off) | 300 · 40 clean, in a slow start: up to ×1.14 of WS's F, ~190 ms (**measured**, one run); with the fallback off, a network that impairs UDP: no picture; with a timeout fallback, 4 s blank (**measured**: a swallowed dial costs 4 004 ms); with the race, one extra dial | a new address ends either transport in a page (Chromium's WebTransport does not migrate, source read; TCP is its 4-tuple); the re-dial is paid either way |
| **B. By link type** | a page on a desktop cannot apply it (§3): it is rule A there. On Chrome Android, `ethernet` is rare (*theory*); `wifi` → WT is rule A. In an app: wired behind a lossy path gets WS, ×0.96–1.14 of WT's F by sender (**measured**, relay) | the type flips on a dock or an undock; the session is re-dialled anyway, so the choice is re-made for free |
| **C. By a measurement in the first second, remembered for the host** | switching inside the visit: after frame 0 WT's slow start costs only its F − F0 lead, 991 against 897 ms at 300 · 40 (≤ 94 ms, **measured**), and a WS dial with the opening ask costs ~3 round trips, 120 ms at 40 ms, plus TCP's ramp (**derived**): it loses. Remembered: WT's start was fast or slow visit by visit on one link, in no order of rounds (**measured**, `fast-link.md` §7), so the memory learns the last visit's start, not the link | a moved computer carries a remembered choice to a link it was not measured on, until the next measurement |
| **D. The server's choice** (it sees the round trip and losses, §3) | the same as C, one visit late, and code on both ends; no row on file shows a link where the server's view would pick WS and be right | as C |

**A computer on Wi-Fi moving between access points** (*theory*): within one network the address is usually kept and
both transports survive a pause and a burst of loss, and the lossy rows (§2) part them by sender, not by link. Between subnets the
address changes and both are re-dialled in a page. A NAT that changes only the port keeps WT alive (**measured**,
16 of 16 at 40 ms, one server endpoint, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival) and ends a
TCP connection (*theory*): the one change of link that favours WT.

## 6 · The verdict, with its scope

**A page: no rule.** Rule B cannot be read on a desktop; C and D learn a per-visit start, not a link, and switching
inside a visit costs more than it can win on every row on file. Rule A stays; whether its fallback is on waits, as
before, on a field rate of UDP failures.

**An app: no rule by link type either.** The system's fields describe the first hop and the bill, not the path; the
change event is worth having for survival (re-dial or re-bind at once, rather than after a 6.55 s loss detection,
`ARCHITECTURE.md` §Session survival), not for choosing the transport. `NOT_METERED`, `isExpensive`, `isConstrained` and
`NetworkCostType` belong to the asking policy ([`../../adr/asking-policy.md`](../../adr/asking-policy.md)), not here.

**Scope.** Every comparison is from one CI runner model with Chrome 158 headless (clean, one run) or the relay's
20 Mbit/s model (lossy, two runs), one series; no phone, no real Wi-Fi, no Safari or Firefox, no field data. The
40 ms clean verdicts are **provisional** until the QUIC start is explained.

**What would reopen it, and the smallest test.** *Prediction (theory):* once WT's slow start is removed, WT fills no
slower than WS on every clean cell, as its fast starts already do (×0.55 at 1000 · 40, ×0.82 at 300 · 40, one visit).
*Refuted if* the start-mode run's fix leaves WS ahead of WT by more than 5 % by `aa_rule.py` at 300 · 40 or 1000 · 40.
The smallest test is that run's own after-arm with WS interleaved: the two 40 ms cells, ten rounds, one runner. Only a
refutation there reopens a rule, and then rule D, the only one that sees the path.

## 7 · For the owner, in plain words

The idea was to use a plain WebSocket on a good wired link and our QUIC connection on wireless. Three things stand in
the way. First, on every link we have measured, the WebSocket is ahead only once: a clean 300 Mbit/s link with a 40 ms
round trip, by about 0.18 s on a 1.5 s load, and only because our QUIC connection, nine times in ten there, started
about 0.3 s late. That late start comes and goes from one load to the next on the same link, so it is a fault of our
sender to fix (a run is looking for it), not a fact about the link. On lossy links the winner changed with how each server
paces its sending (the WebSocket 4 % faster in one run, 1–14 % slower in another), and the WebSocket's lead on a jump
was our server's own delay, which a fix in review removes. Second, a web page cannot
tell whether a desktop is wired: no browser on Windows, macOS or Linux tells it, and Chrome rounds any speed above
10 Mbit/s down to 10. Third, a native app can tell, but only about the first cable or radio: a wired PC behind a slow
hospital line looks as fast as one next to the server. So no rule is worth its code now. The WebSocket stays as the
fallback for networks that block UDP. If, after the late start is fixed, the WebSocket still wins a clean link by more
than 5 %, we look again, with the server choosing from what it sees of the path.
