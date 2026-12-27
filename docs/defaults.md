# Defaults

Every default the product ships, on `claude/unified` at `b059388b6` (2026-11-24), its pointers re-read at the evaluation release's tip on 2026-12-03 (RELEASE-REVIEW): what runs when nobody sets anything.
A row the owner's answers of 2026-11-30 to 12-02 move says so in place, with the change that builds it
([`client/design.md`](client/design.md) §Decided holds the decisions).
Each row names its value, where it is set, and the measurement that chose it, or says **chosen by no measurement**
with why the value stands. A *why it stands* clause is labelled: **code** (the code's own reason, read at the line),
**derived** (follows from other values or a rule), **harmless** (any nearby value serves, and why), or **untested**
(stands only because nothing measured it, and what would). This is the table `final-state.md` condition 3 asks for
(`claude/reviews-2026-11-28:docs/decisions/final-state.md` §5); its starting point was DEFAULTS-FIND's list
(`claude/demo-understand:docs/reviews/understand/defaults.md`, 2026-11-11, the demo tip), re-read against this tip.

**How it was made** (DEFAULTS-TABLE, 2026-11-24). Read from the code: every `file:line` checked with `grep -n` on the
tip; every justification is the cited document's sentence, quoted. Nothing was run or measured here. *Kind*:
**measured** (a measurement chose or confirmed this value), **theory** (derived, a standard's rule or an argument;
never swept), **owner** (the owner's decision, measured or not, as said), **none** (no measurement chose it).
Excluded: anything compiled only under a `lab-*` feature or read only on a host that serves `lab/`, the paused native
client (`client/native`), and the contract suite. A "none" row is the strongest claim here, that no document gives a
reason; one written in terms this search missed could exist.

**Fixtures and limits.** The measurements cited are each document's own, on its own fixtures and hosts (mostly the
19 DBT volumes of one dataset, three timed; 4-core cloud hosts without a GPU; a userspace relay or netem, not a radio).
The ultrasound fixtures are lossy-sourced (`docs/FIXTURES.md`), so no row below rests on an ultrasound measurement.

## Server: `series-server` flags

| default | value | set at | chosen by | kind |
| --- | --- | --- | --- | --- |
| `--port` | 4433 (UDP; TCP too with `--websocket`) | `server/src/transport/server.rs:36` | chosen by no measurement; **harmless**: the client reads the server's URL from the transport file and the deploy publishes the port it maps, so the number is a convention, not a tuning | none |
| `--bind` | `[::]` dual-stack, else `0.0.0.0` | `server.rs`, fallback `bind_any` (QUIC and the WebSocket alike) | chosen by no measurement; **code**: every address of the host, IPv6 and IPv4, so the default serves whatever the host has; exposure is narrowed by the deploy's `PUBLISH_ADDR`, not here | none |
| `--cert-pem`, `--key-pem` | `server/dev-cert/{cert,key}.pem`, relative to the working directory | `server.rs:44`, `:46` | the dev certificate; the container always passes its own (`deploy/server-start.sh:31–32`) | none |
| the opening ask (`--opening-ask` removed 2026-12-25: always on) | on | `server.rs:421` | `docs/ARCHITECTURE.md` §The opening ask: "**On by default** since 2026-10-02 (a measured win with no cell against it)" | measured |
| `--websocket` | off | `server.rs:61` | `docs/WIRE.md` §The WebSocket mapping: "Off by default"; **harmless**: QUIC is the product's link and "one process serves both", so off only leaves the TCP port closed until a deploy asks for it; no measurement chose off | none |
| `--websocket-behind-proxy` | off: a WebSocket and a visit report counted by its socket's address | `server.rs` `ServeConfig` | `deploy/README.md` §The WebSocket on 443: on in `compose.yml`'s `server`, whose TCP nginx's tunnel alone reaches; trusts `X-Real-IP` from every dial, so off wherever a reader dials directly | none |
| `--congestion` | `cubic-restart` | `server/src/transport/tuning.rs:17–19` | the controller decision (2026-12-26, reviewed blind, no blocker on its first line; the merge the owner's): `cubic-restart` is ahead of `bbr` on the phone's Wi-Fi (9 of 10 pairs), behind a 100 ms queue (no far-jump overflow in 80 relay sessions against 56 of 80 under `bbr`) and in bytes at 150 ms (about half `bbr`'s), and quinn's `bbr` is not BBRv1 as specified; *corrected 2026-12-26:* this row said "on every measured cell", which was false: behind an 800 ms FIFO (DEEP18), both under ranked streams, a jump is ~2.6–3.7× and the fill after it ~1.5–1.7× slower under `cubic-restart` (derived from measured ratios, relay), `bbr` helps in 8 of 12 random-loss readings (one provisional; LTE 0.1 %, Gilbert-Elliott 1 %), and ranked streams cost ×1.06–1.08 on a fill after a jump under Cubic (measured, relay DEEP18); `docs/transport/design.md` §Decided. `bbr` stays a flag for the lab and demos (`bbr`, the default 2026-12-11 to 2026-12-26 with ranked streams, `docs/adr/stream-shape.md` §Adopted) | measured |
| stream receive windows | quinn's default (not set in `server/`) | — | `docs/adr/transport-quic-stream-receive-window-defaults.md`: "**Ship and measure with quinn / wtransport stack defaults for stream flow control.**" | measured |
| `--max-idle-timeout-ms` | quinn's default (30 s by the ADR; quinn's source not read) | `tuning.rs:63–64` | `docs/adr/transport-idle-sessions.md` (proposed): "The current default is the library's 30 s, which is below the browser's own and leaves no margin." It proposes 60 s, not accepted | none |
| `--keep-alive-interval-ms` | off | `tuning.rs:67–68` | the same ADR: "Keep-alive is built and **off by default**; nothing changes until this ADR is accepted." | none |
| `--initial-window-bytes` | each controller's own: 12 000 under Cubic and `cubic-restart`, the default, and 240 000 under `bbr` (*source*, quinn-proto 0.11.19: `congestion/bbr/mod.rs:534`, `:648`; `congestion/cubic.rs:266`; `congestion.rs:105`) | `tuning.rs:73–75` | *Was, scoped to Cubic (corrected 2026-12-25):* `docs/transport/link-conditions.md`: "*proposed, opt-in* since row 191 (the owner, 2026-10-13): the default is quinn's 12 000." 38 400 measured better than Cubic's 12 000, and the owner kept 12 000 on 2026-12-01 for this release. Under `bbr` the proposed 38 400 would cut the start to 0.16 of today's (*derived*); no run sets it under `bbr` (*corrected 2026-12-26*: from 2026-12-11 to the controller decision the default, `bbr`, started at 240 000) | owner |
| `--max-sessions` | 256 open at once, both carriers; half of it starts the per-address bound and the retry | `server/src/transport/admission.rs:8` | `docs/WIRE.md` §How many sessions a server admits; **guess**: the owner's quarter (2026-12-15) of the first guess, 1024, the thousand stalled sessions `transport-conclusions.md` §9 item 9 asks a host to hold; neither measured on one (*corrected 2026-12-16*: 1024 until then) | none |
| `--max-sessions-per-address` | 16 from one address, an IPv6 one by its /64, once half of `--max-sessions` is open; under that, any number | `admission.rs:9` | the same; **guess**: the owner's quarter (2026-12-15) of 64, room for the pages of many readers behind one NAT; one page holds one session a series; not measured (*corrected 2026-12-16*: 64 until then; *corrected 2026-12-25*: applied at any load until then) | none |

`--series`/`--root` are required, one of the two. Lab-only (`lab-levers`), not shipped: `--force-pool-reads`,
`--hold-sessions`, `--segmentation-offload`, `--send-window-follows-cwnd`,
`--advise-tile-names`, `--send-window-bytes`, `--initial-rtt-ms`, `--packet-threshold`, `--time-threshold`, `--peer-ack-every` (`--stall-after-bytes` and
`--fill-resumes-after-asks` removed 2026-12-25);
`LAB_FRAME_CACHE_*` (`lab-frame-cache`). A deployment runs quinn's send
window, as `transport-conclusions.md` §3 *Flow-control windows* chose ("Windows stay at quinn's defaults.", measured),
and quinn's 333 ms initial RTT, which §3 *The first timeout, at 1 % loss* left "**Not changed**: the right number is the
target's round trip, which this rig cannot stand in for" (*corrected 2026-12-22*: both were default-build flags until then).

## Server: environment, build and constants

| default | value | set at | chosen by | kind |
| --- | --- | --- | --- | --- |
| `WTPACS_READ_PATH` | `auto` (`pool` the kill switch) | `server/src/media/read_path.rs:34–35`, `:42` | `docs/adr/disk-access.md` §5: the ring-on-miss reader "beats every pool variant **RESOLVED on wall *and* CPU** at 16 KiB cold" | measured |
| `uring` feature | on | `server/Cargo.toml:16` | `deploy/README.md`: "**The owner took it on 2026-10-14**" (row 208) | measured |
| log filter | `series_server=info` added to `RUST_LOG` | `server/src/main.rs:15` | chosen by no measurement; **harmless**: the server's own start and session lines at `info`, its dependencies at whatever `RUST_LOG` says; its cost is not measured | none |
| `TILE_SLOTS` (reads at once, ring depth) | 4 | `read_path.rs:26` | `disk-access.md`: "Depth 2 → 4 was +37 % on the sandbox host"; 4 → 8 not swept, and "unmeasured on a throttled link" | measured (2 against 4 only) |
| `FILL_WINDOW` | 4 MiB of `WILLNEED` past the named frame | `read_path.rs:28` | `disk-access.md` §9 *the fill window stays 4 MiB*: "**Verdict: not adopted.**" (the 2 × frame arm) | measured |
| io_uring setup | `COOP_TASKRUN`, no SQPOLL, no registered buffers | `server/src/media/uring_reader.rs:34` | `disk-access.md` §9 *Finding 9*: "**Verdict: closed; `COOP_TASKRUN` stays.**" | measured |
| `POOL_CAP` | 64 frame buffers a process | `server/src/media/frame_pool.rs:10` | stated in `transport-conclusions.md`; **code**: past it a returned buffer is freed (`frame_pool.rs:63`), so 64 bounds the frame-sized spares the process keeps, about 32 MB at 499 kB and 307 MB at 4.8 MB (*derived*), not what sessions hold (`disk-access.md` finding 3); **untested**: nothing chose 64 against the buffers concurrent sessions give back | none |
| `ASKS_AHEAD` | 8 asks planned | `server/src/transport/planner.rs:7` | described in `docs/adr/frame-framing-and-loop-shape.md`; **code**: "A tile reader takes what fits (`slots − 1`)", so with `TILE_SLOTS` 4 reads take 3 and 8 only bounds the queue above them; **untested**: 8 was never swept (a `disk-access.md` cell against 4 and 16 would); measured beside it, row 259 (`disk-access.md:902`, finding 7), advising the names past the slots: "**measured 2026-10-16: not adopted** — misses fall, the wall ties" | none |
| `SILENCE_RTTS` (the restart) | 4 round trips | `server/src/transport/restart.rs:15` | the code's reason, two probe timeouts at quinn's RTT variance; the controller is measured, this threshold was not swept | theory |
| `bbr-bound`'s constants (opt-in) | loss 0.02, β 0.7, headroom 0.85, 10 rounds, 4 packets | `server/src/transport/loss_bound.rs:12–19` | BBRv3's values (`transport-conclusions.md` §1) | theory |
| shutdown drain | 250 ms | `server.rs:132` | `deploy/README.md`: "the bound stays at 250 ms" (row 270, 500 → 250) | measured |
| per-frame finish grace | 2 s | `server/src/transport/link.rs`, `finish` | stated in `docs/WIRE.md`; **code**: a session waits for its frames' streams' acks at its end, and the bound keeps a dead peer from holding the task; **untested** | none |
| connection migration | on | `server.rs:262` | `ARCHITECTURE.md`: "at 40 ms the session survived **16 of 16**" | measured |
| WebSocket chunk | 64 KiB a message | `server/src/transport/websocket.rs:34` | `WIRE.md`: "the grain at which a browser, which hands a message over only whole, sees a frame's bytes move" | theory |
| WebSocket handshake bound | 10 s | `websocket.rs:37` | no document; **code**: "a peer silent past this holds a task and a descriptor for nothing"; applies only with `--websocket`, off by default (`transport/server.rs:61–62`, `:84`); **untested**: 10 s against a slow link's TLS handshake | none |
| WebSocket TCP keepalive | 20 s idle, 5 s interval, 4 probes | `websocket.rs:40–43` | `WIRE.md` §The WebSocket mapping; "the kernel's expiry is not observed" | theory |
| WebSocket accept retry | 100 ms | `websocket.rs:46` | `WIRE.md` (row 272): a pause against none; only 100 ms tried | measured (pause against none) |
| WebSocket `TCP_NODELAY` | on | `websocket.rs:123` | stated in `WIRE.md`; **derived**: with Nagle on, a write's last short segment waits for the peer's ACK, which delayed ACK may hold back (RFC 1122 §4.2.3.2: "the delay MUST be less than 0.5 seconds"), so a frame's tail or a refusal could wait; QUIC, the default link, has no such hold; not measured | none |
| quinn GSO cap (crate patch) | 24 segments | `patches/quinn-0.11.11-mtu-gso.patch:25` | `docs/levers.md`: "**adopted, 24** (the default build since 2026-10-14, row 192)" | measured |

Wire limits, not tunables: `MAX_FOD_LEN` 64 KiB (`common/fod/src/lib.rs:33`; `WIRE.md`: "A client's longest message
is 56 B"), `MAX_FRAME_LEN` 64 MiB (`common/frame-envelope/src/lib.rs:8–9`, "The largest `envelope_len` a client reads"; **code**: it bounds what a corrupt length prefix can make a reader allocate; **untested** against the largest frame a PCS sends), `MAX_CODED_UID` 44
(`server/src/media/series_tree.rs:15`, a 64-character UID coded two per three).

## Deploy

| default | value | set at | chosen by | kind |
| --- | --- | --- | --- | --- |
| flags the start script passes | `--series` (or `--root` when `EVERY_SERIES` is set), `--cert-pem`, `--key-pem`, then the service's `command`: under `compose.yml` both services add `--websocket`, so every transport default above holds but that one; under `compose.host.yml` also `--bind ${PUBLISH_ADDR:-127.0.0.1}`, and `--port 4434` for the exact service | `deploy/server-start.sh:35–36`; `--root` with `EVERY_SERIES` set, `:22–28`; `compose.yml:21`, `:51`; `compose.host.yml:8`, `:16` | `deploy/README.md`: "The WebSocket fallback is on in both modes (`--websocket`)" | — |
| certificate | ECDSA P-256, 10 days, localhost and 127.0.0.1, unless `/supplied` holds one | `server-start.sh:10–19` | `deploy/README.md`: "A certificate pinned by hash (`serverCertificateHashes`) must be valid for at most 14 days." | theory (the standard's rule) |
| `RESTART_AFTER` | `9d` | `deploy/compose.yml:17`, `:45`; `server-start.sh:6` | restarted "before the browser refuses the old one" (`deploy/README.md`) | theory |
| `CLIENT` | `ts` | `compose.yml:18`, `:46`; `server-start.sh:6` | `docs/levers.md`: "both clients: fill 120 against 125 ms … held (TS the default)" | measured (a tie) |
| `SERIES`, `STUDIES` | `us_cine_smoke`, `../fixtures/us_cine_smoke` read-only | `compose.yml:15`, `:21` | the smoke fixture; **harmless**: the repository's own fixture, so `compose up` serves something with nothing set; a deployment names its own | none |
| `WT_URL` | `https://127.0.0.1:4433/` | `compose.yml:16` | **derived**: the loopback address of the published port, matching `PUBLISH_ADDR`; a pair is served by the one server under `EVERY_SERIES` | none |
| `VISIT_REPORTS` | reports kept by the server where its certificate is supplied: `1` keeps them, the default in `compose.yml`'s `server` and only there; unset, empty or `0` at the script keeps none and the page offers no telemetry; any other value refused at the start | `compose.yml:21`, `deploy/server-start.sh:7`, `:23–30` | the owner, 2026-12-18: "a user's yes is the only switch the client's telemetry has"; a deployment that wants none says so; kept by the server, not nginx: the owner, 2026-12-24 (`adr/telemetry-in-production.md` §10) | owner |
| `WEB_HOST_NETWORK` | off: web published from Docker's bridge | `deploy/deploy.sh:63`, `compose.web-host.yml` | `1` puts web on the host's network so a reader whose network passes only TCP 443 reaches the WebSocket and the visit report through nginx's tunnel; off, as the owner's brief of 2026-12-24 asks (`deploy/README.md` §Visit reports) | owner |
| `PUBLISH_ADDR` | `127.0.0.1` | `compose.yml:25–26`, `:52–53`, `:69–70` | **derived**: nothing is published off the host unless the operator asks for it; the demo's deploy uses the host network instead (the owner, 2026-12-01, `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 2), `deploy/compose.host.yml` (PR 477), which binds `PUBLISH_ADDR` itself | none |
| `TLS_PORT`, `TLS_DIR` | 443, `./no-tls` (HTTP on 8765 only) | `compose.yml:70`, `:23` | **harmless**: the page is served over TLS only when the operator supplies a certificate, then on HTTPS's usual port | none |
| `MEMLOCK` | 64 MiB | `compose.yml:12`, `:40` | `deploy/README.md`: "64 MiB: ~7 500 rings at 8.7 KiB, for this uid"; raising it "Not measured here" | theory |
| `NOFILE` | 65535 | `compose.yml:13`, `:41` | `deploy/README.md`: "≥ sessions that miss + sockets" | theory |
| `SERVER_CPUS` | 2 cores for the server's container | `compose.yml:31` | `deploy/README.md` §Container settings; the owner asked for a CPU limit (2026-12-15); 2 kept, raised per host where more readers fill at once: theory on measured costs, not run under the quota ([`deploy/evidence/cpu-quota.md`](deploy/evidence/cpu-quota.md)) | theory |
| seccomp profile | `seccomp-uring.json` | `compose.yml:10`, `:38` | `deploy/README.md`: "**The owner took it on 2026-10-14**" | measured |
| healthchecks | 2 s interval, 2 s timeout, 15 retries | `compose.yml:27–31`, `:73–77` | **derived**: the web service waits for the server's (`depends_on: service_healthy`), so 2 s × 15 lets the server about 30 s to write its transport file; **untested** against a slow start | none |
| image user | uid 10001, non-root | `deploy/Containerfile:54` | `deploy/README.md`: "The server needs no capability (non-root, port 4433)." | theory (a rule) |
| nginx listen | 8765; 443 with HTTP/2 when `/tls` holds a certificate | `deploy/nginx/wt-pacs.conf.template:13–14` | **harmless**: 8765 is `dev-server.py`'s port, so the page's address is the same in development and deploy; 443 is HTTPS's usual port | none |
| COOP, COEP, CORP | same-origin, require-corp, same-origin | `wt-pacs.conf.template:23–25` | `deploy/README.md`: "Cross-origin isolation is what gives the page `SharedArrayBuffer`." | theory |
| CSP | `default-src 'self'`, `script-src 'self' 'unsafe-eval'`, `connect-src 'self' ${WT_ORIGINS}` | `wt-pacs.conf.template:28` | `deploy/README.md`: "`'unsafe-eval'` is the decoders' glue" | theory (a rule) |
| `Cache-Control` | `no-cache` on HTML and JSON | `wt-pacs.conf.template:6–10`, `:26` | the template's reason, not read stale from a heuristic cache | none |
| gzip | on, level 6, at least 1024 B | `wt-pacs.conf.template:38–43` | `lab/page-open/README.md`: "**Verdict: 2.9× fewer bytes and no round trip**"; level 6 chosen by no measurement | measured (on against off) |

`server/dev-server.py`, a developer aid: port 8765 (`:112`), `--bind` 127.0.0.1 with an unspecified address refused
(`:113`, `:128–129`), `--series us_cine_smoke` (`:115`), `--revalidate` off (`:124`); no reason measured for any.

## Ingest: the exact series (HTJ2K)

| default | value | set at | chosen by | kind |
| --- | --- | --- | --- | --- |
| codec | HTJ2K, the only one since 2026-12-22 | `ingest/from-dicom/from_dicom.py:35` | `docs/FIXTURES.md` §From DICOM: "the per-series codec rule (queue row TOTAL4) adopted AV1 for no series" | measured |
| decompositions | 5 | `ingest/from-parser/encode.cpp:29`; `ingest/coded-frames/ingest.py:26` | `docs/decode/README.md` §Encoder settings (HTJ2KENC, 35 settings, 9 series): "No setting is 0.5 % under the served profile on any series but the 256² PET, where 3 decompositions save 0.9 %" | measured |
| code block | 64 × 64 | `encode.cpp:30`; `ingest.py:26` | the same sweep | measured |
| progression | RPCL | `encode.cpp:31`; `ingest.py:26` | bytes: "LRCP's bytes equal RPCL's on every cell"; order: `docs/av1/encoder-settings.md` §7, "a prefix of a frame is an exact smaller picture" | measured (a tie) and theory |
| precincts, layers | none, one layer | OpenJPH's defaults in `encode.cpp` | HTJ2KENC: "precincts of 128² cost 0.05–0.07 %, of 256² 0–0.02 %" | measured |
| tiles | one | `encode.cpp:26–27` | chosen by no measurement; `docs/av1/README.md`: "tiles delayed, not closed" | none |
| colour transform | RCT on three components | `encode.cpp:32` | matches `ojph_compress`; **untested**: RCT against none on colour was never measured, and the only colour fixture (`usb_cine_rgb`) is lossy-sourced, so no bytes verdict could rest on it | none |
| reversible 5/3 | on | `encode.cpp:33`; `ingest.py:26` | forced by lossless | theory |
| SIZ depth | the series' BitsStored | `encode.cpp:24`; `ingest.py:142–144` (the input PNM's `maxval`, which `ojph_compress` reads) | HTJ2KENC: a 16-bit SIZ gives "1.0000–1.0017 of the bytes and no decode change" | measured |
| frame digest | XXH3-64 | `ingest/from-parser/src/main.rs:159`; `ingest/coded-frames/ingest.py:82` | `docs/levers.md`: "SHA-256 → XXH3-64 \| row 136: hashing 16–41 % of HTJ2K CPU" | measured |
| `--jobs` | 4 | `ingest/from-parser/src/main.rs:23`; `from_dicom.py:28` | `docs/levers.md`: "row 52: 4 workers 3.5–3.9×"; 4 against other counts not measured | measured (a speed-up at 4) |
| pins | libaom 3.15.1, dav1d 1.5.4, OpenJPH 0.31.0 | `ingest/tools.sh:11–16` | `docs/av1/README.md` (VERSIONS): "libaom's head … writes the same bytes as 3.15.1 … Nothing adopted, no pin changed." | measured |

Lossless AV1 (the lab's since 2026-12-22, `lab/av1/tools/lossless.py`; the product's ingest refuses it): its presets by modality, split, container depth,
4:0:0 grey, G = 1, one thread and screen tools are each measured (`docs/av1/payload-format.md`, `docs/av1/README.md`,
`docs/av1/encoder-settings.md` POCGAP; `docs/FIXTURES.md` for the presets: "the fastest, … within 2 % of the
slowest's bytes").

## Ingest: the view (`--optimal-quality`, lossy AV1)

| default | value | set at | chosen by | kind |
| --- | --- | --- | --- | --- |
| the path | off | `ingest/from-parser/src/main.rs:27–29` | `docs/av1/payload-format.md`: "In the product ingest, experimental … off by default" | owner |
| Q, the flag bare | 8 | `ingest/from-parser/src/optimal.rs:9` | `docs/client/evidence/which-quality-is-visually-lossless.md`: "Q 8 is a candidate, not visually lossless … The noise rule picks Q 8 for two of the six timed (series, G) cells" | measured, as a candidate (interim) |
| G (group, keyframe distance) | 8 | `optimal.rs:10`, used at `main.rs:31` | **chosen by no measurement**: `payload-format.md`, "no G is measured per modality yet, so G is the caller's"; `docs/lines/codecs.md`, "No G is decided for DBT." | none |
| threads | `--threads=1` | `optimal.rs:84` | `docs/av1/encoder-settings.md`: "`--threads=4` changes bytes 0.02–0.06 % a frame (so `--threads=1` is pinned)", measured lossless (POCGAP); "One thread makes no tiles … so the stream's decode does not depend on this flag (*derived*)" | measured (lossless) |
| speed | `--good --cpu-used=6` | `optimal.rs:84` | `encoder-settings.md`: "no reason recorded for the lossy view" (chosen on lossless bytes) | none |
| passes, tune, denoise | 1, `psnr`, 0 | `optimal.rs:84–85` | `encoder-settings.md`: "no reason recorded" / "none recorded" (libaom's own defaults) | none |
| rate control | quantizer held at Q, delta-q and AQ off | `optimal.rs:84–85` | `encoder-settings.md`: "every main-arm `--q-hist` entry at Q" on 700 cells | measured |
| lookahead, alt-ref | 0, off | `optimal.rs:88` | `encoder-settings.md`: "every temporal unit one shown frame, decoded in display order"; marked open there | theory |
| chroma | coded 4:0:0 | `optimal.rs:66`, `:75`, `:86` | `encoder-settings.md`: +0.20–0.23 % bytes for 4:2:0, measured lossless only | measured (lossless) |
| bit depth | 8 at ≤ 8 bits, else 10; above 10 always the depth cut | `optimal.rs:13`, `:35–44` | `docs/av1/README.md`, the owner 2026-11-10: "D ≤ 10 at its own depth, the depth cut only for D > 10" | owner |

## Ingest: the receiver and the bundle

| default | value | set at | chosen by | kind |
| --- | --- | --- | --- | --- |
| serving tree | `<root>/<Study>/<Series>.sbnd`, `study.db` | `ingest/receiver/src/lib.rs:250–251`, `:390` | `docs/adr/pacs-receiver.md`: "a placeholder for #152's layout, which is Open" | none |
| header cap | 4 KiB | `ingest/receiver/src/package.rs:14` | stated in `pacs-receiver.md`; **derived**: the header is "exactly five lines" (`pacs-receiver.md`), so 4 KiB is far above any valid one and bounds the read before it is parsed | none |
| group cap | 64 MiB | `package.rs:15` | stated in `pacs-receiver.md`: "a group past 64 MiB is refused before it is read"; **code**: it bounds the memory one group can take; **untested**: not checked against the largest instance a PCS sends | none |
| metadata cap | 1 GiB | `package.rs:17` | `pacs-receiver.md`: "a placeholder until the largest series is measured" | none |
| study database | SQLite's default rollback journal, `synchronous=FULL` (*corrected 2026-12-22:* WAL and a 5 s `busy_timeout` until then, dropped: one writer under the lock, no reader in the product) | `ingest/receiver/src/study_db.rs:64` | `pacs-receiver.md`: "the rows change together or not at all" | theory |
| codec when the metadata names none | HTJ2K | `lib.rs:474` | **code**: the client's rule too (`client/transport/consumer.js`: "absent is HTJ2K", `docs/av1/adr-unit.md` §1), so a bundle without `codec` reads the same on both sides | none |
| frame alignment | none, frames back to back | `common/series-bundle/src/writer.rs:51–56` | `docs/disk-layout/README.md`: "nothing pads a frame to a sector or a page" | none |
| writer buffer | 8 KiB | `writer.rs:37` | `disk-layout/README.md`: "(b) is a tie. `pack-series` keeps its 8 KiB `BufWriter`." | measured (a tie) |
| `pack-series`'s writer: `fsync` | the file before the rename, the directory after it | `common/series-bundle/src/writer.rs`, `finish` | `disk-layout/README.md` §The writer: as the receiver (next row), since 2026-12-06; *corrected in place: it read none, "untested"*; the cost measured on `dbts_b1`, +82 ms median on 107 MB, one cloud VM; that it survives a power cut is not testable here | theory |
| the receiver: `fsync` | every staged file, and each directory a rename changes | `ingest/receiver/src/disk.rs:9–13`, `:36–42`; `package.rs:453–454`; `lib.rs:382–398` | `pacs-receiver.md` §0, *durability*: "`fsync` of every staged file and of each directory a rename changes; "stored" only after" (Decided 10-25); its limit, §8: "**Not testable here, and so not claimed:** that the `fsync`s make a placement survive a power cut" | theory |

The receiver has no port or AE title: it takes two directories (`ingest/receiver/src/main.rs:8`).

## Client

| default | value | set at | chosen by | kind |
| --- | --- | --- | --- | --- |
| `?view` | removed 2026-12-02: the view worker is the one view; `?view=` anything but `worker` refused by name | `client/viewer/viewer.js:29` | `docs/lines/client.md` §One view; round 2's read, row VIEW-DECISION | measured |
| `?client` | the transport file's `client`, else `ts` (`wasm` and `ws` allowed; anything else refused) | `client/viewer/head.js:34–35` | the owner, 2026-12-01 (queue of 11-30, Amendment 2): the WebSocket "selectable from the URL for comparison, off by default" | owner |
| `?preset` | the device's *Data usage* choice, else `nearby`; `on-demand`, `wider`, `whole-series` allowed, anything else refused; `?fill=` and `?window=` refused by name (*corrected 2026-12-23*: this read "`?fill=0` and `?window=v0` its aliases, two at once refused"; the owner, 2026-12-15: no aliases; refused since 2026-12-22, `presets.js` `RETIRED`); a keep part refused under `?delivery=level` | `client/view/presets.js`; `viewer.js` `dialChecked`, `delivered` | the owner, 2026-12-11 (VIEW-DK-BUILD): four presets, the default the window (named nearby since 2026-12-16, as read-ahead is wider); `?fill` was DEFAULTS-FIND item 8's "an asking pattern of the product", not a lever; read-ahead's swap refused by WINDOW-V0-SWAP's rule, a far jump ×3.51 later on LTE (`client/evidence/ask-model.md` §12.14) | owner |
| `?overlay` | off; only `1` turns it on | `viewer.js:147` | the owner, 2026-11-09 (`docs/client/design.md` §Decided): "a developer overlay behind a toggle" | owner |
| `?series` | absent: the host's one series (`/series/metadata`); `?series=<id>` opens one of several, an id of letters, digits, `_` and `-`, else refused; with several configured, `/` is their list | `client/viewer/head.js:7–11`; `viewer.js:21`; `deploy/nginx/wt-pacs.conf.template:47–51` | the owner, 2026-12-03 (queue of 11-30, Amendment 7): a host of several series opens on its list | owner |
| `?delivery` | `view` (`exact` and `level` allowed, anything else refused); `level` falls back to `exact` where the frame shrinks by under 2 onto the canvas | `viewer.js:44`, `:68`; `client/viewer/pair.js:41`, `:44–51` | the owner, 2026-12-01 (Amendments 2 and 3): the AV1 view first stays the default until a measurement says otherwise; PREVIEW-RUN times the three | owner |
| `?telemetry` | off; `1` shows the live panel, read every 1 000 ms, and sends the visit's report with no question, the kept choice untouched; where the host keeps none, the panel alone, no box that claims to send (`?metrics` to 2026-12-06) | `client/viewer/telemetry.js:16`, `viewer.js:381–386`, `:485` | the owner, 2026-12-04 (Amendment 19): "telemetry is one thing, turned on in one step", the address for automation; the report's contents: `docs/adr/telemetry-in-production.md` §8 | owner |
| exact re-ask | one re-ask of a lost exact ask, after 1 000 ms | `client/view/controller.js:9` | PR 463 (PR 378's port), the owner's yes of Amendment 1; 1 000 ms **untested** | owner |
| cache in memory | 256 MiB where OPFS refuses | `client/transport/cache.js:5` | **derived**: the decoded window's 256 MiB (`VIEW_MEMORY`) | none |
| lab parameters | refused where `lab/` is not served | `client/viewer/head.js:5`, `:11–14` | a rule (`client/README.md` §The viewer), not a value | — |
| transport client | `ts` when the transport file names none | `head.js:34` | `docs/levers.md`: "both clients: fill 120 against 125 ms … held (TS the default)" | measured (a tie) |
| frame cache | on: the downloader keeps each frame's coded bytes once its decode did not fail, a file a frame in OPFS (memory where OPFS refuses), no eviction, the exact series' frames too; a lab's `?opts={"cache":false}` turns it off | `viewer.js:173–174`, `:186`, `:233`; `client/transport/cache.js`; `downloader.js:710–715` | the owner's answers, `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 2, on [`client/evidence/cache-plan.md`](client/evidence/cache-plan.md) §11; no store passed every pre-registered bar (*corrected 2026-12-02*: this row said "none" until the cache was built on 2026-12-01) | owner |
| HTJ2K decoder build | OpenJPH, single-threaded | `viewer.js:23`, `:167–169` | `docs/decode/README.md`: "**Adopted: the single-threaded build**, faster than the package in every cell" | measured |
| the exact series' client | one decoder, no fill | `viewer.js:227–236`; `view-worker.js:101–102` | stated in `client/README.md`; **derived**: an exact frame is asked only when the reader asks for it (`docs/client/design.md` §Decided), so a fill or more decoders would fetch and decode frames nobody asked for | none |
| cine period | the series' frame time, else `1000 / cineRate`, else 100 ms | `viewer.js:254` | `docs/ingest/metadata-draft.md`: "100 ms a frame when both absent"; **harmless**: it applies only to a series that carries no timing, and sets playback speed, not what is fetched | none |
| zoom and window-drag steps | ×1.25 and ×0.8 by key, ×1.1 by wheel; window `width/256` a pixel | `viewer.js:273`, `:289`, `:306` | **harmless**: input steps no fetch or decode depends on; ×0.8 undoes ×1.25, and a 256-pixel drag moves the window by its own width; **untested** with readers | none |
| `decoders` | `min(3, hardwareConcurrency)` | `client/transport/downloader.js:26` | `docs/ARCHITECTURE.md`: "a third in 7 of 7 on four cores and in 2 and 1 of 7 on two"; "The default is measured at two and four cores only." No phone | measured (2 and 4 cores) |
| `perDecoder` | 2 | `downloader.js:26` | `docs/levers.md`: the first-free policy measured, "**never**" the value 2; **derived**: 2 is the smallest that keeps a frame queued while one decodes, and `decode/README.md` §An ask behind the decoders: "`perDecoder` is not the lever: it keeps decoders from idling on the hop"; "At 1 it would cost the fill"; above 2 an ask waits behind more frames (`levers.md` ASKBEHIND: "behind `perDecoder − 1` frames"); **untested**: 2 against 3 | none (the value) |
| `askDepth` | 4 | `downloader.js:26` | `docs/client/evidence/frame-store-owner.md` (its link to `client-window-depth.md` dropped): "**`askDepth` is 4, a constant**, inside the 2–5 that client-window-depth.md measured as `D_min` on its grid; it is not derived from the link." | theory (inside a measured range) |
| the head re-ask | the remainder re-issued on the asked frame's head | `downloader.js` `ask()` | `docs/client/evidence/re-asking-the-fill-after-an-ask.md`: "the head re-ask became the downloader's default (`refill: "head"`)"; the other modes removed 2026-12-01 | measured |
| `survival` | on | `downloader.js:26` | `ARCHITECTURE.md`: "nothing runs when nothing dies"; no measurement chose on | none |
| `stallMs` | 3 000 ms | `downloader.js:29` | `ARCHITECTURE.md`: "it must outlast the longest legitimate gap between frames (428 KB at 1 Mbit is 3.4 s)" | theory |
| `redialMs`, `tries` | 1 000 ms, 6 | `downloader.js:31` | `ARCHITECTURE.md` §Re-dial and re-issue: re-dials, and a first dial the server did not answer, go on `redialMs` apart until one opens; `tries` bounds only an idle re-dial and a refused series' first dial. `redialMs` **untested** as a choice; a full server's waiting reader dials it about once a second (*measured*, `transport/evidence/admission.md` §2026-12-27) (*corrected 2026-12-27*: "1 000 ms, 5" and a `tries` × `redialMs` restart until then) | none |
| `dialMs` | 5 000 ms | `downloader.js:29` | `ARCHITECTURE.md`: "two lost handshake flights, derived, not measured" | theory |
| `decodeMs` | 10 000 ms | `downloader.js:29` | `ARCHITECTURE.md`: the slowest decode measured "is 355 ms a frame … ~28× under it; a phone's is not measured" | theory |
| `frozenMs` | 1 000 ms | `downloader.js:29` | `docs/reviews/hidden-page-decode.md`: a timer never a second late "is assumed, not measured" | none |
| `ATTEMPTS` | 2 | `downloader.js:31` | `ARCHITECTURE.md`: "Lost twice, a frame fails by name"; **derived**: one re-ask separates a decoder lost by chance (another decodes the frame) from a frame that takes down each decoder it reaches, and a third try would cost a third decoder for a frame lost twice; **untested**: no loss rate was measured that 2 would fail | none |
| `startOnNeed`, `readMin` | off | `downloader.js:191`, `:772`, `:807` (`recycleAtBytes`, `:264`, removed 2026-12-25) | `docs/levers.md` and `ARCHITECTURE.md`: each measured or proposed, none adopted | measured, not adopted |
| the wire buffer ring | `decoders × perDecoder + 2` | `downloader.js` `openSession` | `docs/decode/README.md` §The wire buffer ring: "**The size stays `decoders × perDecoder + 2`.** 2, 8 and 16 on both shapes, n = 5: **peak does not move with the size**"; desktop Chrome 148, loopback, an 87-frame series | measured |
| close deadline | 1 000 ms | `client/transport/consumer.js:9` | `ARCHITECTURE.md` §Closing a client: "after 1 s if it never does (a downloader wedged in a long task)"; **code**: only a wedged downloader is waited for; **untested** | none |
| `VIEW_MEMORY` | 256 MiB of decoded frames a tab | `client/view/controller.js:7` | `docs/client/evidence/what-a-view-asks-for.md`: "**M, the budget.** **Assumed**"; the owner left the number to the sessions; its size per device class is phase 2's measurement. The owner, 2026-12-01: it stays the line above which a read counts a cost, and every memory difference is reported in full beside it (Amendment 2) | none (assumed) |
| the window | 256 MiB ÷ a frame's decoded bytes | `controller.js:59–64` | the same section | theory |
| want order | nearest first, capped at the window with no cache | `controller.js:24–32` | `docs/levers.md`: "Asks first, centre-out \| rows 65, 120: 0.30–0.77" | measured (for asks) |
| progress interval | 100 ms | `client/view/view-worker.js:11` | `frame-store-owner.md`: "at most every 100 ms"; **harmless**: progress is a display, and the last frame is reported at once (`view-worker.js:11`) | none |
| AV1 route | WebCodecs first at ≤ 10 bits; dav1d after a refusal or above 10 bits | `client/decode/av1.js:47–52` | the owner, 2026-11-11 (`design.md` §Decided) | owner |
| `hardwareAcceleration` | `prefer-software` | `client/decode/av1-webcodecs.js:85` | `docs/decode/hardware.md`: "**No reason is recorded: a documentation finding.**"; its sources still support it, as no hardware path returns the view's samples | theory |
| `optimizeForLatency` | on | `av1-webcodecs.js:85` | `docs/av1/README.md` (WCLAT): "7–28 % faster a frame" | measured |
| WebCodecs stall | 2 000 ms | `av1-webcodecs.js:47` | `docs/decode/README.md`: "after 2 s the unit is flushed and fails by name"; **derived**: under `decodeMs` (10 s), so a stalled unit fails by name in the worker before the downloader replaces its whole decoder, and about 15× the slowest WebCodecs frame measured here ("118–135 to 66–70 ms at 4×", §WebCodecs without a flush); **untested** on a phone's hardware decoder | none |
| dav1d threads | 1 | `client/decode/av1-dav1d.js:17` | **derived**: dav1d is the fallback decoder, one per decoder worker, and `decoders` sets the parallelism | none |
| rescale, VOI, photometric | slope 1, intercept 0; the series' first window, else the frame's decoded range; MONOCHROME2 unless three components | `client/paint/voi.js:6–11`, `:65`; `controller.js:175–189` | DICOM PS3.3 C.11.1 and `docs/display.md`; a standard, not a choice | — |
| WebGL2 painter | `alpha`, `antialias`, `depth`, `stencil`, `preserveDrawingBuffer` all off | `client/paint/paint-worker.js:200` | `docs/levers.md`: "gl against 2d \| paint-floor: 0.34 against 7.55 ms" (the route only) | measured (the route) |

Every client measurement cited is on cloud hosts in headless Chromium with software rendering; none chose a value on a
phone. The decoder count's phone value waits on cell 1 on a second phone (`docs/decode/mobile/device-model.md`: "§4
stays derived until a second phone runs cell 1"); the view was chosen on one phone and one laptop: round 2
(2026-12-01) picked the view worker for both (`claude/phone-run-2:docs/phone-rows/round-2.md`), the one view by
decision (built by PR 466). `?fill`: the owner, 2026-12-01, a small series fills whole and a large one uses the
scroll window, whose v0 is built as the wider preset (read-ahead until 2026-12-16; `?preset=wider`, *corrected 2026-12-23*: this read "`?window=v0`", refused since 2026-12-22), off by default, its swap refused (`client/evidence/ask-model.md` §12).

## What this table finds

**Counts** (126 rows, by the kind column's first word; six client rows added 2026-12-03; `pack-series`'s `fsync` moved from
`none` to `theory` 2026-12-06): 47 `none`, 45 `measured` (42 plain, 3 measured and not adopted), 22 `theory`, 9 `owner`, 3 `—`. Every `none` row says why its value stands, in its source's words or by the key's labels; none is left without a reason. The
ones that stand only because nothing measured them (**untested**) are the owner's list for the next queue: `ASKS_AHEAD`,
the per-frame grace, the WebSocket handshake bound, the healthchecks, the colour transform, the receiver's group cap,
the zoom and drag steps, `redialMs` and `tries`, the close deadline, `MAX_FRAME_LEN`, `POOL_CAP`, `ATTEMPTS`, `perDecoder`'s
2, the WebCodecs stall on a phone (`pack-series`'s missing `fsync` was on this list until 2026-12-06, when it was added).

**Open.** The `none` rows are condition 3's work. Those a page or record already owns: G 8 (`ingest-optimal-quality`
§7), Q 8 (`visually-lossless` item 5), the view's 256 MiB (`view-target`; phase 2's per-device size), the decoder
count on a phone (`phone-decode-route` item 5), the idle timeout and
keep-alive (`transport-idle-sessions`, proposed). The rest have no owner: the client's deadlines but `stallMs`,
`dialMs` and `decodeMs`, `perDecoder`'s 2, the server's `ASKS_AHEAD`, `POOL_CAP` and per-frame grace, the receiver's
caps, the deploy's published address and healthchecks. The two ingests agree on the view above 10 bits since SIMPLIFY-BUILD-ONE: unsigned D > 10 the depth cut, signed over
10 bits refused ([`av1/payload-format.md`](av1/payload-format.md) §Depth cut).
