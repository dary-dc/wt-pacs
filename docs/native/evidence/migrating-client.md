# Which client keeps its connection across a network change, keeping as much of the browser client as it can?

*2026-12-21, by one session that builds nothing. **Theory from the queue's reviewed evidence; nothing was built or run.**
The question: the best viable client that keeps its connection across a network change on Android and iOS (desktop said
apart), keeping as much of the current browser client as the evidence allows; a design to build, not a recommendation.
The method is [`CLAUDE.md`](../../../CLAUDE.md) §Measurement's rule for choosing between candidates: survey, eliminate
only on a sourced hard constraint, a best-effort design per survivor, then the runs. This file does the first three and
names the runs; the choice stays open until they land ([`../design.md`](../design.md) §Open). §5, the head-to-head's
protocol, is pre-registered by a later session that wrote none of §1–§4 nor any of their evidence.*

**Labels** as the files it reads use them: **source** (a standard, a vendor page or pinned code, quoted in the file
cited), **measured** (a row timed it), **derived** (arithmetic or a written-out step on those), **theory** (follows, not
checked), **not found**. A label here is the label of the claim in its evidence file; nothing is re-fetched.

**Evidence read** (each at its reviewed tip; none is merged, so each is named by branch, path and commit):

| short | file | branch, commit, PR | its review |
| --- | --- | --- | --- |
| *NC* | `docs/transport/evidence/network-change.md` | `claude/network-change-theory` `3045b36c5`, PR 576 | no blocker |
| *CM* | `docs/transport/evidence/connection-migration.md` §6 | `claude/migration-by-platform` `3210857e9`, PR 577 | no blocker; m1 below |
| *MM* | `docs/transport/evidence/migration-mechanics.md` | `claude/migration-mechanics` `bfb3a29e2`, PR 579 | no blocker; M1 below |
| *NM* | `docs/native/evidence/native-migration.md` | `claude/native-migration-theory` `18a08d1a4`, PR 582 | no blocker; M1 below |
| *AS* | `docs/native/evidence/app-shell-options.md` (§9 included) | `claude/app-shell-probe-theory` `fc261c2eb`, PR 581 | no blocker; m1 below |
| *H3* | `docs/transport/evidence/h3-fetch.md` | `claude/h3-outage` `0c5c7a270` | — |

and on this branch [`../quic.md`](../quic.md), [`../quic-compared.md`](../quic-compared.md), [`../README.md`](../README.md)
§4, §5, §8 and [`../../client/design.md`](../../client/design.md). The reviews' open points that bear here: *MM*'s M1,
Chromium's alternate-network probe is off by default (`migrate_sessions_early_v2 = false`); *CM*'s m1, after a switch
Chromium races TCP with QUIC on a network where QUIC has not yet worked; *NM*'s M1, the fill's `ΔX̂` is biased high in slow
start, read it off D1's byte-arrival rows; *AS*'s m1, i1 fixes no order between the worker's wait and the page's write.

## The answer in short

**Four candidates survive; none is eliminated outright on either phone. Theory does not pick one** (§3): on the one
switch with rows, Wi-Fi lost, what separates them is the phone's switch `S` and the client's noticing `D`, which no row
splits, and not migration, which against this server's quinn ties a reconnect at best for a frame over one datagram and
gains only a half-received frame's resend (*NM* §4, *derived*).

| | **A** the page in an app over a native QUIC part | **B** a shell over the OS's own stack | **C** a full native client | **D** the browser with a fast reconnect (comparator) |
| --- | --- | --- | --- | --- |
| Android | system WebView, the page bundled, a Rust QUIC part on quinn speaking `wt-pacs/1`, reached by a loopback WebSocket | the page's own HTTP/3 `fetch` in the WebView (or Chrome), a request held open: Chromium's stack, migrating on the OS's signal; a frame door on HTTP/3 needed | the Rust core (`client/native`) under a shape of [`../README.md`](../README.md) §4 (one UI codebase, or Kotlin per platform) | Chrome as today, plus a dial on `change` and a make-before-break dial |
| iOS | WKWebView, the page **on the app's scheme**, the same QUIC part (quinn untested on iOS) | WKWebView, a Swift part on Network.framework raw QUIC (`wt-pacs/1`) with `.handover` | the Rust core, the same UI as on Android in a one-codebase shape or a Swift UI (quinn untested on iOS) | Safari 27 as today; no `change` event, so no early dial |
| kept of the browser client | **all of it**; the client unchanged for plain links, a dialling link opened without its dialling fields (*AS* §3, §9.2, §The answer, derived; corrected 2026-12-22) | Android: the page, a new HTTP fetch path for frames; iOS: the page and a new local link | the core's modules (built), not the page: every screen again, once in a one-codebase shape (§2 C) | all of it |
| eliminated | Electron on phones (*AS* S1) | WebTransport and raw QUIC on Android's own stack (*quic.md* §1, *CM* §6.2); WebTransport on Apple's (*CM* §6.2, not found) | nothing | nothing |

## 1. The survey, and what is eliminated

Every way found in the queue's evidence for a client to keep or quickly replace its connection, with the sourced hard
constraint that removes it where one exists. *Removed* means for that platform only.

| way | removed where | the constraint, sourced | survives as |
| --- | --- | --- | --- |
| a WebTransport session migrated by a browser | **every browser** | Chromium's client has no migration path, Firefox migrates nothing, WebKit does not opt in (*CM* §6.3–§6.4, source code at Chromium 159/160, Firefox 162.0.1, WebKit `a633ccc4`; every switch `died` on one S23, *measured*) | the comparator D, which reconnects |
| HTTP/3 `fetch` migrated by a browser | everywhere but Chromium on Android | "Network-change migration requires NetworkHandle support, which are currently only supported on Android" (*CM* §6.1); Firefox marks the connection don't-reuse (*CM* §6.2); WebKit leaves `multipathServiceType` at `none` (*CM* §6.2) | B on Android |
| Electron as the shell | phones | "cross-platform apps that work on Windows, macOS, and Linux" (*AS* §1, S1) | A on desktop only, beside Tauri |
| Android's own stack (Cronet, HttpEngine) carrying the session | **WebTransport and raw QUIC** | "Android's Cronet/HttpEngine is HTTP only: no raw QUIC, no ALPN of ours, no WebTransport" ([`../quic.md`](../quic.md) §1); "The package's classes … include no WebTransport" (*CM* §6.2) | B on Android over plain HTTP/3 only |
| Apple's own stack carrying a WebTransport session | **WebTransport** | no public API to build it on: "No public Network.framework or URLSession WebTransport API in Apple's reference" (*CM* §6.2, *not found* at the date read, 2026-12-20; `nw_parameters_create_webtransport_http` has no public page, *MM* §3). The hard constraint is that absence at that date: an undocumented function is no ground to build a product on (*theory*; App Review's rule on non-public API is not quoted in the evidence read), so it holds until Apple's reference documents one | B on iOS over raw QUIC with our ALPN, which Network.framework allows ([`../quic.md`](../quic.md) §1, §4) |
| a page in WKWebView loaded from the network reaching a loopback WebSocket | iOS, an `https` page | WebKit's mixed-content check blocks `ws://` loopback from an `https` document (*AS* §9.2, derived from WebKit `WebKit-7625.2.8.18.3`) | A on iOS with the page on the app's own scheme, which App Review already favours (*AS* §6) |
| migration across an address family | every client | a client may not change the server's address (RFC 9000 §9, in *NC* §3) | every candidate reconnects there |
| multipath (RFC 10069) | not a candidate today | released only in noq, a quinn fork ([`../quic.md`](../quic.md) §2 Mobility; *MM* answer (2)) | an option inside A or C later, the owner's decision 3 in [`../quic.md`](../quic.md) §5 |

Not removed, though each costs something: the dual-stack server resets every move (a server option; *corrected 2026-12-24*: since 2026-12-21 the server keeps an IPv4 client's window across a port-only change on its default dual-stack bind (patched quinn-proto, *measured* on loopback and on a real `[::]` socket, [`../../transport/evidence/port-only-change.md`](../../transport/evidence/port-only-change.md)); an IPv6 client's still resets), `--raw-quic` off
by default (a flag), quinn's missing iOS CI (untested, not a constraint), the App Review rules on downloaded code (review
judgements, *AS* §6), the WebView's cross-origin isolation (the product needs only its start-up guard, *AS* §9.1).

## 2. A best-effort design per survivor

Each written at its best on the evidence, as its advocate would: the parts, who owns what, what of the client is kept.
Shared by every candidate but D: the server offers `wt-pacs/1` (`--raw-quic`, off today,
[`../../WIRE.md`](../../WIRE.md) §The raw QUIC mapping), and should bind so that a port-only move keeps its window (on the
default dual-stack bind quinn resets on every move, *MM* §3, *NM* §2, derived; checked by the switch client's I2;
*corrected 2026-12-24*: since 2026-12-21 the server keeps an IPv4 client's window across a port-only change on its default dual-stack bind (patched quinn-proto, *measured* on loopback and on a real `[::]` socket, [`../../transport/evidence/port-only-change.md`](../../transport/evidence/port-only-change.md)); an IPv6 client's still resets).

### A. The page in an app over a native QUIC part

```
app (Tauri 2: Rust)                                            server (unchanged but --raw-quic)
 ├ system WebView ── the page, bundled, unchanged ─┐
 │                   (downloader, decoders, view)  │ ws://127.0.0.1:<port>/<secret>   (the "ws" client)
 ├ app origin: metadata (proxied over HTTPS),      │
 │             transport file naming the ws_url    │
 └ QUIC part (quinn, wt-pacs/1) ◄──────────────────┘ ── one QUIC connection per series ──► wt-pacs/1
     └ the OS signal: NetworkCallback / NWPathMonitor → bind the new socket to the new network → move or re-dial
```

* **Owns.** The page: everything it owns today ([`../../client/design.md`](../../client/design.md) §What it is). The QUIC
  part: the connection to the server, the network it is bound to, the OS signal, and the choice to move or re-dial; it
  writes the server's frames to the page in [`../../WIRE.md`](../../WIRE.md) §The WebSocket mapping's order, as the
  server's own WebSocket writer does (*AS* §3). The app's origin answers the page's root-relative fetches: the metadata
  proxied from the server, a transport file naming the loopback `ws_url` and `"client": "ws"` (*AS* §The answer, R).
* **Kept of the client:** all of it, unchanged (*AS* §3, *derived*); the start-up guard reads `crossOriginIsolated` only,
  which an app-scheme page on iOS reads true (*AS* §9.1, derived), and on Android the WebView's allowlist and a
  `Document-Isolation-Policy` header give it (WebView ≥ 153, *AS* §9.1, derived). If isolation fails, the guard is one line
  to relax and the product's cine already runs on a timer (*AS* §9.1).
* **The page's socket outlives the network, not the other way round.** The QUIC part keeps one connection per series
  and lets the page's loopback sockets attach to it, so the page's own recycle or stall re-dial (the 3 s stall,
  *MM* §2) reaches the same QUIC connection and costs a loopback dial
  (*theory*, design choice). On a network change the QUIC part either **moves** (quinn `Endpoint::rebind` to a socket
  bound to the new network: arm E-os of *NM* §4), and the page sees a pause, or **re-dials** (arm D1) and re-sends the
  FoD asks it carried whose frames had not completed, so the page sees a pause there too. Which, is the switch client's
  fill rule (§4).
* **Per platform.** Android: Tauri 2 on the system WebView; cleartext to `127.0.0.1` allowed by the app's network
  config below Android 17 (*AS* §9.2); Local Network Access off in WebView (*AS* §9.2, derived); the binding by
  `Network.bindSocket` / `android_setsocknetwork` with `CHANGE_NETWORK_STATE` and the app's own `requestNetwork` for
  cellular (*NM* §1, §3, source). iOS: Tauri 2 on WKWebView, the page **served on the app's scheme** (an `https` page is
  blocked from loopback), bundled and updated with the app (*AS* §6, §9.2); the signal `NWPathMonitor`; quinn has no iOS
  CI ([`../quic.md`](../quic.md) §2), so the QUIC part is untested there. Desktop: Tauri 2 on WebView2, WKWebView,
  webkit2gtk (*AS* §1); Electron also possible there.
* **Its fallbacks, if the probe refutes the loopback socket:** the app's scheme streamed into a `fetch` body, or
  Android's binary web messages; each is a new file in the client beside `ws-session.ts` (*AS* §3, §9.2).
* **New code:** the QUIC part (the paused crate's `transport` holds the dial and the streams, [`../README.md`](../README.md)
  §8.4), the loopback listener, the OS signal and binding, the app origin's answers, the two app-link files and the
  store listings (*AS* §The answer: R, I, L, S).

### B. A shell over the OS's own stack

* **Android: the page's HTTP/3 `fetch`, on Chromium's stack.** The OS's own QUIC on Android is Chromium's network stack
  (Cronet is "the same stack as an app library", HttpEngine *theory* the same, *CM* §6.2), and a page in the WebView or in Chrome already uses it:
  `kMigrateSessionsOnNetworkChangeV2` on by default on Android, no override in the WebView (*CM* §6.2–§6.3, source). So
  B on Android needs **no native part**: the page fetches each frame over HTTP/3 and Chromium moves a connection with a
  request open on the OS's default-network signal, back to the default network too (*MM* §4, `:3155`); an idle one closes
  `ERR_NETWORK_CHANGED` and the next request opens a new one, racing TCP (*CM* §6.2, §6.4; its review's m1). A frame
  cut by a closed connection is asked again by range, `2R + X(f)`, not whole (*NC* §4): the half-received frame is kept
  even without a move, which no WebTransport candidate's re-dial gives. A native
  part on HttpEngine would add only `setDefaultNetworkMigration`, which the WebView's default already gives (*theory*).
* **At its best on Android, a request held open.** Whether a request is open at the switch is the client's choice, not the
  stack's: Chromium closes instead of migrating only `if (!migrate_idle_session_ && !HasActiveRequestStreams())` (*CM*
  §6.2, source code, Chromium 160), and "`HasActiveRequestStreams()` counts every open request stream" (*CM* §6.4). So
  the downloader keeps one request open on the frame door's connection at all times, and Chromium moves it on every
  Wi-Fi lost, not on the 0.1–0.3 of switches that find a GET in flight by chance (*theory*: one open stream is all that
  check reads). Two ways to hold one (*theory*, neither built): the door holds a response open until the reader's next
  ask or the series' last (product server code), or, on a stock server, the rest of the series asked as one ranged GET
  that the page reads at the reading pace, the stream held by flow control (whether Chromium's receive window lets the
  server finish that body before the page reads it: not read). **Still unread in Chromium:** whether any other check on
  the migration path, such as a stream marked non-migratable, applies to a page's `fetch`; that the held stream shares
  the frames' connection (one connection per origin: *theory*). Its costs: a held response per reader at the door (a
  stream and its state), and the door's own time-out, which must outlast the longest reading pause.
  **Costs:** a frame door over HTTP/3 (the frames as resources; a stock nginx served the series so in the lab, *H3* §What
  ran, with `quic_bpf on` for a moved connection to reach its worker, *H3* §A network change); a new fetch path in the
  downloader beside the WebTransport session (its records, asks and fill kept; how a fill maps to requests is open); the
  frame door's own admission and refusals, which [`../../WIRE.md`](../../WIRE.md) defines only for sessions.
* **iOS: WKWebView with a Swift part on Network.framework.** Raw QUIC with our ALPN `wt-pacs/1` over `NWConnection`
  (Network.framework "does raw QUIC with our own ALPN, datagrams, L4S/ECN and automatic Wi-Fi ↔ cellular migration",
  [`../quic.md`](../quic.md) §1), `multipathServiceType = .handover` ("Enable connection migration on NWParameters for
  QUIC", WWDC22, *CM* §6.2, document), its frames handed to the page as in A. The page as in A, on the app's scheme. Where `.handover` does
  not move it, Apple's own advice is make-before-break by a new connection on `betterPathUpdateHandler` (*NM* §1, source),
  which the Swift part can do as A's re-dial does.
  **Costs and limits:** the move is the system's, "only use other interfaces when the primary interface is lost", so
  after the loss, not before (*MM* §3); no controller, RTT or loss knob ([`../quic.md`](../quic.md) §1); whether the
  multipath entitlement is needed for QUIC: not stated (*CM* §6.2); a Swift QUIC part, no Rust.
* **Desktop:** macOS as iOS; Windows and Linux have no OS QUIC stack in the evidence read (not read).

### C. A full native client

* **The Rust core as built** (`client/native`: `transport` on quinn and `wt-pacs/1`, native OpenJPH and dav1d, the frame
  check, the file cache, the painter on wgpu; [`../README.md`](../README.md) §Status, §8.4) under one of the app shapes
  [`../README.md`](../README.md) §4 lists (the owner's decision 2 there; the table states no ranking). The network part is
  the same QUIC part as A's, in process, with the same OS signal and binding; it may also use a probing stack (neqo,
  quic-go) if a move before the drop is wanted (*MM* §4: quinn has no probe).
* **Kept:** the core's modules, which mirror the browser's ([`../../client/design.md`](../../client/design.md) §What it
  is); **not kept:** the page. What replaces it depends on the shape, each as §4 gives it (*source*: the README's table;
  the mobile window untried for every shape):

  | shape (§4) | the UI written | on the phones | its named limit |
  | --- | --- | --- | --- |
  | native UI per platform through UniFFI | once per platform: SwiftUI/UIKit, Compose | both | "no cancellation" in UniFFI (the prefetch needs its own cancel channel); N interfaces |
  | Slint (pure Rust) | **once** | both ("all five (iOS in Rust only)") | GPLv3 with a disclosure, or commercial; wgpu behind `unstable-wgpu-*`; "accessibility thin on mobile" |
  | Compose Multiplatform | **once**, in Kotlin | both ("iOS stable since 1.8.0") | UniFFI's third-party KMP bindings; on iOS UIKit interop for the surface |
  | Flutter | **once**, in Dart | both | "five texture paths" (a `CVPixelBuffer` copy on Apple, `SurfaceProducer` on Android) |
  | egui / iced | once | egui Android only ("egui: no iOS"); iced neither ("iced: no mobile, \"experimental\"") | not both phones |

  At its best C writes every screen once, in Slint, Compose Multiplatform or Flutter, and keeps one UI codebase as the page
  does today; which shape is the owner's decision 2, not this file's. Gains A lacks: native decode routes (the `P010`
  route, [`../README.md`](../README.md) §Status), no WebView feature question.
* **Per platform:** Android (quinn has Android CI), iOS (no iOS CI; receive cost unknown, [`../quic.md`](../quic.md) §1),
  desktop (the winit window exists).

### D. The browser with a fast reconnect (the comparator)

* **The client as it is**, reconnecting as it does (*NC* §1: nothing needs the old connection), with the three cheaper
  changes *NC* names, each its own decision: dial at once on `navigator.connection`'s `change` (Chrome on Android and
  desktop; not Safari or Firefox, *MM* §4); a make-before-break dial when Wi-Fi appears, through the downloader's
  `recycle()` (*NC* §4); and the dial before the transport file, reading it only on a refusal (*NC* §6 item 2).
* **A fourth, where `change` does not fire** (Safari, Firefox, Wi-Fi fading: *theory*, not in the evidence read): a
  liveness check in the page, a small ask every period `P_h` answered within a deadline `T_h`, a re-dial on a miss. At a
  reading pace the 3 s stall never fires and the page waits Chromium's own close, 6.45 s after a loopback cut (*NC* §3,
  *CM* §5, *measured*); the check would bound `D_wt` near `P_h + T_h` on every browser (*theory*). Its costs: an
  answerable message, which the wire has none of today (a new message in [`../../WIRE.md`](../../WIRE.md), or a re-ask of
  a held frame at that frame's bytes per check); its bytes and wake-ups per period; and false re-dials when `T_h` is under
  a loaded path's round trip, each costing a dial and a half-received frame. No row sets `P_h` or `T_h`.
* **Kept:** all of it; nothing installed; every platform; no migration on any (§1).

## 3. What theory predicts, per survivor and switch

Bands from *NC* §5's rows (one S23, Chrome 158, one carrier at one place, one host, `usb_cine`, reading pace, 8 rounds;
*measured*) carried by *NM* §4's formulas (*derived*), each an upper bound at `a` = 0. `S` the phone's switch, `S_b` the
part of it a client bound to the new network still waits (0 with mobile kept up, *theory*), `D_os` the OS's notice,
`R` the new path's round trip, `X` a transfer from the initial window, `F` a frame, `f` the part still to come.

**Wi-Fi lost, reading pace** (the one switch with rows):

| candidate | wait (bound) | label | the open term |
| --- | --- | --- | --- |
| D as it is, the lab page / the viewer | 1.6–2.7 s / 1.7–3.0 s | *measured* / *derived* (*NC* §4) | `S + D_wt`, unsplit |
| D dialling on `change` (Android Chrome) | between `S` + 0.3 s and the line above | *derived* (*NC* §4) | whether `change` precedes the failure: *NC* §6 item 1 |
| D with a liveness check (every browser) | `S` + about `P_h + T_h` + the dial, capped by the first line | *theory* (§2 D) | `P_h`, `T_h` and the false re-dials: no row |
| C or A, the QUIC part re-dialling (D1) | `S_b + D_os` + 0.24–0.51 s | *derived* (*NM* §4) | `S_b + D_os`: no row; with mobile up, `D_os` alone (*theory*) |
| C or A, the QUIC part moving (E-os) | D1 to D1 + 0.05–0.11 s | *derived* (*NM* §4) | the same |
| A, either, against C | C's plus the loopback hop and, on a re-dial the page notices, a loopback dial | *theory* (*AS* §3: "negligible next to the network") | no row of the loopback's cost: *AS* §8 step 2 |
| B on iOS (`.handover`) | the system's move after the loss, then the server's validation: `[2R, 3R] + X(f)` from the first packet on the new path | *theory*: the server half is *NM* §2's quinn reading, which holds for any client; the client half is closed | when Network.framework moves: not documented |
| B on Android (HTTP/3 `fetch`), a request held open | every switch moves: `S + D_os` + the server's validation, `[2R, 3R] + X(f)` | *theory* (*CM* §6.2's check, §2 B; the server half as for B on iOS, the server stock HTTP/3) | `D_os` for Chromium's pool; whether another check stops a page's `fetch` moving (not read); no phone row |
| B on Android, no request held | a GET in flight moves as above; idle: `S + D_os − a + 2R + X(F)` at the next GET; about 0.1–0.3 of switches find a GET in flight at this pace | *derived* / *theory* (*NC* §4, *H3* §A network change) | the same |

**A download running across Wi-Fi lost:** a move saves the half-received frame's resend, `ΔX = X(F) − X(f)`; a re-dial
asks it whole (*NM* §4, *MM* §5, derived). No row has a fill crossing a switch on the phone, so `ΔX` has no band there
(*NM* §Fixtures). This is the one state where migration (A, B, C) can beat a re-dial (C, A, D) by more than its cost.

**Mobile to Wi-Fi (the old path alive for `L`, 1.70–2.08 s on one phone at `mobile_data_always_on` 0, *NC* §8):** D with a make-before-break dial, no wait beyond the pre-switch median
76–102 ms (*theory*, *NC* §4: the new dial must take the new default network, not read in Chromium); C or A re-dialling
before `L` ends, 0.13–0.30 s for a new ask and nothing for one in flight; moving, the same for a new ask and
`[2R_w, 3R_w] + X(f)` for one in flight, so **re-dial ≤ move on this switch** (*NM* §4, theory); B on Android, Chromium
probes back to the default network (*MM* §4, source code); B on iOS, `.handover` keeps the primary until it is lost
(document), what the primary is here: not documented.

**A carrier NAT rebinding:** passive migration for every QUIC candidate alike, `[2R, 3R] + X(f)`; on the default
dual-stack bind the window resets (*NM* §4, *MM* §3, derived; *corrected 2026-12-24*: since 2026-12-21 the server keeps an IPv4 client's window across a port-only change on its default dual-stack bind (patched quinn-proto, *measured* on loopback and on a real `[::]` socket, [`../../transport/evidence/port-only-change.md`](../../transport/evidence/port-only-change.md)); an IPv6 client's still resets); WebTransport survives it today (port-only, lab relay, 44–49
ms, *NC* §4, *measured*, not on a phone). **IPv4 ↔ IPv6:** every candidate reconnects (§1). **Wi-Fi fading, VPN, the
device's address renewed:** no band for any candidate (*NC* §4, *NM* §4: no `S`, `D` or `L` row).

**What theory says the choice turns on** (*derived* from the rows above):

1. On Wi-Fi lost, A and C lead D by `(S + D_wt) − (S_b + D_os)` less 0.1–0.3 s of round trips, a term with no row. If it
   is small (the phone's own switch dominates and binding early fails), the installed candidates buy about 0.05–0.17 s
   (*derived*: *NC* §4's lower bound for native reconnecting, "at least 0.05–0.17 s", with the term at zero) for the cost
   of an app.
2. Inside A and C, migration against re-dial is decided by the fill, not by the reading pace (*NM* §4–§5).
3. B on Android keeps the page and installs nothing, migrates whenever a request is open, which the page can keep so at
   the cost of a held response per reader (§2 B), needs a second door on the server, and its validation cost is the same
   as the others' (theory).
4. On iOS, every candidate's move is untested: quinn has no iOS CI, Network.framework's QUIC migration is documented in a
   talk but not in its options (*NM* §1), and the lab has no Apple device (*NM* §1, *AS* §9.3).

**Still unknown, by term:** `S`, `D_wt`, `D_os` and `S_b` apart (no row splits them); `ΔX` on the phone; whether a socket
bound to mobile sends while Wi-Fi is the default (*NM* I6); whether the WebViews give A's page isolation and the loopback
socket (*AS* §9.4 I0–W3; iOS i1–i5, no device); the loopback hop's cost; Network.framework's move timing; HttpEngine's
default; desktop's OS signals (not read).

## 4. The owed runs, and the decision each settles

*Checked 2026-12-22:* none of the tools below but `lab/session-survival/` is in `claude/release-v0` (`aa8e4958e`), and that
one without its `arm=fetch`; each is on the branch named.

| run | protocol, pre-registered | the tool | settles | for |
| --- | --- | --- | --- | --- |
| **the switch client, emulated then on the phone** | *NM* §5 (I1–I8, the emulated run, the phone run: 48 rounds, four arms, the setting interleaved) | `lab/switch-client/` on `claude/native-migration-cli` `869064c20`, PR 585 | *migration is worth building into a native client* or *a native reconnect suffices* (the fill rule); *make-before-break reconnect is preferred* on Wi-Fi appears; *binding to mobile early pays* (> 0.5 s); and the absolute `S_b + D_os` of a native QUIC part, the term A and C lead D by | A and C's QUIC part, and the size of their lead over D |
| **the WebView probe, Android** | *AS* §9.4 (I0–I4, W1–W3, S1, M1, M2) | `lab/devices/app-shell-probe/` on `claude/app-shell-probe` `1b7707083`, PR 584 | whether A's page runs as is in the Android WebView (isolation, the loopback socket) or needs the scheme or a message channel | A on Android, and B on iOS's local link |
| **the WebView probe, iOS** | *AS* §9.4 i1–i5 (and its review's m1: a "ready" message before the wait) | not built: needs an iPhone and a Mac | the same on iOS, and whether a threaded decoder can run on an app-scheme page | A and B on iOS |
| **the split of the browser's wait** | *NC* §6 items 1–4 | `observe.js`, `phone_net.py` on `claude/network-change-split-tools` `496f5881c`, PR 583 | `S`, `D_wt` and the dial apart; whether dialling on `change` pays; the viewer's transport-file cost; make-before-break in the browser; a fill across Wi-Fi lost | D at its best, the comparator's line |
| **the relay's fill against the page's own WebSocket** | *AS* §8 step 2 (interleaved; the relay loses if slower beyond the noise); the noise and the rounds not yet fixed | not built | whether A's loopback hop costs the fill anything | A against C |
| **the phone's cells, stock HTTP/3 beside WebTransport** | *H3* §The rule for the phone's cells with S (the migration cell at the reading pace; survival H1–H3, a fill in flight at each switch; nginx beside WebTransport, interleaved in blocks) | the fetch arm `lab/session-survival/index.html?arm=fetch` against stock nginx, on `claude/h3-phone-cell` `71907b7cd`, PR 586 (built; its review's two blockers being fixed) | whether Chromium moves a page's `fetch` with a request open at the switch (H1–H3: a fill is a request held open, so it tests §2 B's check, *theory*), its wait against WebTransport's; the unheld lot at the reading pace (the migration cell) | B on Android against D |
| **the head-to-head on one phone** | §5, pre-registered 2026-12-21: A (or C) against **B on Android with a request held open** against D at its best on the same phone, the switches and states of *NM* §5.3, interleaved | §5.2: the switch client for A and C's part; the fetch arm with a held request for B and D's three changes, not built | the choice, on Android | all |

## 5. The head-to-head, pre-registered

*Pre-registered 2026-12-21 by a session that builds nothing and wrote none of §1–§4, the design or the evidence they read;
from the design as reviewed (PR 587 at `393c9ba32`). Nothing here is run or built. The builds it waits for are made by
other sessions, and the run by a session that wrote neither them nor this section. Every cell is reported against its
prediction, misses included.* Android only: the lab has no Apple device (§3 item 4), so the choice on iOS stays open.

### 5.1 Preconditions

The head-to-head runs after the runs of §4 that fix how each arm runs at its best, and reads their verdicts; it does not
redo them:

* *NM* §5.3's phone run, for the QUIC part's mode: re-dial (D1) or move (E-os) on Wi-Fi lost, make-before-break or a move
  on Wi-Fi appears, by its rules. Its interventions I5, I6 and I8 hold here as written; if I6 fails (no send on mobile
  while Wi-Fi is the default), the QUIC part runs with `S_b = S` and the verdict says so.
* *NM* I2, for the server's bind: the product server runs with the bind that keeps the window across a port-only move.
* *H3*'s phone cells, for B: nginx's settings that let a moved connection reach its worker (`worker_processes 1`, *H3*
  §The rule for the phone's cells).
* *NC* §6 items 1–3 (the split of the browser's wait), for D's three changes: each that its item refutes is left out of D
  and the verdict names it.
* D's liveness check, which no *NC* item tests: `P_h` and `T_h` are written here before any timed round, and the check enters
  D only if a no-switch dry run of 12 rounds at them shows no false re-dial (a re-dial with no switch in its window);
  otherwise D runs without it and the verdict names it.

### 5.2 The arms, what each run can field, and what each waits for

| arm | stands for | the tool | fieldable 2026-12-21 | waits for |
| --- | --- | --- | --- | --- |
| **Q**, the QUIC part | A and C alike: their network part is the same (§2 A, §2 C) | `lab/switch-client` (on `claude/native-migration-cli` `869064c20`) under `adb shell`, bound by `android_setsocknetwork`, in the mode *NM* §5.3 chose; the product server with `--raw-quic` | yes (PR 585), its signal rtnetlink, which no app may bind (*NM* §3): ranked with H7's lag added (§5.7) | nothing; A's whole build (the app, the loopback link) and C's (a UI shape) are not needed to time the network part |
| **B**, the page's HTTP/3 `fetch`, a request held open | B on Android at its best (§2 B) | the fetch arm, `lab/session-survival/index.html?arm=fetch`, Chrome on the phone without flags, against stock nginx | its fill state only: a fill is one ranged GET, a request open throughout (PR 586) | its pace state: the frames one GET per ask, as Q and D ask, and beside them a held response that carries no frame, on the same origin and so the frames' connection (on stock nginx, a large unrelated body under `limit_rate`, *theory*; a holding door is product server code) |
| **D**, the browser at its best | D with *NC*'s three changes and the liveness check (§2 D) | the lab page's WebTransport arm with the changes | no: none of the four is built | a build of each change *NC* §6 does not refute, and the liveness check's dry run (§5.1) |
| **D-today**, the browser as it is | the anchor to the 2026-12-10 rows (*NC* §5) | the same page, `variant=built` | yes | nothing |

A run with an arm short of its best is a dry run: it checks §5.3 and the rows, and gives no verdict on that arm. A or C
as a whole are never timed here: A against C is the relay's fill (§4, *AS* §8 step 2) and the owner's UI decision.

### 5.3 The interventions, before any timed round

Each checks a difference theory makes firm; each must pass, or its consequence be applied, before a timed round counts.

| | intervention | predicted | if not |
| --- | --- | --- | --- |
| H1 | B at the pace, at each switch: the held response open (bytes still to come) and on the frames' connection (nginx's `$connection` on its line and theirs, *theory*: one connection per origin, §2 B); no frame byte landing before its ask, from the page's rows | yes at every switch | a switch with the held response ended or on another connection voids the round, run again once, then no verdict on B's pace cells until a holding door is built; a frame byte before its ask voids B's pace rows (the frames are read ahead, which no other arm is given) |
| H2 | B: nginx's log at each switch with a request held | "quic migrated to path" at every switch (*theory*: one open stream is all Chromium's check reads, *CM* §6.2) | **a result, not a halt**: another check stops a page's `fetch` from moving; B runs as it is and the rows say so |
| H3 | B: every GET before a round's first switch reports `h3` (*H3*'s rule) | yes, after three warm GETs | the round is void and run again once |
| H4 | no switch: each arm's per-frame wait over the 8 warm frames, the same frames, interleaved | the arms within 0.05 s of each other's median (*theory*: small frames on one path; the servers differ in their stacks) | the switch waits are compared net of each arm's warm median, and the difference is reported as the stacks', not the switch's |
| H5 | the harness's switch stamp and each arm's rows on one clock: a marker stamped by the harness and by the arm | within 20 ms | *switch to the first frame on the new network* is reported for Q only; the longest wait (within one arm's rows) stands |
| H7 | Q, at each switch: the lag from Q's rtnetlink notice to the OS's default-network event (`adb logcat -b events`), both stamped on the phone's wall clock, from the rows §5.5 keeps | at or above 0 (*theory*: the rule change is the OS's decision, made before ConnectivityService tells apps, *NM* §3); its size not read | none skipped: Q is ranked on its wait plus this lag, per switch; if the events' lines cannot be matched to the switch, Q runs on a polled `dumpsys connectivity` signal, its poll period added to its wait (*NM* I5's fallback); either way the lag from that event to an app's callback is not timed, and the verdict says so |
| H6 | both servers on the internet host reachable over UDP from the phone on Wi-Fi and on the carrier, on their own ports | yes | the servers alternate in blocks of four rounds (W S S W, as *H3*'s rule), and the verdict says the interleaving is by block |

### 5.4 Switches, states, interleaving, rounds

* **Fixtures**: the S23 of 2026-12-10 over USB `adb`, its carrier at one place, Chrome without flags, the one internet host
  (the product server with `--raw-quic` on the bind of §5.1; nginx as *H3*'s phone cells), `usb_cine`'s 64 frames on both
  servers (the series every arm's tool serves; lossy-sourced, so its sizes are a function check only).
* **Switches**: Wi-Fi lost (`svc wifi disable` at 8 s) and Wi-Fi appears (`svc wifi enable` at 20 s), the 2026-12-10
  schedule, so D-today's rows meet *NC* §5's.
* **States**: *pace*, an ask every 937 ms, both switches; *fill*, Wi-Fi lost only, the series asked as one fill, the switch
  sent at the arm's warm-up median time to the series' middle frame's first byte on Wi-Fi. A fill round counts only when
  its rows show a frame begun before the switch and ended after it; one that does not is reported and run again once.
* **The setting**: `mobile_data_always_on` 1 or 0, as *NM* §5.3 (the settle and the cellular network's presence logged
  per round, rounds grouped by presence). Q at its best is mobile up (an app holds its own cellular request; the CLI
  cannot, so the setting stands in, *theory*); B and D cannot hold it, so they are ranked at the phone's default, read once
  before the run and logged. The setting is global and shortens `S` for every arm (*NM* §1), so every arm runs at both.
* **Rounds**: four conditions (pace or fill, the setting 1 or 0), 12 rounds each, in blocks of four that hold each condition
  once, in an order from a seeded generator (the seed in the rows). In each round every arm runs once, one arm per Wi-Fi
  off/on cycle, in a fresh seeded permutation, a fresh connection per arm warmed by 8 frames. With four arms: 192 cycles,
  about three hours (*theory*, as *NM* §5.3). A cell with fewer than 6 rounds is reported and its rule not applied.

### 5.5 The measures

Waits only, never a rate beside them (`CLAUDE.md` §Measurement). Per arm, round and switch, from its own rows:

* **The reader's longest wait**: *pace*, the longest time from an ask to its frame's last byte among the frames asked
  before the switch and landed after it; *fill*, from the switch to the last byte of the last frame in flight at it.
* **Bytes received twice**: bytes of a frame received again once it is whole, and of a part dropped and asked again (Q's
  `twice=`; the page arms row each frame's bytes per attempt, a field the builds owe if a dry run shows it missing).
* **The first frame on the new network**: from the harness's switch stamp to the last byte of the first frame received
  over the new path.
* Beside them, per switch: the arm's outcome (*moved*, *re-dialled*, *died then re-dialled*, *fell back* to `h2`), the
  OS's default-network events (`adb logcat -b events`), the server's path rows and nginx's migration lines.
* D's liveness check, per round: its asks, their bytes and its false re-dials, reported beside D's waits in every cell.

### 5.6 Predictions (from §3; each labelled there)

| cell | Q | B | D | D-today |
| --- | --- | --- | --- | --- |
| Wi-Fi lost, pace | `S_b + D_os` + 0.24–0.51 s, below D-today by at least 0.05 s (*NC* §4's lower bound) | `S + D_os` + `[2R, 3R] + X(f)`, moved at every switch, below D-today (no dial) | between `S` + 0.3 s and D-today | 1.6–2.7 s (*measured*, *NC* §5) |
| Wi-Fi lost, fill: bytes twice | only the data lost in flight if Q moves; the part-received frame if it re-dials | only the data lost in flight (a range resumes) | the part-received frame | the part-received frame |
| Wi-Fi appears, pace | 0.13–0.30 s for a new ask, re-dial ≤ move | Chromium probes back to the default network; the old path alive, so below D-today's 0.25 s (no dial, *theory*) | the pre-switch median, 76–102 ms | 0.25–0.65 s (*measured*) |

**What refutes each** (each median paired with D-today's in the same rounds): on Wi-Fi lost at the pace, Q's median above
D-today's (a native part does not notice sooner, *NC* §4's assumption `D_os ≤ D_wt`), B's above D-today's (a moved
`fetch` is not sooner than a re-dial), D's above D-today's (its changes do not shorten the wait); B dying at more than a
sixth of its held switches (H2's theory); on Wi-Fi appears, Q's median above 0.30 s (*NM* §4's band), B's above 0.25 s
(its connection waits as a re-dial would), D's above 0.2 s (its make-before-break dial does not take the new network,
*NC* §6 item 3); any arm's fill bytes twice outside its
column in more than a quarter of its rounds; D-today outside 1.6–2.7 s in more than a quarter of its rounds (the phone, carrier or place
is not 2026-12-10's: no prediction carried from *NC* §5 is then tested).

### 5.7 The decision rule, fixed now

* **Leads**: in a cell, X leads Y when the median of the paired round differences Y − X exceeds 0.17 s and is positive in
  at least three quarters of the cell's pairs; otherwise neither leads. 0.17 s is the top of what theory gives the installed
  arms for round trips alone (*NC* §4, 0.05–0.17 s), so a lead above it is more than round trips: the setting's share and
  the noticing term §3 item 1 turns on, split as below.
* **The cells, in order**: Wi-Fi lost at the pace (the reader's common state), then Wi-Fi lost on the fill (the
  longest wait; bytes twice reported, not ranked), then Wi-Fi appears at the pace. Q's cells are read at the setting 1,
  B's and D's at the phone's default. With the default 1, the pairs are rounds; with it 0, a pair is the setting-1 and
  setting-0 rounds of the same block and state (a block holds each condition once). Reported beside the ranked contrast,
  not ranked: Q against B and D at the setting 1 and at 0, and each arm's own 0 − 1; the ranked lead is then split into
  what the setting gives every arm and what Q adds.
* **The choice**: among Q, B and D (D-today is the anchor, not a candidate), the arm that no other arm leads in any cell. If more than one, the one that builds least, in the
  order **D, B, Q** (D installs nothing and keeps the client; B keeps the page and adds a door; Q needs an app); among
  A and C, by the relay's fill and the owner's UI decision. If none, **not decided**: the table goes to the owner.
* **Each loser re-checked once** for losing to its build: 12 pace rounds of the loser against the winner, interleaved,
  with the one change its rows point to (Q: the mode *NM* §5.3 did not choose, move or re-dial; B: the other
  form of holding a request; D: the change whose rows lag). The verdict stands if it still loses.
* **Where the hosts saturate**: the phone records per second the CPU time of the CLI and of Chrome's processes (`top -b
  -d 1`) and claims nothing from a second above 50 % of one core for the CLI or 80 % for any of Chrome's; the internet
  host records each server's process and each core (`/proc/stat`) and claims nothing from a second above 80 % of any
  core, nor any fill above the host's ceiling of about 53 Mbit/s
  ([`../../transport/evidence/host-ceiling.md`](../../transport/evidence/host-ceiling.md)).
* **Scope**: one phone, its Chrome, one carrier at one place, one host, `usb_cine`, nginx standing for B's frame door. Q
  times a CLI's network part, not an app's: no `onLosing` warning, no Doze (*NM* §3). The switch is commanded (`svc
  wifi`), which tells the OS at once: Wi-Fi fading, where `change` and the OS's notice may lag and D's liveness check is the
  arm built for it, is untested. Nothing is claimed for iOS, another phone or a product frame door on HTTP/3.

## Fixtures and limits

Documents only: every band is *NC* §5's one phone (an S23, Chrome 158, one carrier at one place, one internet host,
`usb_cine` at a 937 ms pace, Wi-Fi lost and back, 8 rounds) carried through *NM* §4's derivation at quinn-proto 0.11.19;
none holds for another phone, carrier or server stack. No candidate was built and no switch was run for this file.
Not covered: iOS beyond source and documents (no device), desktop's network signals, Doze and background, Firefox,
HttpEngine's source, the frame door over HTTP/3 as product code. The candidates' new code is counted in parts, not days.

## For the owner, in plain words

Four ways to keep a reader's picture coming when the phone changes network were weighed, and none can be ruled out yet.
**A**: the page we have, unchanged, inside a small app whose native piece holds the connection and can move it to the
new network. **B**: the same idea with the phone's own networking: on Android that is simply the page fetching frames
over HTTP/3, which Chrome already moves whenever a request is open (the page can always keep one open), at the cost of a
second way of serving frames on the server; on iPhones a small Swift piece using Apple's networking. **C**: a full native app, which keeps our
Rust core but writes every screen again, once if a cross-platform toolkit is chosen. **D**: today's browser page, reconnecting faster. On the one switch we have numbers
for, leaving Wi-Fi, the browser waited 1.6 to 2.7 seconds, and almost all of that is the phone switching and the browser
noticing, not the reconnect. Moving the connection, rather than reconnecting, saves little against our server: at
best the resend of a picture half downloaded. So an app pays off only if it can notice the change sooner and use mobile
data before the phone has finished switching; the switch-client test measures exactly that, and the probe says whether
the page runs unchanged inside the app. Neither has run. The design stays open until they do.
The final test is now written down before anything is built for it (§5): on one Android phone, the app's network piece,
the page fetching over HTTP/3 with a request always open (one that carries no picture, so no picture is fetched ahead),
and the browser at its best take turns through the same network switches, and the one no other beats by more than 0.17 s
in any switch wins; at a tie, the one that needs least built. The app's network piece is timed from when Android tells
apps of the switch, not from the earlier kernel signal only the test tool can read, and the test is for a switch the
phone is told of at once (Wi-Fi turned off), not for walking out of range. Two of its four arms can run today; the held request and the browser's three improvements must be built first.
