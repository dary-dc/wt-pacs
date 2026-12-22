# Does a reader on an Apple device need a native app to get through a network change?

*2026-12-22. Asked by the measure queue of 2026-12-22 to verify or refute one chain of reasoning; this page
pre-registered its run 2026-12-22, before the first counted run, by the session that runs it (the queue's rule: the page
pushed first, its commit cited in the result). Labels: **source** (a vendor document or pinned code, quoted verbatim,
fetched 2026-12-22), **measured** (a row timed or saw it, the rows named), **derived** (a step written out from those),
**theory** (follows from sources, not checked). It builds on [`connection-migration.md`](connection-migration.md) §4 and
§6 (what each platform migrates, read 2026-12-20) and [`network-change.md`](network-change.md) §4–§5 (what a change costs,
the phone's rows), and repeats neither.*

## The chain, link by link

The claim as given: *"many readers use Apple devices; Safari does not migrate HTTP/3; so the web cannot serve them across a
network change, and the product must be native."* Taken apart:

| | link | label | holds? |
| --- | --- | --- | --- |
| L1 | many readers use Apple devices | **not known here** | the missing number (§5) |
| L2 | Safari does not migrate HTTP/3 | source (WebKit) and theory (beneath it) | §1 |
| L3 | the product's session would migrate if Safari migrated HTTP/3 | source | no: the session is WebTransport, which no browser migrates; HTTP/3 `fetch` is not the product's wire (§1) |
| L4 | without migration the web "cannot serve them across a network change" | measured on Android Chrome, run below on Safari | §2, §3 |
| L5 | a native app would serve them better, by enough to be the product | theory | §4 |

## 1. What Safari does with each connection when the network changes (sources, re-read 2026-12-22)

**WebKit `main` at `4cdfac945f55`** (*source*, fetched 2026-12-22; no Safari tag maps to a `main` commit in a document
found). `Source/WebKit/NetworkProcess/cocoa/NetworkSessionCocoa.mm` (`eedc02a0927a`, changed since 12-20's
`f28672222aa1`): its one `multipath` is still the metrics field, `networkLoadMetrics.multipath = m.get().multipath;`; it
never sets `multipathServiceType`. `NetworkDataTaskCocoa.mm` (`0d1eacf28d37`): no `multipath`, `handover` or `migrat`.
`Source/WebKit/NetworkProcess/webtransport/cocoa/NetworkTransportSessionCocoa.mm` (`5f933988d52e`, unchanged since
12-20): no `multipath`, `handover`, `migrat`, `viability`, `better_path` or `nw_path` symbol. Its group's state handler
reads, for the two states a lost path can bring:

> `case nw_connection_group_state_waiting:` `return; // We will get another callback with another state change.`

and on `nw_connection_group_state_failed` it sends `DidFail` to the page. So (*derived*): WebKit neither asks
Network.framework to move the session nor ends it when the path goes away; the page hears only when the framework
moves the group to `failed`, and when that happens on a lost path is the framework's, closed source (*not readable*).
`WebPreferencesDefaultValues.cpp` (`1497c83aa99a`, unchanged): WebTransport on by default for macOS and iOS 27, on 26
only with a late enough OS (connection-migration.md §6.2).

**Safari's notes.** No post after *WebKit Features for Safari 27.3* (14 December 2026) names WebTransport, QUIC, HTTP/3
or migration: Safari Technology Preview 258 and 259 searched (*source*, webkit.org, read 2026-12-22).

**Apple's own networking** (*source*, unchanged from connection-migration.md §6.2, the WWDC22 session 10078): "To opt
in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters.";
`.handover`: "Enable multipath, but only use other interfaces when the primary interface is lost."; the default
"none". WebKit leaves it at `none`.

**Each platform apart.**

| platform | engine of every browser | HTTP/3 `fetch` | WebTransport session | WebSocket |
| --- | --- | --- | --- | --- |
| iPhone (iOS) | WebKit, but in the EU (iOS 17.4 and later) and in Japan (iOS 26.2 and later) for apps holding Apple's browser-engine entitlement | not opted in to migration (*source*); beneath, closed | not opted in (*source*); `waiting` ignored, `failed` ends it | TCP: cannot move (*theory*: one 4-tuple, no multipath set) |
| iPad (iPadOS) | WebKit, but in the EU (iPadOS 18 and later) for entitled apps; Japan's page names iOS only | as iPhone | as iPhone | as iPhone |
| Mac (macOS) | Safari is WebKit; Chrome and Firefox run their own engines (connection-migration.md §6.3: neither migrates on macOS) | as iPhone | as iPhone | as iPhone |

The exceptions, verbatim (*source*, read 2026-12-22). Apple, *Using alternative browser engines in the EU*: "iOS and
iPadOS include capabilities that let apps use alternative browser engines — browser engines other than WebKit — for
dedicated browser apps and apps providing in-app browsing experiences in the EU." and "These capabilities are available
to EU users on devices running a minimum of iOS 17.4 or iPadOS 18." Apple, *Changes to iOS in Japan*: "In iOS 26.2 and
later, browser engines other than WebKit can be used in two types of apps for users in Japan: Dedicated browser apps
that provide a full web browser experience, and apps from browser engine stewards that provide in-app browsing
experiences using an embedded browser engine." Whether a non-WebKit browser has shipped under either is not checked
here; a Chromium one would bring Chromium's desktop-or-Android behaviour, which on iOS is neither (*theory*).

**So L2 holds** at the source WebKit gives (*source*), and **L3 does not**: the product's media rides a WebTransport
session, which by connection-migration.md §6.4 no browser on any platform migrates, Chromium on Android included. Safari
is not the odd one out; every browser re-dials.

## 2. By a run: Safari on a macOS runner across a removed address

### What a runner can and cannot build (*theory*, checked by the run's `where.txt`)

A real switch moves the client's packets to a new interface with a new address while the server stays where it was.
On one host that cannot be built: a destination that is one of the host's own addresses is delivered through `lo0`
whatever interface holds it, and macOS has no network namespaces. A second host is not reachable (GitHub's runners take
no inbound connection), and a VM on the runner is ruled out by GitHub's documentation (*source*, *GitHub-hosted runners*,
read 2026-12-22): "Nested-virtualization is not supported due to the limitation of Apple's Virtualization Framework." A
simulator shares the Mac's network, so it inherits the same limit. `where.txt` records the runner's interfaces, whether
a `feth` pair can be created, and the route to the session's address and to `en0`'s, which says whether the theory held.

What can be built is the **loss of the session's address under a live session**: Safari dials the server at a `lo0`
alias, the driver removes the alias mid-session and restores it after a gap. It is not an interface going down (`lo0`
stays up), and both ends lose the address at once. It tests the one thing §1 leaves to the closed framework: **when the
path under a Safari session dies, does Safari tell the page, and when; and if the address comes back, does the session
carry on.**

### Protocol

**Decides.** The noticing term `D` for Safari in network-change.md §4: whether the product on Safari learns of a dead
path from Safari (`closed`, or an ask's error naming the session's close) or only from its own silence timer
(`stallMs`, 3 s, `docs/CLIENTS.md`; this page's own asks use the client's 15 s frame timeout), and whether a short loss is
ridden out by the same session.

**Outcomes and what each leads to.**

* Safari ends the session within a few seconds of the loss: the product's re-dial can start then; on Safari, `D` is
  Safari's, not the 3 s timer.
* Safari ends nothing within 15 s: on Safari `D` is the product's own `stallMs`; a better re-dial cannot wait on Safari
  (and Safari has no `navigator.connection`), so the 3 s timer is the lever.
* A 3 s loss is ridden out by the same session: a brief Wi-Fi drop that returns the same address costs a reader on
  Safari only the gap, with no re-dial; ended instead: every such blip costs a re-dial.

**Cells.** `cut`: `none` (the control: the alias stays), `blip` (gone 3 s), `lost` (gone 20 s). `arm`: `wt` (the
product's WebTransport client, `client/transport/ts/dist/session.js`) and `ws` (its WebSocket client). Three rounds a cell
an arm, 18 a runner, in one order shuffled with seed 1222, on `macos-15` and `macos-26`.

**A round.** A new Safari window opens `lab/apple-network-change/page.html?arm=…`; the page dials
`https://10.77.0.1:4433/` (a `lo0` alias; the server bound to `0.0.0.0`; a local root trusted by the System keychain),
asks frames 0–2 (128 KiB each) and signals ready; the driver stamps `removedAt`, removes the alias (or not), and after
the gap restores it (`restoredAt`). The page asks the next frames one at a time, 500 ms apart, until 3 are served; on a
failed ask it watches for the session's `closed` until 25 s after the cut, and if none came asks once more on the same
session. At most 7 frames a session, under the 7-frame bound macOS 15 showed (safari-session.md §Results). Every time is
the host's wall clock (`Date.now()` and the driver's `time.time()`, one clock).

**Predictions (*theory*).**

* P1 (`none`): every round serves 3 frames after the cut, both arms; a miss voids that runner's other cells.
* P2 (`lost`, `wt`): Safari does not close the session before the client's 15 s frame timeout: the ask ends
  `FrameTimeoutError`, `closed` stays unset until the address returns or later. Grounds: WebKit ignores `waiting`
  (§1). Refuted if `closed` or a "session closed" error comes before 15 s in 2 or more of 3 rounds.
* P3 (`lost`, `ws`): the same: no close before 15 s (TCP retransmits; macOS's give-up is far longer). Refuted as P2.
* P4 (`blip`, `wt`): the session survives; the ask pending across the gap is served within 1 s of `restoredAt`.
  Refuted if it errors, or is served more than 1 s after, in 2 or more of 3.
* P5 (`blip`, `ws`): survives; served within 3 s of `restoredAt` (TCP's retransmission backoff). Refuted as P4 with 3 s.
* P6 (`lost`, both): after 20 s the same session serves the retry ask (both ends' idle timeouts, 30 s by default on the
  server's side, *theory*). Behaviour only, no verdict hangs on it.

**What voids a round.** No ready signal in 30 s, a driver error, or a frame served inexact: listed, not counted.

**Where the host saturates.** Nothing here is a rate or a latency; times are only ordering (before or after 15 s, within
1 s or 3 s of the restore). A GitHub runner's scheduling can delay an event by tens of ms, below every bound used.

## Fixtures and limits

Two GitHub-hosted macOS runners (`macos-15`, `macos-26`, arm64), the Safari each carries (its version in `where.txt`),
loopback (no loss, no real radio, no interface going down), one address removed on an interface that stays up, both
ends losing it at once, 3 rounds a cell, one frame size (128 KiB, 40-frame synthetic series, `lab/safari-session/make_series.py`),
the server built for macOS with pool reads (`lab/safari-session/macos_build.py`). Nothing here is an iPhone's or iPad's:
iOS's Network.framework may act on a lost Wi-Fi interface differently from macOS on a removed loopback alias.
