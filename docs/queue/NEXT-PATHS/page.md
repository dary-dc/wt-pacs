# The paths set aside, and the one question that decides each (NEXT-PATHS, 2026-12-22)

*The owner, 2026-12-22:* "explore the paths set aside for the next release now; some may be interesting, others need a
firm no." A reading, nothing run. Read at `claude/release-v0` `524e57ed0` (line documents, every subject's
`design.md` *Open*, `docs/ARCHITECTURE.md`, `docs/adr/`, the transport evidence), `claude/work-ledger` `6c82d22d8`
(queue files and status files' Results) and `claude/http3-switch-emulated` `77730d9ae`. Labels: **measured**,
**derived**, **theory**, **source** as the cited page gives them; *judgement* is this page's own ordering, not a
measurement. Rows already queued in `docs/queue-measure-2026-12-22.md` are named, not repeated.

The documents never say "next release" of a product path; the words used are *shelved*, *paused*, *parked*, *not
queued*, *Owed runs*, *Waits for the owner* and *the owner's*. Those were read.

## 1. The list, by gain over cost (*judgement*)

"Cost" is the cheapest thing that answers the deciding question; "no phone, no host" marks what a container or a CI
runner can answer. Gains are the cited page's numbers, labelled there.

| # | path | known, and from what | the one question that decides it | cheapest answer | gain if yes |
| --- | --- | --- | --- | --- | --- |
| 1 | **Frames over HTTP/3 `GET`**, beside WebTransport on the product's own server | On the lab host's real path a stock HTTP/3 server tied or beat ours on every cell, "**No cell is worse for S**" (`docs/transport/evidence/h3-fetch.md` §Verdict, **measured**): the 467 kB clip −18.8/−20.8 %, an exact frame −72 % (on a cold connection, "a choice of the test"), the 34 MB fill a near-tie. **New fact (12-22):** on the Android emulator a page's HTTP/3 `fetch` "survived 20 of 20 switches each way, its connection moved at the server each time" against a quinn server with migration on, while "The WebTransport session beside it died at every Wi-Fi drop" (`http3-switch.md` §Verdict, **measured**, behaviour only; the server a lab stand-in, `lab/http3-get`). On the release (SMALL-XFER-CAUSE, **measured**, two regions) "C1f (the 467 kB fill): S's lead no longer holds"; "The lead moved to single frames", C1x S −20.4 % and −18.8 %; "The 34 MB fill now favours W (+6 to +8 %)". By theory a move "ties a re-dial at best against this server's quinn except a half-received frame"; the lead is "the unmeasured noticing" (MIGRATING-CLIENT-DESIGN Result), and Chromium's HTTP/3 pool is told of a network change by the OS where WebTransport "notices by a failed write" (`transport/design.md` *Open*, source). Timing on loss is queued, not repeated here: HTJ2K-TRANSPORTS-RUN races "H3 (the quinn GET path, bbr)" against WT. Every earlier run adopted nothing: "a GET path is a second wire, structural, and the owner's" (`stacks.md` l. 295) | **Does a GET path on the product's own server, at its smallest, keep a reader's fill and exact ask going through a network change and tie WebTransport on a clean fill, for less code than the re-dial it spares?** | a design page with its pre-registered emulator cell (the order of events at a drop: when the GET's body resumes against when WT's re-dial starts, on the product's server, not the stand-in), nothing built: **no phone, no host** — row FRAMES-OVER-HTTP3-DESIGN below | no re-dial at a handover (today "every handover is a cold re-dial", the reader waiting "1.6–2.7 s off Wi-Fi", `transport/design.md` *Open*, **measured**, one phone); a pooled connection's first frame; the WebSocket fallback's TCP twin over HTTP/2 for free (*theory*) |
| 2 | **The first visit over HTTP/3**: the page from an HTTP/3 host with an HTTPS DNS record (`alpn=h3`), the transport not on a port of its own | "An HTTPS DNS record with `alpn=h3` makes the first visit HTTP/3 and takes one round trip off every milestone" and the transport on its own port "pays a whole lookup after the config, +1.00 round trip on the dial" (`docs/ARCHITECTURE.md` §The static plane, S40, **measured**, n = 7 at 40/80/160 ms behind a stub resolver). It was blocked: "it needs a static host that speaks HTTP/3, which today's nginx 1.24 does not". The release's page host is now nginx 1.29.8 (`deploy/Containerfile` l. 91), which speaks HTTP/3; its server block listens on TCP only (`deploy/nginx/wt-pacs.conf.template` l. 37), the transport on UDP 4433 (`deploy/compose.yml`). The transport on UDP 443 was set aside: "the port change is the release after V0's, and the host is the owner's" (UDP-PORT-REACH-FIX Result, which found published mode "needs no server or client change") | **On the release's own page host and server, how many round trips does the first visit lose today, and which of them does the smallest change (HTTP/3 on the page host, the HTTPS record, the transport on UDP 443 or on the page's own name) take back, and can nginx's HTTP/3 and the transport share UDP 443?** | the S40 rig re-pointed at the release's containers, interleaved, in one container or a CI runner: **no phone, no host** — row FIRST-VISIT-ROUND-TRIPS below | ~1 round trip on every first-visit milestone, ~1 more on the dial (**measured** on S40's rig, not on the release); on a 100 ms phone link ~0.1–0.2 s to the first picture (*derived*) |
| 3 | **On demand past the decoder's rate: the frames around the reader decoded from the device's kept copies** | "the owner, 2026-12-18: documented now, designed later"; options (a) a late frame painted when nearer, (b) passed frames let go, (c) "the frames around the reader decoded from the device's kept copies, with no network use (the owner's idea, the first candidate)"; "*Evidence:* none yet" (`docs/client/design.md` *Open*, all *theory*) | **On the product's viewer, does (c) cut each step's wait and raise the frames painted per step on a fast scroll over kept frames, against today and (a), (b), by more than the bar?** | the decision's own timed scroll, headless, arms interleaved on one machine ("a timed scroll over kept frames at several speeds"), a design per option first: **no phone, no host** — row ON-DEMAND-FROM-KEPT below | a fast scroll on the on-demand preset that shows its path instead of skipping it (size unknown: none measured) |
| 3b | **HTTP/3 and HTTP/2 fills against WebTransport, the ask during a fill** | "AD's H3-fill and H2-fill readings do not stand" (`stacks.md` §6.3, a build defect) | — | **queued**: HTJ2K-TRANSPORTS-RUN (both fetch arms "use the fill shape, resume from the first byte not received", metric J a jump during a fill) | — |
| 4 | **Continue a half-received frame by offset** after a cut | "a median of 0.10–0.55 s after the re-dial on 262 kB and 1 MB frames at 10 Mbit/s or 80 ms, under 0.1 s at 50 Mbit/s and 40 ms, ~10 ms on 30 kB" (`transport/evidence/fill-cut-cost.md`, **measured**, relay, a derived counterfactual), "over the 100 ms bar, so open for a design"; but "the client first needs about 3 seconds to notice the drop, which dwarfs this saving" | is the saving still over the bar once the drop is noticed sooner, and does path 1 give it free (an HTTP `Range` resumes by offset)? CANDIDATE-DISCOVERY's F: "asking for just the rest of a half-downloaded picture gives what migration gives, in any client" (PR 596, *theory*) | **wait for path 1's design**: if a GET path is built, a `Range` from the received length is the resume; else a wire design | 0.1–0.55 s per cut, large frames on slow or far links only |
| 5 | **The video element** for an ultrasound clip | "**State: shelved 2026-12-15 by the owner.** … It returns only through the theory analysis of the next approaches" (`docs/design/us-element-play.md`); headless bench: "By the rule the baseline O stays" (US-ELEMENT-BENCH Result) | can the page control what the element keeps enough to serve a cine and a scrolled stack? | **queued**: ELEMENT-BUFFER-CONTROL (its end: "whether that alone discards the element") | 31–38 % less CPU playing, 40–180 MB less memory (US-ELEMENT-BENCH, **measured**, headless) |
| 6 | **WebSocket after a failed dial, then after a stalled session** (in place of the race) | `websocket-fallback.md` (design, PR 622): "a UDP-swallowing network gives 4 s blank then a failed page"; recommends B then C | — | **queued**: WEBSOCKET-FALLBACK, WEBSOCKET-CLOSE-LAG | the 3–5 % of networks that impair UDP (by report) see a page |
| 7 | **A WebSocket from the start on a fast clean link** | `fast-link.md` (theory): at 1 Gbit/s and ≤ 40 ms "H2/WS fill ×0.57–1.00 of WT's" | — | **queued**: FAST-LINK-RUN, then TRANSPORT-BY-LINK | up to ~40 % on a fast hospital LAN (*theory*) |
| 8 | **One downloader** (the exact frame on the view's session) | EXACT-PATH-OPTIONS: C "x0.15-0.49 of A's" during a download (**derived**); "A kept for the next release" (`docs/lines/client.md`) | — | **queued**: ONE-DOWNLOADER, EXACT-PAUSES-FILL | 0.1 s near, 0.5–5 s far or loaded (*derived*) |
| 9 | **Short transfers: quinn's pacer and the 12 000 B start (T2)** | "quinn's pacer is all of it: unpaced, W tied it (−0.5 %)"; `bbr`'s 240 kB start beat the warm nginx by 39 % (`short-transfers-against-http3.md`, **measured**, namespace rig) | — | **queued**: SHORT-TRANSFER-GAP-FIX; the setting is the owner's | 5–39 % on a 467 kB clip (rig) |
| 10 | **Disk reading at scale** (`io_uring`, four reads at once, G1/G2) | `docs/adr/disk-access.md` *Proposed*: "Theory: nothing built or timed" | — | **queued**: DISK-READERS-PLAN, DISK-FILLS-FIRST | server cost at many sessions |
| 11 | **dav1d fetched only where WebCodecs refuses** | `dav1d-fetched-on-need.md`: "form (c) meets rules (1), (2)"; rule (3) open; not built | — | **queued**: DAV1D-ON-NEED | a smaller page where WebCodecs decodes |
| 12 | **Hardware AV1 decode; the 8-bit depth cut** | depth cut "1.14–1.86 times today's bytes" and "a checked hardware path on desktop Chromium only" (`docs/lines/codecs.md`, **measured**); PR 490 draft; "No shipped browser route serves the checked 10-bit view" | is an 8-bit view acceptable, and is the hardware frame exact on a desktop GPU? | the owner's yes first; then a GPU desktop (not a container) | decode on battery and slow phones, at 1.14–1.86× the bytes |
| 13 | **A native client; an app shell (Tauri 2 with a loopback relay)** | native: "Work state: paused" (the owner, 2026-11-15); app shell: "Recommendation, provisional on the trial" (`docs/native/evidence/app-shell-options.md`), the relayed fill ties within 2 % (container, **measured**) | does a native stack's move beat path 1's browser move on a phone? | a phone; **after path 1** (if a browser's HTTP/3 fetch moves, the app's main reason weakens, *judgement*) | migration and the OS's network events |
| 13b | **Other ways through a handover: iOS WebSocket over Multipath TCP (G), a WebRTC data channel with ICE restart (H), a roaming tunnel (I), frames held ahead k ≥ 4 (E)** | CANDIDATE-DISCOVERY: survivors "no hard constraint against them" (sources, 12-21); E is KEEP-AHEAD-DEPTH's | does any keep a reader's picture through a switch where path 1 cannot (iOS, Safari)? | a phone (G, H, I); E queued | Safari and iOS readers, which path 1 does not reach ("HTTP/3 migration outside Chromium on Android" eliminated, MIGRATING-CLIENT-DESIGN) |
| 13c | **The default congestion controller; the 38 400 B start; a BBR start between the two** | "Verdict by the rule: worth a host or phone run. Nothing adopted" (BBR-CUBIC-RANDOM); "(12 000 B default, 38 400 B opt-in)", on the lab host's real path "the first picture 8-10 % sooner and loading 7-11 % sooner" (HOST-IW-REAL-FIX, **measured**); "a start between the two" (**theory**, not queued, BBR-START) | which controller and start win on a real Wi-Fi and cellular link? | a phone on a real link, or the lab host; the owner's call | the fill under real loss |
| 13d | **Access per series** (a signed, expiring link) | "access per series (ACCESS-OPTIONS option C, theory first)" after the release (`docs/lines/coordination.md`); the owner's choices listed in ACCESS-OPTIONS-FIX | which of C, B, A, and which signature? | the owner's answers, then a design; no phone, no host | a series only its reader can fetch (safety, not speed) |
| 14 | **Cut frames' prefix-then-rest; AV1 or HTJ2K tiles** | prefix: "The wire piece, unbuilt … neither quinn nor wtransport carries yet" (`resolution-fitting` §6, `RESET_STREAM_AT`); tiles "not ready by R1's rule" (`docs/lines/proposals.md`) | — | **firm no for the next release**: blocked upstream (prefix) or failed its own rule (tiles); reopen on a new fact only | — |
| 15 | **Studio-range 8-bit view; AV1 served by link or by client; the Cornerstone3D seam** | each paused or the owner's (`client/design.md` *Open*; `docs/av1/README.md` *Open questions*; `docs/lines/viewer.md` "paused by the owner on 2026-10-30") | — | **not for the next release** without the owner reopening them; each needs a phone | — |

## 2. Refuted or withdrawn: not revived here

One line each, with the refutation; none returns without a new fact.

* **HTTP/3 migration through nginx**: "nginx did not move a Chromium connection once" — Chromium's client issues no
  connection ID nginx can use (`h3-fetch.md` §dry run 2026-12-21, **measured** and **source**). *Not* a refutation of
  path 1: the 12-22 emulator run moved every switch on a quinn server (above). Path 1 is listed again on that new fact.
* **0-RTT for a browser's re-dial**: "0-RTT cannot shorten the cold re-dial (no session cache in Chromium's client …)"
  (`transport/design.md` *Open*); Chrome "never offers a PSK on a WebTransport dial: none of 216 dials" (`ARCHITECTURE.md`).
* **Careful Resume (a remembered window)**: "not recommended … the push at open recovers the same slow start with no
  saved state" (`ARCHITECTURE.md`, **measured**).
* **The emulator as the phone for the event-order study**: "The pilot **fails at check 3**" (`emulator-network-switch.md`).
* **Keeping late arrivals**: "Shelved 2026-12-11 (KEEP-ARRIVALS-SHELVE …)" (`cache-plan.md`), not adopted.
* **A 32-packet window under Cubic or BBR (P4, R4)**: "withdrawn: a tie under loss"; "R4 … withdrawn" (`docs/lines/proposals.md`).
* **`recycleAtBytes: 16 MiB` against Safari's stall**: "would not have prevented any stall seen here" (`safari-session.md`).
* **The struck HTTP/3 "warmer start" explanation**: "the struck explanation was wrong" (`h3-fetch.md`, corrected 2026-12-10).
* **The element's faster first frame**: "No element arm is better on any first frame. \"E is the fastest first frame on a slow link\" is withdrawn" (US-ELEMENT-BENCH-FIX); for DBT "a 10-bit view drawn by the engine keeps 256 of 1 024 levels" (`claude/work-ledger:docs/lines/codecs.md`).
* **Bounded BBR, a rate cap; a BBR start from nominal bandwidth**: "collapsed on ±20 ms jitter" (BBR-COST-FIX); "floods LOSS and JIT again" (BBR-START).
* **MPTCP on Android; WebTransport migration in any browser; Electron on phones**: "Eliminated on sources" (CANDIDATE-DISCOVERY, MIGRATING-CLIENT-DESIGN).
* **QUIC datagrams, Media over QUIC** for exact frames: "QUIC datagrams are unreliable by definition … Media over QUIC is a protocol on top of WebTransport, so its wire is ours" (TRANSFER-ARMS-PLAN).
* **The colour AV1 view as written**: "not worth building as written" (COLOUR-VIEW-MEASURE).
* **`O_DIRECT`; per-core endpoints**: "rejected … stays closed" (`docs/adr/disk-access.md`); "parked (they drop rebinds)"
  (`transport/design.md` *Decided*).

## 3. The three rows appended (no phone, no lab host)

1–3 above are the first three that need neither and are not already queued: FRAMES-OVER-HTTP3-DESIGN,
FIRST-VISIT-ROUND-TRIPS, ON-DEMAND-FROM-KEPT, each with its review, in `docs/queue-measure-2026-12-22.md`. 3b and
5–11 are queued already; 4 waits on path 1; 12–15 need a phone, a GPU or the owner first. Sources of the ledger rows
named above are their status files' Results on `claude/work-ledger` (`docs/queue/<ROW>.md`).

## 4. Fixtures and limits

A reading of documents at the three commits above; nothing measured here. Every number is its page's, on its fixtures:
the lab host's real path from one CI region (path 1), one Android emulator on one CI runner with a lab stand-in server
(path 1's survival; behaviour only, no time), S40's stub-resolver rig in a container (path 2), the userspace relay
(paths 3b, 4), headless Chromium on one container (paths 3, 5); one phone on one home link for the handover wait. The
gains in §1 are not additive and none is a reader's wait on a phone. The ordering is *judgement*.

## 5. For the owner, in plain words

Of everything put aside, one path stands out because of a fact found today: when a phone leaves Wi-Fi, an ordinary
HTTP/3 download in the browser keeps going (the browser moves the connection and our kind of server accepts it),
while our WebTransport session dies and the reader waits 1.6–2.7 s for a new one. HTTP/3 downloads were also never
slower than ours on the lab path and faster on small things. The catch is that it means a second way of sending
frames, which you have so far kept out. So the first new row is a design, not a build: the smallest HTTP/3 download
path on our own server, what it costs in code, and the tests (on CI, not your phone) that would say yes or no. The
second is cheap and nearly free to adopt: the page host now runs a web server that can speak HTTP/3, and an older
measurement showed that doing so, with a DNS record, saves one round trip on every step of a first visit; the row
checks that on the release itself. The third is your own idea for fast scrolling on the on-demand setting, decoding the frames around the reader from what the device already keeps; nobody has timed it yet, and a headless timed scroll can. The video element,
the WebSocket fallback, one downloader and the disk are already queued; tiles, prefix-then-rest, 0-RTT, a remembered
window and keeping late arrivals stay "no" unless something new turns up.
