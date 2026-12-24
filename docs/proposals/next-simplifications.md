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
| 1 | per-frame lab stamps out of the product | one `stats()` object per frame; about 21 stamp sites | ~50 | low | new |
| 2 | the cine's log kept only when the lab asks for it | one object per painted frame, never freed during a cine | ~5 | low | new; a fix row is appended (§6) |
| 3 | one server for a pair: the `exact` service, the `pair` profile and the `EXACT_*` variables go; a pair is served under `EVERY_SERIES` | a container, port 4434 (UDP and TCP), a volume, two nginx locations, the entrypoint's checks (only when the profile is up) | ~125 | medium | new; census D1 is already fixed (`8a28be141`, `compose.yml:51`) |
| — | `server-start.sh`'s single-series branch (lines 29-35) | one start branch | ~15 | medium | a question of its own, left out of item 3 (§3, item 3) |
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
* The `boot` stamps go the same way: one `boot` record in that same reply, filled at the same moments. They are not
  per-frame: today they ride the first frame only (`downloader.js:225-226`, `bootCarried`), one object a session. The
  run-time part of this item is the per-frame `stats()` object. *Corrected 2026-12-24 (review m2):* this said both were
  per-frame, and counted about 25 stamp sites; `git grep` gives about 21 (14 assignments, 3 declarations, 4 carriers).
* Their readers move to that reply: `client/view/controller.js:530-538` (`ledger`), `client/view/view-worker.js:134`,
  `lab/viewer/levers.js:57` and `lab/downloader-cost/page.js:88` (review m3). The door is the existing `telemetry`
  call; the one door `api-v0.md` D2 picks waits on the owner.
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

*Corrected 2026-12-24 by its blind review (B1).* This item first moved the `exact` service to a lab overlay
(a new overlay file, never written) and also removed nginx's exact-series locations. Built that way,
the overlay's pair would open its view and then fail its exact frames: `connectExact` fetches
`/wt/<exact id>/dev-transport.json` (`client/viewer/viewer.js:368`), which for a pair on a second server only
`wt-pacs.conf.template:94-95` answers. It also dropped `server-start.sh`'s single-series branch, which is a second change,
and it left out six readers. The design below replaces it in full.

*The form, simplest first (read).* (a) **No pair route at all.** One `--root` server already serves a pair: under
`EVERY_SERIES=1`, `series-root.sh` writes each id's `metadata.json` and `dev-transport.json`, and nginx answers
`/series/<id>/metadata` and `/wt/<id>/dev-transport.json` for every id (`deploy/README.md:393-407`,
`wt-pacs.conf.template:98-106`). This form would be ruled out if a lab measurement still needed the pair on two servers.
None does. The lab host's one use is `lab/net-client/exact.mjs`, a behaviour check that opens `?series=<id>`, and the
lab host's `.env` already sets `EVERY_SERIES=1` (`docs/design/lab-host.md:318`). The two-server routes that stay are local
and are not the deploy's: `scripts/demo-pair.sh`, `server/dev-server.py --exact-metadata --exact-transport`, the README's
by-hand pair (`README.md:569`), `level-check.mjs` and `demo-check.mjs`. (b) The service moves to a lab overlay and nginx
keeps its locations. This is needed only if (a) is ruled out, so it is not designed.

*Design (a), each reader with its change.*
* `deploy/compose.yml` loses `exact`, the `exact-transport` volume, and web's `EXACT_SERIES`, `EXACT_WT_URL` and
  `exact-wt` mount (lines 36-60, 68-69, 75, 90). `deploy/compose.host.yml` loses its `exact` block (lines 14-19), and line 2
  drops "and the exact server takes 4434".
* `deploy/nginx/entrypoint.sh` loses the `EXACT_SERIES` check (lines 8-14) and `EXACT_*` from line 4's defaults and
  line 2's list. `wt-pacs.conf.template` loses lines 89-97 and `EXACT_SERIES` from line 2's list.
* `lab/host/deploy.sh` loses its `pair` mode (lines 15-18, 37-41), and lines 2-4, 7, 14 and 19 lose the word. Line 42's
  `up` gains `--remove-orphans`, so an exact container left by an earlier pair deploy goes (derived, not run). A pair on
  the lab host is `host` mode, opened by `?series=<id>`.
* `lab/host/runner_test.py` loses `test_deploy_sh_pairs_an_exact_server_only_when_asked` (lines 396-421). Line 380 drops
  `exact=`, line 393's message drops `pair`, and the pair case of lines 429-436 goes.
* `deploy/compose_test.py` (all 42 lines are about the second server) keeps one claim: the one `wt-pacs-server` service,
  `server`, starts with `--websocket`, alone and with `compose.host.yml`. `--profile pair` goes from line 12, and
  `test_exact_publishes_its_tcp` goes.
* `deploy/check_equivalence.sh` checks the pair through the `--root` tree. `$SERIES` and `$SERIES-oq` are written into
  `SEVERAL` by `series-root.sh`, as `EVERY_SERIES` writes them. `EXACT_WT` goes (lines 60, 62, 97, 105, 110, 111), and so do
  dev-server's `--exact-*` (lines 85-86) and the image's `EXACT_*` (lines 108-109). The HIDDEN entries for `$SERIES-oq`
  (line 78) move to PATHS, `WT_ORIGINS` (line 99) and the CSP check (line 172) name 4433 alone, and line 5 says so.
* Words: `deploy/README.md:284` (`exact`'s flag and TCP 4434), `:383-391` (§An optimal-quality series becomes a pointer
  to §Several series), `:403`, `:416` (4434), `:421-422` (the `EXACT_*` rows), and `:625-626`; `deploy/BY-HAND.md:63,67`
  (`EXACT_SERIES` out of the `envsubst` list); `deploy/NEW-MACHINE.md:272` (the row goes); `docs/ARCHITECTURE.md:55`
  (two processes) and `:403` (row 7, which still holds for the two sessions); `docs/design/lab-host.md:173,199,201`;
  `lab/host/ceiling.sh:3,7` and `lab/host/h3.py:199` ("the pair's exact server").
* What stays: `server-start.sh` and `deploy/server_start_test.sh` are unchanged, and the server's `--series` flag stays
  (paths-inventory S10).

*Left out, a question of its own.* `server-start.sh`'s single-series branch (lines 29-35, tested by
`deploy/server_start_test.sh:25-37`). Dropping it would make every `up` without `EVERY_SERIES` a `--root` server over
`/studies`. Whether a deploy of one series still earns its own start is not part of "one server for a pair". The table
lists it.

*Lines (derived from the ranges read, an edited line counted as none).* The product files lose about 51 (compose 29,
compose.host 6, entrypoint 7, template 9). The lab loses about 38 (deploy.sh 9, runner_test 28, a test case 1). The
checks lose about 26 (compose_test about 20, check_equivalence about 6), and the docs about 12. The total is about 125.

*Test.* `compose_test.py`: the product compose file has one server service, and it starts with `--websocket`. Mutation
check: putting the `exact` service back fails it. `check_equivalence.sh --local` and the gate's deploy job:
`/series/$SERIES/metadata` and `/wt/$SERIES/dev-transport.json` come from the `--root` tree, and the CSP names one
origin. Mutation check: removing the template's `/wt/<id>/` location fails it. `runner_test.py`: `deploy.sh <commit>
pair a b` exits 2.

*Cost to a reader.* None. A hosted pair already comes from one server. An operator who set `EXACT_SERIES` with
`--profile pair` sets `EVERY_SERIES=1` instead. Open work it meets: `claude/reports-in-server-build` (PR 795) changes the
`exact` service's reports, so whichever lands second drops or rebases that block. `--root` is also the form under which
the one-downloader design's `?exact=` needs nothing new (EXACT-IN-ITS-OWN-FILE's review, M1).

### 4. One receipt between the carrier and the receiver

*Design.*
* One module defines `status/<name>`: its place, its words, and the single durable write. The receiver writes it and
  the carrier only reads it.
* The mapping: `stored` becomes `committed` (the PCS deletes its copy on it). The receiver's `refused` is a first
  refusal: the package moves to `refused/` (`refused_before`) and the PCS may resend, so it becomes `refused retry`. A
  refusal after that, or a conflict, quarantines (`ingest/receiver/src/lib.rs:153-170`), which becomes `refused final`
  with its reason. *Corrected 2026-12-24 (review m4):* this said `refused` splits; it does not, it maps to one word.
* The place: `<root>/status/` under the carrier's root, which is the `incoming/`'s parent.
* The module lives in `common/from-disk`. The receiver already depends on it, and the carrier gains a path dependency
  with no runtime crates (derived from both `Cargo.toml`s). It also makes the two copies of `write_durably`
  (`carrier/src/handoff.rs:136`, `ingest/receiver/src/disk.rs:37`) one.
* `write_verdict` leaves the carrier's library for a test helper, because the carrier's tests use it as the receiver's
  stand-in (`carrier/tests/*`, `carrier/sender/tests/send.rs`).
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
* One `bind_any(port)` helper does the IPv6-then-IPv4 fallback for both the UDP and the TCP socket. It carries the UDP
  side's dual-stack flag (`server.rs:284-310`), which the TCP side does not have today.
* The banner line goes. `WIRE.md:432-434` loses its mention of it.

*Test.* The existing `an_accepted_websocket_socket_carries_the_user_timeout` still passes. A new test starts both
listeners from one pair of PEM files and asserts one fingerprint on both. Mutation check: a different key on the
WebSocket side fails it. That test passes today too: it guards the behaviour across the change and does not show the
change (review m5).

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
  The review found item 3 unbuildable as first designed (B1). It is rewritten above, and its build waits on that
  rewrite's review.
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
