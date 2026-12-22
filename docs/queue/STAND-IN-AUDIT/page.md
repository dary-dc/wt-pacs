# Which decisions rest on a stand-in

*STAND-IN-AUDIT, 2026-12-22. The owner's rule (`docs/queue-measure-2026-12-22.md` §Rules of this file): "A claim about
what a reader sees is measured on the product's viewer; one about the product's transport, on its client and server. A
stand-in is for isolating a cause: its page says what it lacks, and its number is never given as the reader's wait."
Nothing was run here; every verdict below is **theory** or **derived** from what was read.*

## What was read

* `docs/defaults.md`, `docs/transport/design.md`, `docs/client/design.md`, at `claude/release-v0` `aa8e4958e`.
* The last three queues: `docs/queue-measure-2026-12-22.md` (rows, briefs), and the Results in the status files
  `docs/queue/<row>.md` of SHORT-TRANSFER-GAP-FIX, RELAY-HOP-COST-FIX, EMULATOR-PILOT-FIX, PORT-CHANGE-IPV6,
  ROOTLESS-PUBLISH-DROPS, NATIVE-SWITCH-EMULATED-FIX and HTJ2K-TRANSPORTS-RUN-FIX;
  `docs/queue-network-change-2026-12-20.md` (rows), `docs/queue-release-fixes-2026-12-18.md` (head only: no measurement).
* Where a case needed it: `docs/adr/stream-shape.md` §Adopted and `docs/transport/transport-conclusions.md` §1 at the
  release; `server/src/transport/tuning.rs` at the release; `docs/transport/evidence/exact-frames-under-loss.md` at
  `claude/htj2k-transports`; `short-transfers-against-http3.md` at `claude/short-transfer-gap`; `relayed-page-cost.md` at
  `claude/relay-hop-cost`; `docs/client/evidence/ask-model.md` §15; `docs/queue/PHONE-SITTING-PLAN/page.md`; the phone
  decode protocol at `claude/phone-decode-memory`; `docs/decode/README.md` §WebCodecs without a flush at the release.

**The ranking** (*corrected 2026-12-22*: the order given first put two open decisions above shipped defaults, against
this rule). First what ships as a default, then open decisions. Within each, by how far the stand-in's gap can turn the
verdict: a real reading already against it, then **yes**, then **can** or **in part**, then **unlikely** (theory), since a
reading outranks a prediction. Ties go to the cheaper real run: a reading of runs planned for something else, then a
planned step of its own, then a new run off the phone, then the phone by its data. *Cheapest run* names the smallest
real reading, its data cost **derived** from the sitting plan's own figures (`dbts_a1` fill about 41 MB, its step 2; a viewer open about 50 MB,
4.2–4.5 GB over 88 opens, its step 4).

## The ranked list

| # | decision | stand-in | can its gap turn the verdict (theory) | cheapest real run |
| --- | --- | --- | --- | --- |
| | **Shipped defaults** | | | |
| 1 | `bbr` the default controller (shipped 2026-12-11) | five relay forms, i.i.d. loss, a tail-drop FIFO | **yes, a real reading against**: the one real link pointed the other way | `bbr` against `cubic-restart` on the phone, about 1.6 GB (0.8 GB of it mobile data) |
| 2 | `nearby`'s K = 0, the default preset (KEEP-AHEAD-DEPTH re-asks it); what a reader waits across a switch | a silence cut at the relay (the address kept); the switch timed on the lab page | **yes**: a real switch ends the session | a switch by address in namespaces on a runner, then the viewer in the first short sitting: no phone data of its own |
| 3 | the start of a transfer: pacing on; the initial window and round trip (T2) | a lab page's GET on a relay with no loss | **yes** for "pacing off"; T2's window is moot under `bbr` (finding F1), its round trip is not | the viewer's first picture on the phone, pacing on and off, about 10 MB |
| 4 | `decoders` = min(3, cores) | 2- and 4-core cloud hosts, software decode | **can**: the phone's fill is decode-bound | three decoder counts over the phone's kept frames: no data |
| 5 | the memory window's keep-ahead order (decided 2026-12-18) | the release viewer, but one relay LTE form and software decode | **unlikely**: it reorders the same frames | the sitting's viewer cells, as run: none of its own |
| 6 | `optimizeForLatency` on | desktop headless Chromium's software dav1d | **unlikely**: the same software path on the phone | two settings over the phone's kept frames: no data |
| | **Open decisions** | | | |
| 7 | SENT-BYTES's cause; JUMP-WAIT's gap; FAST-LINK's floors | the relay's 100 ms tail-drop queue; the downloader under a lab page, not the viewer | **yes** for the excess bytes; **in part** for the jump | the server's own counters in the sitting's viewer cells: no extra data |
| 8 | the WebSocket's place (WEBSOCKET-FALLBACK-DESIGN, T6) | GitHub's datacenters reaching the lab host; a 2016 rate | **yes**: the rate decides, and no target network was tried | the visit report counting each dial's outcome; one try on a hospital network |
| 9 | the port-only change keeps the window (PR 589) | a quinn client on loopback for Chromium behind a carrier NAT | **unlikely** | the server's migration count in the sitting's cellular cells, read |
| 10 | the app shell's loopback relay (candidate A) | a desktop CPU for the phone's | **unlikely** below about 200 Mbit/s | the sitting's step 7, already planned |

### 1. `bbr` the default controller

*Rests on:* `stream-shape.md` §Adopted: "under `bbr` the pair costs in none of 30 readings on the five relay forms and helps
in 18". *Lacks:* the cause of the loss. The relay drops at random, each way, or at a shallow tail-drop FIFO; a radio
link mixes both, with deep buffers, ACK aggregation and cross traffic. *Theory:* `transport-conclusions.md` §1:
"**Congestive** (queue overflow is the only loss) — Cubic wins … BBR also drops 30–100× more packets at the
bottleneck"; "**Exogenous** (1 % radio loss, queue never drops) — BBR wins". So the stand-in chose by the one property
it fixes. The only real link said the other: "on the phone's Wi-Fi the loss was congestive and `cubic-restart` faster
in 9 of 10 pairs, both failures under `bbr`" (`transport/design.md` §Open, measured, one phone, one evening, before
ranked streams). §Adopted itself names what was not re-measured: "What `cubic-restart` was chosen for is not
re-measured under `bbr` … Neither cell is in the relay's five forms." *Cheapest real run:* T1's protocol cut to its
core: on the lab host's swap port, `bbr` against `cubic-restart` interleaved, 10 pairs of `dbts_a1` fills with a jump
on home Wi-Fi and 10 on cellular (about 40 × 41 MB, 1.6 GB in all, the 20 cellular fills' 0.8 GB of it mobile data, derived), the server logging lost and sent bytes and the
round-trip samples before each loss.

### 2. A silence at the relay is not a switch

*Rests on:* K = 0 ships as `nearby`'s, the default preset (`defaults.md` `?preset`), and KEEP-AHEAD-DEPTH's brief: "a silence of 1.7 and 3 s (the phone's, cut at the relay)"; the sitting's steps 1
and 2 time the switch on `lab/session-survival` with the lab's switch arms. *Lacks:* the address change. A cut at the
relay keeps the four-tuple and the session survives as a pause; on the phone Wi-Fi lost ends the session, since
"Chromium's WebTransport client does not migrate" (`transport/design.md` §Open, source read). *Theory:* on a real switch
the downloader re-dials (`redialMs` 1 000 ms, `tries` 5, `dialMs` 5 000 ms, `defaults.md`) and what was in flight is
lost and asked again; frames kept ahead (K > 0) hide the silence only if they landed before it, and those in flight
are paid twice. The verdict on K can turn. *Cheapest real run:* the silence as an address change in network
namespaces on a runner (NATIVE-SWITCH-EMULATED's rig does it), viewer against viewer; then PHONE-SHORT-SITTING's first
sitting, which already puts the product's viewer across Wi-Fi lost and back.

### 3. The start of a transfer: pacing and the initial window

*Rests on:* SHORT-TRANSFER-GAP: "our server is about 5 % (40 ms) slower on half a megabyte, and all of it is our even
pacing"; client `lab/short-transfer-gap/run.mjs`, a relay of 120 ms and 50 Mbit/s "no loss (relay: 0 lost, 0
overflowed)", one lossy-sourced ultrasound series. T2: "the right number is the target's round trip, which this rig
cannot stand in for" (`defaults.md`, `--initial-rtt-ms`), still the rig's. *Lacks:* a queue that drops a burst; the viewer's open path
(the opening ask, the dial before the metadata). *Theory:* pacing costs on a link that never drops and pays where
bursts meet a shallow queue, so a link with no loss shows only its cost: "turn pacing off" can turn. **Finding F1**
(*derived*, `tuning.rs` read): the initial window is set only when `--initial-window-bytes` is given, and the default
controller is `bbr`, whose first round trip "may carry quinn's BBR initial window, 240 000 bytes" (`stream-shape.md`
§Adopted). `defaults.md`'s row "quinn's 12 000" and `transport-conclusions.md` §9 item 3 ("the default is quinn's 12 000") hold
only under the Cubic controllers, and T2's 12 000 against 38 400 is moot under the shipped default; its other half,
`--initial-rtt-ms`, is not. *Cheapest real run:* the deployed viewer's first picture on the phone on cellular,
pacing on and off on the swap port, 10 pairs of a small series (about 10 MB, derived).

### 4. `decoders` on a phone

*Rests on:* "a third in 7 of 7 on four cores and in 2 and 1 of 7 on two"; "The default is measured at two and four
cores only." No phone (`defaults.md`). *Lacks:* a phone's unequal cores, its heat and its memory bandwidth. *Theory:*
the phone's view fill is decode-bound, "its three decoders busy 83 % of the fill" (`client/design.md` §Open), so the
count is the lever there, and it was never varied: the phone decode protocol reads min(3, cores) as given. *Cheapest
real run:* after one load, reloads over the kept coded frames (the cache is on by default) at 2, 3 and 4 decoders:
decode only, no mobile data.

### 5. The keep-ahead order

*Rests on:* `ask-model.md` §15: the release viewer, "One tomosynthesis dataset … one emulated link (LTE without its
blackouts)", software decode. The viewer is the real one; the link and the decode stand in. *Theory:* the change reorders
which frames are asked and kept, not how many bytes cross, so neither a radio nor a phone's decode should turn "a tie
or better on every leg". *Cheapest real run:* none owed beyond the sitting's viewer cells as planned.

### 6. `optimizeForLatency` on a phone

*Rests on:* `defaults.md`: `optimizeForLatency` on, "7–28 % faster a frame", measured as WCLAT on "headless Chromium
141" (`decode/README.md` §WebCodecs without a flush), a desktop host. *Lacks:* a phone's decoder and cores. *Theory:*
the option decides when the decoder gives a frame back ("each unit gives its frame before the next is sent"), not how
fast it decodes, and the phone's view takes the same software path (`hardwareAcceleration` `prefer-software`,
`defaults.md`), so the verdict should hold. *Cheapest real run:* reloads over the kept coded frames on the phone, the
option on and off: decode only, no mobile data.

### 7. The relay's queue and the lab page's jump

*Rests on:* `exact-frames-under-loss.md` (PR 603): the relay `link_impair.py --tun`, "a tail-drop queue `--queue-ms
100`", loss each way; the WT arm "the release's downloader, `ts/session.ts`" under a lab page that fills frames 0–15
and, "when frame 4's last byte lands, the page asks for frame 40". SENT-BYTES's "2.0 packets for each one that
crosses" at `c150` comes from that queue (HTJ2K-TRANSPORTS-RUN-FIX: "at 150 ms 98-100 % of QUIC visits overflow > 5 000
packets"). JUMP-WAIT's brief: the jump "shows in 1.8 to
3.9 s on our client", measured on that harness, and its plan proposes a product change from it. *Lacks:* a real bottleneck's buffer and
its queue discipline; the viewer's want (the memory window, a jump "asked around the new frame at once",
`client/design.md` §Decided, the cache). *Theory:* the overflow is BBRv1 probing into a shallow FIFO (`stream-shape.md`:
"`bbr` overflows a shallow lossy queue"); behind a deeper buffer it would shrink, so SENT-BYTES's question (b), the
sender's or the relay's, is exactly what the stand-in cannot answer. JUMP-WAIT's lead (frames left in flight after a
jump) lives in the downloader, which the viewer shares, so the cause transfers; its size does not, since the viewer
asks differently. *Cheapest real run:* the telemetry build's sent and lost counters read during the sitting's viewer
cell J (no extra data); JUMP-WAIT's arms on the release viewer (`lab/window-v0/jump.mjs` drives it) rather than the
harness, and its number given as the harness's, not the reader's.

### 8. Who reaches us over UDP

*Rests on:* "3–5 % of networks impair UDP (**source**, 2016)" and, from off the host, GitHub-hosted runners only
(`transport/design.md` T6, Gaps: "reached so far only from GitHub's datacenters"). *Lacks:* the networks the product
is for (hospital and enterprise Wi-Fi, carriers), any of them. *Theory:* the choice between a fixed rule, a fallback
after a failed dial and the race turns on that rate and on a swallowed dial's 4 s; a datacenter passes UDP by
construction. *Cheapest real run:* the visit report counting each dial's outcome and carrier where a user said yes (no
lab run); and one try of the deployed viewer from one hospital network, which a reading by hand settles.

### 9. The window kept on a port-only change

*Rests on:* PORT-CHANGE-IPV6: a quinn client on a runner's loopback; "phones on IPv4 keep their speed when the carrier
changes their port". *Lacks:* Chromium as the client; a carrier NAT that rebinds. *Theory:* the window kept is the
server's choice once the path validates, and any RFC 9000 client answers a path challenge, so the client's identity
should not turn it; whether carriers rebind mid-session at all is open (`transport-conclusions.md` §9 item 3).
*Cheapest real run:* the server's migration count in the sitting's cellular cells, read, not run for.

### 10. The app shell's relay

*Rests on:* RELAY-HOP-COST, "no measurable cost on a desktop", its own limits naming "a phone's CPU". *Theory:* the
page derives the hop "binding only above about 1.1 Gbit/s" on a desktop core; a phone core a few times slower
(assumed, unsourced here) still binds above the median LTE and home Wi-Fi rates. The verdict likely holds below
5G mmWave and fast Wi-Fi. *Cheapest real run:* the sitting's step 7, the local links timed, already planned, about no
data.

## Already said by their own pages, not ranked

The emulator for a switch (EMULATOR-PILOT: "it cannot stand in for the phone on what happens at a network switch";
EMULATOR-DATA-OFF running); the iOS simulator (behaviour only, quoted from Apple); Safari on macOS runners (no iPhone
claim); rootless publish on a runner ("a rig placement, not shown for a deploy"); the native switch client in
namespaces ("no time is a phone's"; the sitting's step 3 runs it on the phone); the native pack, the copy out of the
decoder (`client/design.md` §Decided 2026-12-05, "decided on a cloud host"; §Open names the phone's cell; theory: fewer
passes over memory, unlikely to turn).

## Findings beside the list

* **F1** (case 3): the initial window's default row, `transport-conclusions.md` §9 item 3 and T2 read as if the
  controller were Cubic.
* **F2**: `transport/design.md` §Decided's first row still reads "`cubic-restart` … the default controller"; the code and
  `transport-conclusions.md` (corrected 2026-12-11) say `bbr`. `client/design.md` §Decided's 2026-11-11 row says the
  same as the old one. A design page owes the correction in place.

## Limits

Read, not run: every verdict is theory or derived; the sources are the repository's own pages at the commits named,
and their fixtures are theirs (cloud hosts without a GPU, headless Chromium, a userspace relay or netem, one phone on
one home link, one evening). Data costs are derived from the sitting plan's figures. Decisions owned by documents not
read here (the ingest's, `docs/av1/`) are not audited: the brief named the three design pages and three queues.

## For the owner, in plain words

The list puts what already ships first, then what is still being decided. The most important thing the release rests
on a test rig for is the server's choice of how fast to push data: the rig loses packets at random, which suits the
chosen method, while the one test on your real Wi-Fi favoured the other method in 9 of 10 tries. A short phone test of
the two methods side by side, about 1.6 GB of data (half of it mobile), would settle it. Second, the viewer's default of
fetching no frames ahead was judged against a "pause" in the rig that a real Wi-Fi switch is not: on a phone the
connection ends. Third, the server's even pacing at the start of a transfer was measured only on a link that never
drops packets, which can show its cost but not what it saves; ten pairs of first pictures on the phone, about 10 MB,
would show both. Two pages also still say the old method is the default.
