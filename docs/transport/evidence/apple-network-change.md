# Does a reader on an Apple device need a native app to get through a network change?

*2026-12-22. Asked by the measure queue of 2026-12-22 to verify or refute one chain of reasoning; this page
pre-registered its run 2026-12-22, before the first counted run, by the session that runs it (the queue's rule: the page
pushed first, its commit cited in the result). Labels: **source** (a vendor document or pinned code, quoted verbatim,
fetched 2026-12-22), **measured** (a row timed or saw it, the rows named), **derived** (a step written out from those),
**theory** (follows from sources, not checked). It builds on [`connection-migration.md`](connection-migration.md) §4 and
§6 (what each platform migrates, read 2026-12-20) and [`network-change.md`](network-change.md) §4–§5 (what a change costs,
the phone's rows), and repeats neither.*

**The answer in short.** Safari does not migrate HTTP/3 (WebKit never opts in, *source*), but that is not why a reader
on Safari loses the session: the product's session is WebTransport, which no browser migrates, Chromium on Android
included. On two macOS runners (loopback) Safari 27.2 failed its WebTransport session at the page's first send after the
session's address went, 12 of 12, 3 s gone or 20 s, while the WebSocket rode out 3 s (6 of 6); with nothing sent, the
session carried on through 3 s and 20 s and served the next ask (12 of 12, §2's `quiet` cell) (*measured*). So Safari
learns of a loss only at a send: where the page sends into a loss, the re-dial starts at that send and a 3 s loss costs
one; a loss nobody sends into costs nothing. *(Corrected 2026-12-23: this said Safari ended the session 0.04–0.18 s after
the address was removed and a 3 s loss ended it as surely as a 20 s one, "so the re-dial starts at once, and every loss
costs one". Every cut round had an ask within 0.2 s of the cut, and the close came with it.)* On the product's numbers a
move would save at least the re-dial's round trips and the transport file, 0.20–0.57 s of the viewer's 1.7–3.0 s wait,
plus an unmeasured share of the device's switch and noticing (one Android phone, Chrome; no Apple device), and a better
re-dial takes back part of that on the web (*derived*). *(Corrected 2026-12-23: this said the move would save "0.2–0.56 s
of a 1.6–2.7 s wait", a floor written as the saving, against the lab page's wait without the transport file.)* The share
of readers on Apple devices is not known. "The product must be native" does not follow; what would make it follow is in
§5. No Apple, WebKit or Chromium document says whether Safari's HTTP/3 or WebTransport moves to a new network (§6, searched
2026-12-24): "Safari does not migrate" is our reading of WebKit's source and a macOS run, not a vendor's word.

## The chain, link by link

The claim as given: *"many readers use Apple devices; Safari does not migrate HTTP/3; so the web cannot serve them across a
network change, and the product must be native."* Taken apart:

| | link | label | holds? |
| --- | --- | --- | --- |
| L1 | many readers use Apple devices | **not known here** | the missing number (§5) |
| L2 | Safari does not migrate HTTP/3 | source (WebKit) and theory (beneath it); no vendor sentence says it (§6) | §1, §6 |
| L3 | the product's session would migrate if Safari migrated HTTP/3 | source | no: the session is WebTransport, which no browser migrates; HTTP/3 `fetch` is not the product's wire (§1) |
| L4 | without migration the web "cannot serve them across a network change" | measured on Android Chrome; on Safari, measured on macOS runners | it serves them by a re-dial, which Safari starts at the first send after the loss (*corrected 2026-12-23*: this said "at once"); the cost is §3's |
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
only with a late enough OS (connection-migration.md §6.2). The gate is the build's minimum OS: `HAVE_WEBTRANSPORT` needs
`__MAC_OS_X_VERSION_MIN_REQUIRED >= 260000` (`Source/WTF/wtf/PlatformHave.h` at `main` `3ed1d17d358e`, read 2026-12-23,
*source*), so at `main` a Safari built for macOS 15 would have it off; the run contradicts that reading: Safari 27.2 on
macOS 15.8.3 opened every session (§2). Which build or setting turns it on there is not read.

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

### Runs

Runs that fail before the first counted round (the build, the certificate, the server's checks) are setup, listed here,
not counted. The first run on each runner that completes every round with dials that open is the counted run.

*This rule was written after the setup run below, which served no frame (every dial refused), so no result could steer it.*

* Setup, not counted: run `51183971548` at `b7322b869`, both runners through all 18 rounds, every dial refused: the server
  answered `session refused: origin not allowed origin="http://127.0.0.1:8765" authority="10.77.0.1:4433"` (its origin
  check wants `--allow-origin` once the session's host is not the page's). Its `where.txt` is kept (below): the runner's
  interfaces did not depend on the dial.
* **Counted**: run `51186222014` at `718bf0b63`, 2026-12-22 22:30–22:39 UTC, both runners through all 18 rounds, every
  dial open. This page was pushed at `fe9aa98e0`, before it. Raw rows: [`lab/apple-network-change/rows/`](../../../lab/apple-network-change/rows/),
  one folder a runner (`rows.jsonl` a row a round, `where.txt`, `server.log`, `page.log`; the logs with their ANSI colour
  codes stripped, `rows.jsonl` byte-identical to the artifact's); the setup run's in `setup-51183971548/`.

* Not counted: run `51188955135` at `da2c1b3bc`, started by the push of these rows (the workflow takes every path under
  `lab/apple-network-change/`), cancelled before its rounds.

### Results (*measured*, behaviour only)

Both runners: Safari 27.2, arm64; `macos-15` is macOS 15.8.3 (24H241), Safari build 20625.2.8.18.4; `macos-26` is macOS
26.7.3 (25G342), build 21625.2.8.18.4 (`where.txt`). Every round armed, every frame served was exact. Times from the
cut (`removedAt`) or, marked R, from the restore (`restoredAt`); 3 rounds a cell, `macos-15` then `macos-26`.

| arm | cut | what the page saw | `macos-15` | `macos-26` |
| --- | --- | --- | --- | --- |
| `wt` | none | 3 frames after the cut, 0.51–0.53 s apart | 3 of 3 | 3 of 3 |
| `wt` | blip (3 s) | the session **closed by Safari** (`WebTransportError`, empty message), the pending ask failing "session closed"; never served again | 3 of 3, closed at 0.04–0.07 s | 3 of 3, closed at 0.07–0.12 s |
| `wt` | lost (20 s) | as blip | 3 of 3, closed at 0.05–0.18 s | 3 of 3, closed at 0.06–0.15 s |
| `ws` | none | 3 frames after the cut | 3 of 3 | 3 of 3 |
| `ws` | blip (3 s) | the session **rode it out**: the ask pending across the gap served, then two more | 3 of 3, first at R+0.06, R+2.10, R+2.11 s | 3 of 3, first at R+0.10, R+2.06, R+2.11 s |
| `ws` | lost (20 s) | no close: the ask ended by the client's own `FrameTimeoutError` at 15.0 s; the retry after the restore (R+4.8–4.9 s) failed at once, "session closed (code 1006)" | 3 of 3 | 3 of 3 |

In the closed rounds the close came 0.002–0.012 s after the page's first ask past the cut in 11 of 12, that ask 0.03–0.18 s
after the cut; in one (`macos-15`, order 4) it came 0.035 s before that ask, but frame 2 had arrived 0.002 s before the cut,
so Safari's own acknowledgement of it was due inside the gap (*theory*: a QUIC receiver acknowledges within its max ACK
delay, 25 ms by default, RFC 9000 §18.2). So every close fits a send failing on the removed address. *(Corrected
2026-12-23: this said "so Safari closes without waiting for the page to write"; that round's own send is the other
reading, and the run cannot split them.)* The server did not hear the cut
sessions close: 10 of the 12 ended on its side `connection lost: timed out`, 30–31 s after their cut (its idle timeout;
*theory* for the 30 s: quinn's default, not set by the server), and none was resumed when the address came back. The
other two, each runner's last cut round, ended `closed by peer` 7–8 s after their cut, 4–5 s after the restore, as the
run ended and the driver let Safari go (*theory*: Safari's close on quitting, sent once the address was back). The WebSocket sessions cut for 20 s ended on the server `Connection reset by peer` when the
retry was made.

`where.txt` on both: interfaces `lo0 gif0 stf0 anpi0 XHC12 en1 en0 utun0`–`utun3`; `en0` holds `192.168.64.5/24` (`macos-15`) and `192.168.64.3/24` (`macos-26`), `en1`
is an Ethernet port that is up with no IPv4 address; a `feth` pair can be created (`feth0` made and destroyed); the route
to the session's address is `interface: lo0`, and `route get` on `en0`'s own address names `en0` (the theory said `lo0`:
*not held* as `route` prints it; whether the packets still loop back inside the host is not read).

### Verdict, with its scope

* **P1 held**: 12 of 12 control rounds served; the other cells stand.
* **P2 refuted**: Safari's WebTransport session is not left hanging when a send meets a dead path; it failed at the
  page's first send after the address went (6 of 6, 0.04–0.18 s after the cut), and the product's client failed that ask
  "session closed" at once. Where the page sends into the loss, the noticing `D_wt` on Safari is that send's, not the
  client's 3 s timer; with nothing sent Safari ended nothing in 20 s (the `quiet` cell, 12 of 12), so `D_wt` on Safari
is the next send's. *(Corrected 2026-12-23: this said "Safari ends it within
  0.04–0.18 s of the address's removal" and "`D_wt` on Safari is about a tenth of a second": every round sent within
  0.2 s of the cut, so the time is the page's ask's, not Safari's noticing.)*
* **P3 held**: the WebSocket is not closed within 15 s (6 of 6).
* **P4 refuted**: a 3 s loss of the address, with the page asking a frame inside it, ended Safari's WebTransport session
  every time (6 of 6); the session did not wait for the path to come back. So on Safari a short loss that a send meets
  costs a re-dial, where the stack allowed otherwise (the same addresses came back; the server would have kept the
  connection to its idle timeout). With nothing sent, a 3 s and a 20 s loss were ridden out on the same session (the
`quiet` cell, 12 of 12): the re-dial is the send's cost, not the loss's. *(Corrected 2026-12-23: this said "a 3 s loss of the address ends Safari's
  WebTransport session every time" and "every short loss costs a re-dial"; a loss with nothing sent was not run.)*
* **P5 held**: the WebSocket rides a 3 s loss, served 0.06–2.11 s after the restore (6 of 6; four of six near 2.1 s,
  TCP's retransmission backoff, *theory*).
* **P6** (behaviour only): no session was usable after 20 s: WebTransport was already closed, the WebSocket reset.
* **Scope**: two GitHub-hosted macOS runners, Safari 27.2 on macOS 15.8.3 and 26.7.3, loopback, one address removed
  from an interface that stays up, both ends losing it, 3 rounds a cell. Not an interface going down, not a new
  interface coming up, not iOS or iPadOS, not a real radio. *Theory*, not tested: WebKit fails the session only on the
  framework's `failed` (§1), so it was Network.framework that failed the group on a lost local address; whether iOS's does
  the same on Wi-Fi lost is the device reading this cannot replace. A switch to a second interface was not built: the
  runner has a second port (`en1`) but no second path to a server on the same host (§2).

### The `quiet` cell (pre-registered 2026-12-23, before its run)

*Pre-registered 2026-12-23 by the session that runs it, pushed before its run, from the review's B1: every cut round
above sent inside the gap, so they cannot tell a path noticed from a send failed.*

**Decides.** Whether Safari ends a WebTransport session when its address goes and nothing is sent, and so: the page's
`D_wt` line (Safari's own noticing, or the page's next send), and its short-loss line (a short loss costs a re-dial
always, or only when a send meets it).

**Outcomes and what each leads to.**

* `wt` closed before the restore, with nothing sent: Safari (or the framework beneath it) notices the loss itself;
  `D_wt` on Safari is that close's time from the cut, and every loss past it costs a re-dial.
* `wt` not closed, the first ask after the restore served on the same session: Safari learns of a loss only by a send;
  a short loss nobody sends into costs a reader nothing, and `D_wt` is the next send's (the client's ask, or its 3 s
  silence timer when an ask is pending, `docs/CLIENTS.md`).
* `wt` not closed before the restore, the first ask after it failing: the session is broken without a close to tell the
  page; the noticing is that failed ask's.

**Cells.** `quiet` rounds: `cut` `blip` (gone 3 s) and `lost` (gone 20 s), `arm` `wt` and `ws`, 3 rounds a cell an arm,
12 a runner, in one order shuffled with seed 1223, on `macos-15` and `macos-26`, on the same workflow
(`.github/workflows/apple-network-change.yml`, `run.sh --quiet --seed 1223`).

**A round.** As §2's, but after frames 0–2 the page sends nothing until 1 s after the driver's restore
(`restoredAt`, written into the page by the driver), then asks as before: frames one at a time, 500 ms apart, until 3
are served; on a failed ask it watches for `closed` until 25 s from the cut and asks once more if none came. Recorded:
`closed` (time and how, `wt` only: the WebSocket client has no close promise the page reads) and every ask after the
restore, whose first is "served on the same session" if exact. Neither client sends anything on its own while no ask is
pending (no timer in `client/transport/ts/session.ts` or `ws-session.ts`); the server sends no keep-alive by default
(`server/src/transport/tuning.rs`). Safari's own QUIC may (an ACK, a PING): that is what the cell sees.

**Predictions (*theory*).**

* Q1 (`blip`, `wt`): not closed; the first ask after the restore served. Grounds: WebKit ignores `waiting` (§1); with
  nothing to send, no send fails, save an acknowledgement still owed for frame 2 when the cut falls within its max ACK
  delay of frame 2's arrival (25 ms by default, RFC 9000 §18.2; the rows give both times, and such a round is named). Refuted if `closed` comes, or the
  first ask fails, in 2 or more of 3 on a runner.
* Q2 (`lost`, `wt`): as Q1, unless Safari's QUIC sends a keep-alive inside 20 s; refuted as Q1. A close here gives its
  time from the cut, the noticing with nothing sent.
* Q3 (`blip` and `lost`, `ws`): the first ask after the restore served (TCP with nothing in flight sends nothing).
  Refuted as Q1.

**What voids a round.** As §2's. **Where the host saturates.** As §2's: only ordering against 1 s, 3 s and 20 s.

**Its verdict moves** this page's `D_wt` lines (§2's P2, §3) and short-loss lines (§2's P4, §5, the answer in short, the
owner's words) and the `docs/transport/design.md` line, whichever way it comes out.

#### Run, results and verdict (2026-12-23)

**Run**: `51212532825` at `8688247a0`, 2026-12-23 00:51–00:59 UTC, both runners through all 12 rounds; this section was
pushed at `35748ed1f`, before it. Same runners, macOS and Safari builds as §2's (`where.txt`). Raw rows:
[`lab/apple-network-change/rows/quiet-51212532825/`](../../../lab/apple-network-change/rows/quiet-51212532825/), laid out as §2's
(`rows.jsonl` byte-identical to the artifact's, `cmp`). Not counted: run `51213858528`, started by the push of these rows,
cancelled before its rounds.

**Results** (*measured*, behaviour only). Every round armed; every frame exact; the address gone 3.13–4.24 s (`blip`,
the driver's own calls adding to the 3 s) or 20.11–20.28 s (`lost`). Times marked R from the restore.

| arm | cut | before the restore | the first ask after it (asked R+1.01–1.07 s) | `macos-15` | `macos-26` |
| --- | --- | --- | --- | --- | --- |
| `wt` | blip | no `closed` | served on the same session, then two more | 3 of 3, R+1.03–1.05 s | 3 of 3, R+1.02–1.07 s |
| `wt` | lost | no `closed` | as blip | 3 of 3, R+1.04–1.07 s | 3 of 3, R+1.04–1.08 s |
| `ws` | blip | — | as blip | 3 of 3, R+1.03–1.07 s | 3 of 3, R+1.04–1.07 s |
| `ws` | lost | — | as blip | 3 of 3, R+1.05–1.06 s | 3 of 3, R+1.01–1.07 s |

Every `wt` row's `closed` comes 0.50–0.51 s after its last frame, `closeCode` 0: the page's own `session.close()` after
its pace, not Safari's. The server logged each `wt` session's end at the page's own close, none `timed out`: `macos-15`'s six
`session closed by peer`, `macos-26`'s six `session ended err=stream reset by peer` (`grep -c` on each `server.log`). *(Corrected
2026-12-23: this said all 12 were logged `closed by peer`.)* No `wt` round
had frame 2 arrive within 25 ms of the cut (the nearest 0.026 s before it), so the owed-acknowledgement case Q1 names was
not met. `online` stayed empty in every row.

**Verdict, with its scope.**

* **Q1 and Q2 held**: with nothing sent, Safari did not end its WebTransport session when its address went, in 3 s or in
  20 s, and the same session served the next ask (12 of 12). With §2's rows: Safari learns of a lost address at a send,
  not by itself. So on Safari `D_wt` is the next send's: the reader's next ask, or a pending ask's own traffic; a short
  loss nobody sends into costs the reader nothing.
* **Q3 held**: the WebSocket served the first ask after the restore, 12 of 12.
* **Scope**: as §2's (two macOS runners, Safari 27.2, loopback, an address removed from an interface that stays up),
  losses up to 20 s against a server idle timeout of 30 s (*theory*: quinn's default). Not a loss that keeps the address
  (no send error at all), not an iPhone; whether iOS's framework fails a session on a lost Wi-Fi interface with nothing
  sent is the device reading this cannot replace.

## 3. What a reader on Safari feels: a new dial against a moved connection

On the product's own numbers (network-change.md §4's terms, §5's rows: one Android phone, Chrome 158, its carrier, `usb_cine`;
none of it is an Apple device's). The reader's wait when Wi-Fi is lost and the session is re-dialled, against a native
client that moves its connection (both *theory*, the bands of §4 there):

* re-dial (every browser, Safari included): `S + D_wt − a + T + 2.1R + R + X(F)`
* moved (native QUIC migrating, an upper bound): `S + D_os − a + R + X(F)`

The difference is `(D_wt − D_os) + T + 2.1R` (*derived*); the moved wait being an upper bound, it is the least a move
saves. On the phone's mobile path (`R` 49–111 ms at the server, *measured*): the dial `2.1R` is 0.10–0.23 s and the
transport file `T` (`2R`–`3R`) 0.10–0.33 s (*derived*), together at least 0.20–0.57 s of the viewer's 1.7–3.0 s wait
(*derived*: the lab page's 1.6–2.7 s, *measured*, plus `T`), with `T`'s tail of up to 5 s more when its fetch hangs on the
dead path, which a move never pays (*theory*, network-change.md §2). *(Corrected 2026-12-23: this said "together
0.2–0.56 s of the 1.6–2.7 s the reader waited".)* The rest is the phone's switch `S` and the noticing `D`, which the rows
cannot split (network-change.md §5: no OS network event); a move pays `S` too (*theory*), and for `D` only in the part where the OS tells a native app sooner than the page learns. On
Safari that part is small where §2's run reaches and the page is asking: Safari failed the session at the first send
after its address went (*measured*, macOS, loopback), so the product's re-dial starts then, not after its 3 s timer;
with nothing sent Safari did not notice in 20 s (§2's `quiet` cell), so `D_wt` there is the reader's next ask's; not
measured on an iPhone. *(Corrected 2026-12-23: this said "Safari closed the session
0.04–0.18 s after its address went", as if Safari noticed the loss.)* A half-received frame, sent again whole on a re-dial, is the one more loss (`X(F)` against `X(f)`).

**What a better re-dial removes on Safari** (*theory*): `T`, by not fetching the transport file again before a re-dial
(0.10–0.33 s here); the dial's second round trip, with 0-RTT where Safari offers it (not read for Safari's WebTransport,
reconnect-0rtt.md); and, where Safari does not close the session itself, the noticing, by a shorter silence timer, since Safari gives the page no network-type signal:
MDN's browser-compat-data (`main` at `f1c5d4cde171`, read 2026-12-22) lists `api.NetworkInformation` for Safari as
`"version_added": false` and Safari on iOS as its mirror (*source*). Safari does have `online` and `offline`: the same
data lists `api.Window.online_event` for Safari `"version_added": "4"` and Safari on iOS `"3"` (*source*, read
2026-12-23); a page can re-dial on them where Safari fires them (*theory*). The run's page recorded them and every row has
`online: []`; this fixture cannot fire them (`en0` stays up), so whether Safari fires them on a lost Wi-Fi is not read.
A WebSocket kept warm beside the session rides a short loss the session does not (§2: 6 of 6 at 3 s), so asks can go on
over it while the session is re-dialled (*theory*, not built). And resuming a half-received frame from its received
part, instead of sending it again whole, is the protocol's choice and open to a re-dial too (*theory*), not a move's
alone. What it cannot remove is `S`, the device's own switch, and the dial's first round trip. So a move saves over the
best re-dial on Safari at least about one to two round trips, and whatever `D_wt − D_os` and share of `S` the run and a
device leave (*derived* from the terms above). *(Corrected 2026-12-23: this said "the most a move saves", and counted the
resent partial frame as a move's alone.)*

**A short loss** (*measured* where §2 reaches, scoped by its `quiet` cell): where a send meets a 3 s loss, Safari ends the
WebTransport session and the reader pays a whole re-dial, `D_wt + T + 2.1R + R + X(F)` after the gap, for an outage the
server would have kept to its 30 s idle timeout; a native connection that is not failed by its send, or the WebSocket,
pays the gap and its retransmission's wait (§2: the WebSocket's ask served 0.06–2.11 s after the restore, 6 of 6). Where
nothing is sent during the loss, Safari's session rides it and the reader pays nothing (§2's `quiet` cell, 3 s and 20 s,
12 of 12). This cost is outside the sums above, which are for a switch.

## 4. What a native app gains on Apple, stack by stack (*source* where quoted, else *theory*)

| stack | moves the connection? | carries the product's wire? | what is gained over Safari |
| --- | --- | --- | --- |
| URLSession, HTTP/3, `.handover` | yes, when the app opts in; URLSession's own `.handover`: "A Multipath TCP service that provides seamless handover between Wi-Fi and cellular in order to preserve the connection." (for HTTP/3, WWDC22's opt-in, §1) | no WebTransport in URLSession (connection-migration.md §6.2, *not found*); a request a frame would ride it | a request in flight moves on Wi-Fi lost; on Wi-Fi back, the better-path event below (*theory*); a wire change for the product |
| Network.framework QUIC, `.handover` | yes, as above, for `NWParameters`: "only use other interfaces when the primary interface is lost" | QUIC streams, not WebTransport, unless the app frames WebTransport itself (next row); WebKit reaches the framework's WebTransport by soft link, `MAYBE_SOFT_LINK(nw_parameters_create_webtransport_http)` (*source*), not found in Apple's public reference | the move, told by the OS; the server already allows migration (`quic.migration(true)`, connection-migration.md §6.2) |
| Network.framework QUIC, an in-app WebTransport over HTTP/3 | as the row above | yes (*theory*): WebTransport over HTTP/3 is a framing on QUIC streams (and datagrams), so an app that writes the HTTP/3 and WebTransport layers on the framework's QUIC streams keeps the server's wire; no such client for Network.framework is known here ([`../../native/quic.md`](../../native/quic.md) §4 lists WebTransport clients on other stacks) | the move and the server unchanged, at the cost of an HTTP/3 and WebTransport layer in the app (*theory*, not built) |
| the product's own QUIC in the app | only if the app rebinds its socket on the OS's path change (quinn's `Endpoint::rebind`, *theory*: not read for this page) | yes, the same wire | the move on the app's own rule, either direction; the most control, the most code |

Apple's multipath modes, each API's own text (*source*, Apple's developer documentation, read 2026-12-23).
`NWParameters.MultipathServiceType`: `.handover` "Enable multipath, but only use other interfaces when the primary
interface is lost."; `.interactive` "Enable multipath to use other interfaces when the primary interface encounters loss
or delay."; `.aggregate` "Enable multipath to maximize bandwidth across multiple interfaces.".
`URLSessionConfiguration.MultipathServiceType`: `.handover` as in the table; `.interactive` "A service whereby Multipath
TCP attempts to use the lowest-latency interface."; `.aggregate` "A service that aggregates the capacities of other
Multipath options in an attempt to increase throughput and minimize latency." and "This option is available only for
experimentation.". Whether QUIC honours `.interactive` or `.aggregate` is not documented (WWDC22 shows `.handover` only,
§1). `NWConnection.betterPathUpdateHandler`: "A handler that receives updates when an alternative network path is
preferred over the current path." and "If you can migrate your work to a new connection, try establishing a new
connection. Once that new connection is ready, cancel the original connection."

`.handover`'s rule bounds what the system's move gives: the connection leaves the primary interface only when it is lost,
so the switch that a make-before-break dial helps most (mobile to Wi-Fi, network-change-ranking.md) is not the one it
moves (*theory* from the quoted rule); the better-path event is how a native app gets that one, by its own new
connection made before the old is cancelled, a re-dial the OS prompts (*theory* from the quoted text). *(Corrected
2026-12-23: the table said "nothing on Wi-Fi back".)* A native app also notices sooner (`D_os`, the OS's path update) without moving
anything: a native re-dial gets that part of the gain with none of the migration (*derived*, §3's terms).

## 5. The conclusion's strength

"The product must be native" follows from the chain only if all of these hold, and the chain as given rests on L2, which
is true but is not the reason:

1. **L1, the share of readers on Apple devices, is large.** *Not known here*: the missing number. How to get it: the
   visit reports' `device.engine` and `device.system` ([`../../adr/telemetry-in-production.md`](../../adr/telemetry-in-production.md)),
   counted over real visits (`from: user`). One trap (*theory*, not checked on a device): Safari on an iPad asks for
   desktop sites by default and names itself a Mac, so `device.system` would count iPads as Macs unless it reads
   touch support too.
2. **Network changes during a reading are common for them.** No frequency source (network-change-ranking.md): Wi-Fi
   lost and mobile to Wi-Fi rank first by wait, not by rate; a reader at a desk on one network meets none.
3. **The saving is above the bar.** §3: on the product's numbers (one Android phone, Chrome) the move saves at least
   `T + ~2R`, plus an unmeasured share of `S + D`, of a 1.7–3.0 s wait whose split between the device's switch and the
   noticing the rows cannot give, and a better re-dial takes `T`, part of `D` and the partial frame back on the web.
   Apart from a switch, a short loss that a send meets costs a re-dial on Safari (§3, *A short loss*). *(Corrected
   2026-12-23: this said "a wait whose bulk is the device's own switch", not measured.)*
4. **A native client on Apple would actually move.** Only with a multipath mode on a system stack (the product's wire
   only with an in-app WebTransport framing) or the product's own QUIC rebinding its socket (§4); the server must keep a moved connection (it does, by its config).
5. **The web cannot do as well some other way.** Every browser re-dials, Chromium on Android too (L3), so this is a
   reason for native on every platform or on none.

**What would refute it.** A count of visits where Apple devices are a small share; a device reading where a better
re-dial on Safari comes within one or two round trips of a native move. §2's run took one candidate refuter off the
table where a send meets the loss: Safari does **not** ride out a short loss on the same session then (a 3 s loss with
an ask inside it ended it, 6 of 6), so on Safari a short outage that a moved or a patient connection would survive costs a
re-dial; and Safari tells the page at that send, so the re-dial is not late while the page is asking. A short loss nobody sends
into was ridden out (the `quiet` cell, 12 of 12), so that refuter stands for a reader between asks. *(Corrected
2026-12-23: this said "a 3 s loss ended it" and "Safari tells the page at once", without the send the run made in every
gap.)* **What would strengthen it**: on an iPhone, a close at the first send into a loss that keeps the
address, or a close with nothing sent (a short outage; a cell-to-cell change, which by network-change-ranking.md keeps it and should not touch the
local address at all, *theory*), a large Apple share in the visit reports, and a measured rate of Wi-Fi-lost changes
during readings. *(Corrected 2026-12-23: this said "the same early close on an iPhone for losses that keep the address".)*

**As it stands** (scope: WebKit `main` 2026-12-22, Safari 27.2 on two macOS runners, the product's numbers from one
Android phone, Chrome): L2 holds and is beside the point; L3 fails (no browser migrates the product's session); L4 holds in
the weak sense that every browser re-dials, and Safari re-dials at the first send into a loss, not late (*corrected
2026-12-23*: this said "early"); L5 is unproven: the least a move saves over a re-dial on the product's numbers is a fraction of a second of a 1.7–3.0 s
wait, plus a share of the switch and the noticing the rows cannot split, and L1 is unknown. *(Corrected 2026-12-23: this
said "against a wait dominated by the device's own switch".)* The claim "the product must be native" does not follow from it today.

## 6. What the vendors say in their own words (searched 2026-12-24)

*Asked: can "Safari does not migrate" be quoted from Apple, WebKit or Chromium, or does it stay our reading of the source?
Searched 2026-12-24 by the row that wrote this section; every quote **source**, verbatim, fetched that day. HTTP/3 and
WebTransport are kept apart because a vendor could say one and not the other.*

**The answer.** In what could be read, no Apple, WebKit or Chromium document, release note, bug, commit message, forum answer or
standards thread says whether Safari's HTTP/3 or its WebTransport moves to a new network. Three forum threads on WKWebView and
multipath, one with a bare "No." of unknown author, could not be read (a verification page); an Apple engineer's 2022 answer that
could be read says only that WKWebView follows the system's default route and cannot be steered to an interface. What Apple does say is about apps, and its
two sessions read differently: one says an app must opt in, the other says it gets interface changes without doing
anything. So "Safari does not migrate" stays **read from WebKit's source (§1), seen on macOS (§2)**; it cannot be quoted. The
question below is written for the owner to post, or not.

**What each place returned.**

| place | what was searched | returned |
| --- | --- | --- |
| WWDC20 10111, *Boost performance and security with modern networking* (June 2020) | the transcript | multipath is TCP's and an app's opt-in: "On the client, you can opt into Multipath support by setting the multipathServiceType property on your URLSessionConfiguration or on your NWParameters object if using Network.framework." Safari only for HTTP/3 as an experiment: "You can also try out the same HTTP/3 support in Safari via experimental settings." No "migration", no "WebKit" |
| WWDC21 10094, *Accelerate networking with HTTP/3 and QUIC* (June 2021) | the transcript | HTTP/3 in general, not Safari: "The protocol also supports connection migration which allows connections to move seamlessly across different network interfaces without reestablishing a session, for example, between cellular networks and Wi-Fi." Neither "Safari" nor "WebKit" in the transcript |
| WWDC22 10078, *Reduce networking delays for a more responsive app* (June 2022) | the transcript | "When a device moves from Wi-Fi to cellular, it takes time to reestablish new connections and that can make your application stall." "Using connection migration eliminates those stalls." "To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters." Safari is named once, about speed only: "Comparing Safari traffic for different HTTP versions, HTTP/3 is the fastest of them all." |
| WWDC25 250, *Use structured concurrency with Network framework* (June 2025) | the transcript | "It also supports network interface transitions and proxies, enabling things like Wi-Fi Assist and multi-path protocols without you having to do anything at all." And: "When Network framework detects that network conditions have changed, it will go back to preparing while it tries to connect to the remote endpoint." No QUIC migration, no Safari |
| WWDC 2023 and 2024 | a web search for their sessions on QUIC, HTTP/3, connection migration (2026-12-24) | none returned; each year's session list was not read in full |
| Apple tech talk 111378, *Adapt to changing network conditions* (date not on the page) | the transcript | "apps can use multipath technologies such as multipath TCP and QUIC to create connections that seamlessly migrate between cellular and Wi-Fi if connectivity is lost." Whether that is opt-in is not said |
| `NWParameters.MultipathServiceType` (developer.apple.com) | the page | `disabled` "Disable multipath."; `handover` "Enable multipath, but only use other interfaces when the primary interface is lost."; no word on QUIC, browsers or the default |
| Safari release notes 26.4 (24 March 2026) to 27.4 beta (15 December 2026), eight pages | `WebTransport`, `QUIC`, `HTTP/3`, `migrat`, `multipath`, `handover`, `network change` | 26.4 only: "Added support for WebTransport.  (165721145)" and "improved `WebTransport` stream handling. (165474756)"; nothing on a network change. The 26.4 post on webkit.org says the same and nothing on migration (12-24's finding, re-read) |
| Safari Technology Preview notes 225 to 260 | the same words | 234 only, the same stream-handling fix; nothing on a network change |
| WebKit `main`, every commit 2024-06-01 to `2136abd80bb0` (2026-12-24) | messages with `WebTransport` (253 commits) and `migrat`, `multipath`, `handover`, `network change`, `viab`, `nw_path`; all messages for `multipath`, `handover`, `connection migration` | none on a network change; the hits are unrelated (data migration, media handover tests, IDL interfaces) |
| bugs.webkit.org | the 132 bugs whose title has `WebTransport`; quick searches for migration, multipath, handover, `multipathServiceType`, HTTP/3 with a network change | none on a network change. Nearest: 300124 *WebTransport should notify JS of connection group failures* (filed 2025-10-03, RESOLVED), the `failed` path §1 reads |
| bugs.webkit.org 247943, *REGRESSION (Safari 15.6.1-16.6): WebSocket in latest Safari does not emit onclose event when internet is turned off (wifi or cellular)* (filed 2022-11-15) | the bug (WebSocket, the fallback's transport, T6; not migration) | 2023-04-11, a WebKit maintainer: "The cause of this bug is outside of WebKit." and "the bug was fixed in rdar://103927601 and shipped in macOS 13.3.1 and iOS 16.4.1." The reporter, 2023-04-13: "by my testing it is not fixed." RESOLVED, CONFIGURATION CHANGED 2024-05-17 |
| WebKit `standards-positions` | issues with "migration", "network change" | none about WebTransport's network behaviour |
| Apple Developer Forums, the QUIC tag (20 threads to December 2026) | titles and visible text | no Apple answer on migration read. Two developer posts (June and October 2026) report a crash "during QUIC connection path migration on iOS 26" and say "new path migration probe logic was introduced"; that is a developer's reading, not Apple's, and says nothing of Safari. The threads themselves answered with a verification page or HTTP 429: not read |
| Apple Developer Forums outside the QUIC tag: threads 794613, 795547, 795553 (WKWebView against `NSURLSession` with multipath) | a web search (2026-12-24, twice), then each thread once by the fetch tool (2026-12-24) | **found by search, not read: a verification page, then HTTP 429.** The search showed developers reporting that `NSURLSession` with `NSURLSessionMultipathServiceTypeInteractive` falls back to cellular on a Wi-Fi with no Internet while WKWebView does not, a question whether any WKWebView setting gives the same switch, and a bare "No." in 795547 whose author the search did not show. WKWebView is WebKit's engine in an app, not Safari, and a Wi-Fi with no Internet is not a lost one |
| Apple Developer Forums thread 712896 (August 2022, WKWebView on an accessory's Wi-Fi) | the thread, read 2026-12-24 | an Apple DTS engineer: "`WKWebView` has no way to force it to run over a specific interface." and "APIs that rely on the default route, like `WKWebView`, start failing." WebKit's engine follows the system's default route; nothing on migration or QUIC |
| W3C `w3c/webtransport` issues | "migration", "network change" | none on whether a session survives one; #683 (2025-08) on RTT "per path ... it might change after connection migration", #614 (closed 2025-09) on idle timeouts, neither a vendor's statement of behaviour |
| IETF `webtrans` drafts' issues; its minutes as a web search returned them (IETF 106 BoF, 110, 111, 114, 116, 117, 119, 120, 122, 123, 124) | issues: "migration", "network change"; minutes: a search for "connection migration" | none in the issues; none in the minutes' excerpts the search showed (the minutes were not each read in full); `draft-ietf-webtrans-http3-17` does not contain the word (connection-migration.md §1) |
| Chromium: blink-dev, web-transport-dev, chromestatus | intents for WebTransport, its draining (15 October 2026); the list for "network change", "switching network" | the draining intent names no network change; one developer's 2022 report, "the connection lost was triggered soon after switching the network", has no answer. The one Chromium document that bears on it is still chromestatus's "The API does not use cookies, HTTP authentication or socket pooling." (connection-migration.md §2) |
| QUIC interop runner | its implementation list | Chrome is a client there; no Apple or WebKit stack, so no interop result can speak for Safari |

**For HTTP/3 and for WebTransport, apart.**

* *HTTP/3 in Safari.* Apple's words: migration is an app's opt-in (WWDC22) and, in a later session, interface transitions
  come "without you having to do anything at all" (WWDC25). Neither names Safari or a browser. With WebKit's source
  never setting `multipathServiceType` (§1), the WWDC22 sentence gives "Safari does not opt in" as **derived** from a
  vendor's rule and a reading; WWDC25's sentence is the reason it cannot be called proven: read alone, it would let
  Network.framework move a connection that never opted in, and what it does for a QUIC connection is not said.
* *WebTransport in Safari.* No vendor sentence at all. §1's reading (no multipath set, `waiting` ignored, `failed` ends
  the session) and §2's runs are all there is.
* *Chromium.* No sentence either way for WebTransport; for HTTP/3, the source-code reading of connection-migration.md §2
  (migration by default on Android only) stands, unconfirmed by a document.

**The question, ready to post** (for bugs.webkit.org, component *New Bugs* or *Networking*, or the Apple Developer
Forums' Safari & Web topic; written 2026-12-24; names no product or person; this row posts nothing):

> **Title:** Does Safari's WebTransport (or HTTP/3) session move to a new network interface?
>
> On iOS and macOS, when the interface a WebTransport session uses goes away (for example Wi-Fi is lost and cellular
> remains), is the session expected to continue over the new interface, or to fail so the page reconnects?
>
> The same question for HTTP/3 `fetch` requests in Safari.
>
> WWDC22 session 10078 says apps opt in with `multipathServiceType = .handover`; WWDC25 session 250 says Network
> framework handles interface transitions "without you having to do anything at all". Reading WebKit's
> `NetworkTransportSessionCocoa.mm`, we see no `multipathServiceType` set, and a `waiting` group state is not passed to
> the page. Is that the intended behaviour, and is it the same on iOS as on macOS?
>
> Knowing which to expect lets a page decide whether to re-dial at once or to wait.

## Fixtures and limits

Two GitHub-hosted macOS runners (`macos-15`, `macos-26`, arm64), the Safari each carries (its version in `where.txt`),
loopback (no loss, no real radio, no interface going down), one address removed on an interface that stays up, both
ends losing it at once, 3 rounds a cell, one frame size (128 KiB, 40-frame synthetic series, `lab/safari-session/make_series.py`),
the server built for macOS with pool reads (`lab/safari-session/macos_build.py`). Nothing here is an iPhone's or iPad's:
iOS's Network.framework may act on a lost Wi-Fi interface differently from macOS on a removed loopback alias.
§6 is a search, not a run: web search and the vendors' own pages, release notes and trackers as fetched 2026-12-24; WebKit's
commits from 2024-06-01 only; Apple's forum threads and Chromium's tracker not read beyond titles and search results, but
thread 712896; threads 794613, 795547 and 795553 unread (a verification page), so every "none" in §6 is scoped to what was read.

## For the owner, in plain words

The claim was: many of our readers have Apple devices, Safari cannot carry a connection across a network change, so the
web cannot serve them and we must go native. The middle step is true but is not what matters: our viewer's connection
is of a kind that no browser carries across a change, Chrome on Android included, so every browser reconnects, and that
is already how the viewer works. We then drove the real Safari on two of GitHub's Macs and pulled the network address out
from under a live connection while the page kept asking for images. Safari dropped our connection the moment the page
next sent a request, and told the page then, so the viewer can reconnect straight away rather than wait for its own
3-second timer; but it dropped it even when the address came back after 3 seconds, so on Safari a short drop that a
request runs into costs a reconnect (the slower WebSocket backup rode out the 3 seconds). A second run kept the page
silent during the drop: then Safari kept the connection through 3 and 20 seconds and the next image came over it, every
time, so a reader who is not loading anything when the network blinks loses nothing.
*(Corrected 2026-12-23: this said Safari dropped the connection "within a fifth of a second" and that "every short drop
costs a reconnect".)* On our own measured numbers (one Android phone in Chrome; no Apple device), a reconnect costs at least a fifth to
half a second more than a moved connection would, out of the 1.7 to 3.0 seconds the viewer would wait when a phone leaves
Wi-Fi; the rest is the phone switching networks and noticing it, which our numbers cannot split, and a native app might
save part of that too. A native Apple app could move its connection with Apple's multipath settings on Apple's own
networking, which speaks our viewer's protocol only if the app adds that layer itself, or with our own QUIC code in the
app. *(Corrected 2026-12-23: this said "about a fifth to half a second", "out of the 1.6 to 2.7 seconds", "most of that
wait is the phone switching networks", and that Apple's networking "does not speak our viewer's protocol".)* Two things are not known and would decide it: how many readers use Apple devices (the visit reports' browser and
system fields can count it, minding that an iPad's Safari calls itself a Mac), and whether an iPhone behaves as these
Macs did. Nothing here ran on an iPhone or an iPad.

*Added 2026-12-24 (§6).* We looked for an official sentence from Apple, from the WebKit project or from Chrome's team
saying whether Safari keeps a connection when the phone changes network. We found none in what we could read: not in Safari's release notes for
the past nine months, not in WebKit's bug tracker or its commits, not in Apple's conference talks, not in the standards
groups. Apple's talks speak only of apps, and not even in one voice: in 2022 Apple said an app must switch the feature on;
in 2025 it said the networking layer handles network changes without the app doing anything. So "Safari does not carry
the connection over" remains what we read in WebKit's code and saw on two Macs; it is well supported but not something we
can quote. *(Corrected 2026-12-24: this said "There is none"; three Apple forum threads could not be read, below.)* Three
threads on Apple's developer forum, about an app's built-in web view not switching from a Wi-Fi with no Internet to cellular as
Apple's app networking does, block automated readers; one has a bare "No." to whether a setting can make it switch. They open in
a person's browser: if that "No." carries an Apple badge, it is the nearest thing to an official word on WebKit's engine (an
app's web view, not Safari itself). An Apple engineer's 2022 answer we could read says only that the web view follows the
phone's main network and cannot be pinned to one. §6 ends with a short, neutral question you can post to WebKit's bug tracker or Apple's developer forum if you
want an answer in their words.
