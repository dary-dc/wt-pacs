# The next simplifications, by design

*2026-12-24. This page was read from the code at `claude/release-gather-5` `a4172890d`. Nothing on it is built. Labels:
**read** means taken from the code with `git grep` over the whole repository (`lab/` included), **derived** means
worked out from the read, and **theory** means not measured. Nothing on this page was run. The surface census
([`../surface-census.md`](../surface-census.md), PR 677) and the names proposal
([`../client/evidence/transport-and-decode-names.md`](../client/evidence/transport-and-decode-names.md), PR 688) were
read only after §1–§2 were written. §4 says how far they agree.*

**Decides:** which parts of the product go next, by design rather than by patches. There are three possible outcomes:

* a candidate is accepted: it becomes a build with its own review;
* it already has an owner decision or another piece of work: it is named here and not repeated;
* it has no case: it stays, and the reason is given.

**The ranking:** first by how many parts a deployed product stops running, then by lines removed, then by risk.

## 1. Each program in one line (read)

Each entry says what the program is for, then what would break without it.

| program | what it is for | without it |
| --- | --- | --- |
| `series-server` (`server/`) | serves an `.sbnd` file's frames over WebTransport, or over a WebSocket with `--websocket`; one series (`--series`) or a tree of them (`--root`) | nothing is served |
| `series-probe` | the compose healthcheck: a TLS handshake under its own ALPN | the healthcheck |
| `server-telemetry` | per-session taps and reports; built under the `telemetry` feature in the development image only | the lab's server rows |
| `common/fod`, `frame-envelope`, `series-bundle` | the frame message, the envelope carrying it, and the bundle format | the server, the clients and the ingest |
| `common/from-disk`, `study-db` | the receiver's disk tree and SQLite store | `pacs-receiver`, `pacs-verify` |
| `carrier`, `carrier/sender` | the PCS's resumable HTTPS upload, and the PCS-side packer | the hospital route (run by hand, not in any image) |
| `pacs-receiver` | checks a package and stores it | the hospital route (library tests only; no service runs it) |
| `from-parser`, `from_dicom.py` → `pack-series` | the two ingests that make the `.sbnd` files served today | every series |
| `check-fastpath`, `pacs-verify` | the disk probe, and the scrub of what is kept at rest | nothing deployed (lab only, and the receiver's tests) |
| page (`viewer/`, `view/`) | keys, gestures and the status line on the main thread; controller, store and painter on the view worker | everything the reader sees |
| downloader worker (`transport/`) | records, the want, asks, the cache, and one session (TS WebTransport, WASM WebTransport, or WebSocket) | frames |
| decoder workers (`decode/`) | HTJ2K (OpenJPH WASM), AV1 (WebCodecs, or dav1d after a refusal), and an XXH3 check | pixels |
| `deploy/` | two images, the compose files, the nginx entrypoint, host setup and certificate renewal, the deploy agent | the hosted product |

## 2. What the read found (read, with sources)

**Parts for a need no longer there**

* The compose `exact` service and its `pair` profile run a second `series-server` on port 4434 for a pair's exact
  series (`deploy/compose.yml:36-60`). `host-setup.sh:87` always writes `EVERY_SERIES=1`, and under that setting one
  `--root` server already serves a pair's view and its exact series. The deploy guide says so itself: "neither
  `--profile pair` nor `EXACT_SERIES` is needed" (`deploy/README.md:403`). Only `lab/host/deploy.sh:16-40` starts the
  service.
* The `ws_user_timeout_ms=` banner line and the `getsockopt` call behind it (`banner.rs:19`, `websocket.rs:96-99`,
  `server.rs:115`). Nothing parses the line. The two tests named in `WIRE.md:432` read the socket option directly.

**Two mechanisms doing one job**

* **The receipt.** The carrier reads `<root>/status/<name>` and expects `committed`, `refused retry` or `refused final`
  (`carrier/src/handoff.rs:15-42,68`). The receiver writes `<incoming>/status/<name>` with `stored`, `refused` or
  `quarantined` (`ingest/receiver/src/lib.rs:18-31,162`). The two programs differ on both the file and the words.
  Only tests call the carrier's `write_verdict`. `write_durably` is written twice (`handoff.rs`,
  `receiver/src/disk.rs`).
* **The TLS files are read twice** when `--websocket` is on: `Identity::load_pemfiles` (`server.rs:87`), then
  `tls_acceptor` parses the same PEM files again (`websocket.rs:102-115`). The "IPv6, else IPv4" bind fallback is also
  written twice (`server.rs` `build_endpoint`, `websocket.rs:86-89`).

**Settings no deployment sets.** The deploy passes only `--websocket`, `--bind`, `--port`, `--series` or `--root`, and
the certificate pair (`compose.yml:21`, `compose.host.yml`, `server-start.sh:28,35`). Every other server flag, every
`WTPACS_*` variable, and `VIEWS`, `MEMLOCK`, `NOFILE` and `SERVER_CPUS` are set only by the lab, a test, or nobody.
[`../paths-inventory.md`](../paths-inventory.md) already holds each one with its decision.

**Messages and records nobody in the product reads**

* **Per-frame stamps.** Each arriving frame builds a `session.stats()` object for `stamps.mediaReads`
  (`downloader.js:322`). The `boot` stamps are spread over about 25 places in `downloader.js`, `view-worker.js` and
  `viewer.js`. Their only readers are `controller.js` `ledger` (a lab call on `View`) and `lab/viewer/*`.
* **The cine's log.** `Cine.log` keeps one object per painted frame for as long as the cine plays (`clock.js:9,34`).
  It is never trimmed. Only `view.cine()` reads it, and only `lab/viewer/levers.js:89` calls that.

## 3. Ranked, with the five best designed

The table ranks every candidate. A row that names an owner decision or other work already open is only cited; the five
numbered rows are designed below.

| rank | candidate | parts a deployed product stops running | lines (derived) | risk | status |
| --- | --- | --- | --- | --- | --- |
| — | the exact series' downloader dialled at load (`viewer.js:116,364-382`) | a downloader, a decoder and a session per paired visit | few | medium | *one downloader* work, PRs 761 and 771: not repeated |
| 1 | per-frame lab stamps out of the product | one `stats()` object per frame; about 25 stamp sites | ~50 | low | new |
| 2 | the cine's log kept only when the lab asks for it | one object per painted frame, never freed during a cine | ~5 | low | new; a fix row is appended (§6) |
| 3 | one server for a pair: the `exact` service and `pair` profile move to a lab overlay | a container, port 4434 (UDP and TCP), a volume, two nginx locations, the entrypoint's checks (only when the profile is up) | ~80 | medium | new; also removes census defect D1 |
| 4 | one receipt between the carrier and the receiver | none deployed (the route is not run) | ~60 merged | medium | the defect is new; the words are an owner decision that is already waiting (`docs/lines/metadata.md` item 3, "reply file and words") |
| 5 | the server reads its TLS files once, binds once, and drops the unread banner line | one PEM parse and one syscall at start | ~30 | low | new |
| — | `cubic-restart`, `bbr-bound` (~600 lines) | none (never set) | 600 | low | waits for the phone run (item 6 of the complexity summary on `claude/work-ledger`) |
| — | `--raw-quic`; the WASM client (~900 lines) | none at default | 80; 900 | medium | **decided, keep** (paths-inventory S4; C1, the owner on 2026-12-11) |
| — | `startOnNeed`, `readMin`, `pixels: "shared"` | per-arrival checks | ~150 | medium | the owner's open trade-offs (paths-inventory C9, C10) |
| — | `tick`, `valueAt`, the lab calls on `View` | none | ~35 | low | `design/api-v0.md` D2, waiting for the owner's V1 or V2 |
| — | `build-arm64.sh`, `Containerfile.prebuilt`, `pgo_build.sh`, the `-stats` tag | one registry manifest per commit | ~200 | low | `design/deploy-from-zero.md` |
| — | `noise-ingest`, `http3-get` and `check-fastpath` in the root workspace | none (four image layers at build) | ~15 | low | items 3 and 12 of the same summary cover them in part |
| — | the list page warming dav1d (`list.js:75`) | 634 KB per list visit that names an AV1 series | 3 | — | **kept**: it was added on purpose on review (PR 649) |

### 1. Per-frame lab stamps out of the product

*Design.*
* The downloader stops calling `session.stats()` per frame. `mediaReads` moves into the downloader's existing
  `telemetry` reply, which the lab already asks for. That is where census P5 moves the `resumed` and `recycled` stamps.
* The `boot` stamps go the same way: one `boot` record in that same reply, filled at the same moments. Frames stop
  carrying it.
* The lab's `ledger` reads both through the one door that `api-v0.md` D2 picks.
* Nothing new is switched: the reply exists and the lab asks for it already.

*Test.* `downloader.test.mjs`: a product start posts frames that carry no `stamps.mediaReads`, and a fake session's
`stats()` is called no more often than once per ask. Mutation check: putting line 322 back must fail the test.

*Cost to a reader.* None (read: no product code reads either field). The lab's start summary reads one reply instead
of the frames.

### 2. The cine's log only when the lab asks for it

*Design.*
* `Cine` takes `log` as an option, `null` by default. `tick` pushes only when `log` is an array.
* `view-worker.js` passes an array only when the lab's cine call was asked for at `play`. This is the lab door that
  `api-v0.md` D2 chooses; until D2 is settled, it is the existing `cine` intent.
* Nothing else changes.

*Derived, not measured.* An hour of cine at 30 fps holds 108 000 entries. At about 60–100 bytes each in V8 (theory),
that is about 6–11 MB of the view worker's heap, which the reader never uses.

*Test.* `clock.test.mjs`: 1 000 ticks with no log leave nothing held, and with a log they leave 1 000 entries.
Mutation check: pushing unconditionally fails the first assertion.

*Cost to a reader.* None.

### 3. One server for a pair

*Design.*
* `compose.yml` loses `exact`, `exact-transport`, the `EXACT_*` variables, and the `pair` profile (lines 36-60, 68-69,
  75, 90).
* nginx loses the `EXACT_SERIES` check (`entrypoint.sh:8-14`) and the exact series' two locations
  (`wt-pacs.conf.template:89-97`).
* `server-start.sh` keeps only its `--root` branch (lines 22-28). The single-series branch (lines 29-35) and the
  `EVERY_SERIES` variable go. `SERIES` still names the series that `/` opens.
* The lab host's pair route moves to `lab/host/compose.pair.yml`, modelled on `compose.stats.yml`.
* The server's `--series` flag stays: the gate and 79 lab files pass it, and paths-inventory S10 keeps it.

*Test.* `compose_test.py` asserts that the product compose file has one server service. The gate's deploy check opens
a view and its exact series, both from the 4433 server, with `?series=`. Mutation check: putting the `exact` service
back fails the first assertion.

*Cost to a reader.* None. The hosted page already takes the exact frames from the same server. Census D1 (the exact
service had no WebSocket) disappears with the service.

### 4. One receipt between the carrier and the receiver

*Design.*
* One module defines `status/<name>`: its place, its words, and the single durable write. The receiver writes it and
  the carrier only reads it.
* The mapping: `stored` becomes `committed` (the PCS deletes its copy on it). `refused` splits into `retry` and
  `final`. `quarantined` becomes `refused final` with its reason.
* The place: `<root>/status/` under the carrier's root, which is the `incoming/`'s parent.
* `write_verdict` leaves the carrier.
* What decides it: the owner's "reply file and words". Theory: the PCS acts on two outcomes, keep or resend, so the
  carrier's three words are the smallest set that tells it which.

*Test.* A test in `ingest/receiver` that runs the receiver on a package in a carrier `Root` and has the carrier's
`read_verdict` read `committed`. Mutation check: the receiver writing `stored` fails it. This test fails today
(derived from the read; not run).

*Cost to a reader.* None, because the route is not deployed. The PCS team receives one contract instead of two.

### 5. The server reads its TLS files once

*Design.*
* The PEM files are parsed once, into the chain and key that both the QUIC identity and the WebSocket's `rustls`
  config are built from.
* One `bind_any(port)` helper does the IPv6-then-IPv4 fallback for both the UDP and the TCP socket.
* The banner line goes. `WIRE.md:432-434` loses its mention of it.

*Test.* The existing `an_accepted_websocket_socket_carries_the_user_timeout` still passes. A new test starts both
listeners from one pair of PEM files and asserts one fingerprint on both. Mutation check: a different key on the
WebSocket side fails it.

*Cost to a reader.* None. Whoever reads the banner by hand loses one line.

## 4. Against the census and the names proposal (read afterwards)

**Overlap.** The census found the field- and flag-level surface: P1–P6, W1–W4, U1, S1–S2. This page found none of
those as a top candidate. Neither page found the other's top items.

**New on this page.** Items 1–5, apart from item 1's overlap with census P5 (`resumed`, `recycled`), which this page
extends to `mediaReads` and `boot`.

**The census's D2** (the page never closes its sessions on leave) is a defect this read missed, because it does not
show from the code alone.

**The names proposal** renames the four uses of *transport*. Nothing here conflicts with it.

## 5. Limits

* The page was read at one commit. Nothing was run, timed or built.
* The derived sizes are estimates from `wc -l` and the read.
* §2's lists come from three readings of separate parts of the tree: server and common, client, and ingest, deploy and
  tools. A part none of them reached is not claimed to be clean.
* The hospital route (sender, carrier, receiver) has never run end to end here.

## 6. Actions

* **Item 2** is a waste the reader pays for. It gets a fix row and that row's review the same day.
* **Items 1, 3 and 5** go to the blind review of this page. The rows that build them follow its verdict.
* **Item 4** waits on the owner's "reply file and words", which is already listed. Its test is the first step whatever
  the owner chooses.

## For the owner, in plain words

I read the product's code from scratch and wrote each part down in one line. I then looked for four kinds of waste:

* parts whose reason has gone;
* two ways of doing one job;
* settings nobody sets;
* records nobody reads.

Most of what turned up already has your decision or a piece of work on it, and the table only cites those. Five
things are new:

* **Per-frame lab stamps.** For every frame, the viewer records a few numbers that only the lab reads.
* **The cine's log.** During a cine it keeps a growing list of every frame painted. That is roughly 6–11 MB per hour of
  playback, worked out from the code and not measured. Only a lab tool reads it, so it gets a fix today.
* **The second server.** The deployment can still start a second server for the lossless frames, although the first
  server already serves them.
* **The upload receipt.** The upload service and the receiver that follows it write and read the receipt in different
  files with different words. If both ran today, they would not understand each other. Your pending choice of the
  receipt's file and words settles it.
* **The TLS files.** The server reads its certificate twice.

None of the five changes what a reader sees. Each one is a small, separate change that can be reviewed alone.
