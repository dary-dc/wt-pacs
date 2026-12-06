state: done
started: 2026-12-06 01:12 UTC
heartbeat: 2026-12-06 01:20 UTC
by: 7DChaPfW
outputs: this file (the owner's screen, §1-4); 24 rows and 12 briefs appended to docs/queue-2026-11-30.md (below MODES-ONE-RUN, above TRANSPORT-LINE; briefs at the end). Nothing built, nothing merged, no PR. No adoption or removal (coordination.md §Decisions this week unchanged).
## Resume

Done 2026-12-06 01:20 UTC. Nothing to resume. The appended rows are due from 12-06 01:45. RELEASE-V0-GATHER is due from 12-08 12:00.

## The owner's screen

**What this is.** Amendment 23 asked for what is pending and important in every area, not transport alone, before V0. Read on
2026-12-06 from 01:15 to 01:40 UTC: every `docs/lines/*.md` on `main` (`ab2cc0fb0`), `claude/release-2026-12-04` (`abc59e2c7`) and
`claude/work-ledger`; the 299 status files with a heartbeat from 11-30 on (the last row of each of 135 chains, every blocked, held and
started file); the design pages' *Open* sections and ADRs on the release; `docs/reviews*.md` (the 11-27 list is on
`claude/reviews-2026-11-28` only); the open PRs (read through the API); `V0-INVENTORY.md`; `PR-450-READ-REVIEW.md`, `PR450-OPEN-POINTS.md`.
Three read-only gatherers read the sources. I checked the items that became rows at their lines: §4 cites each one. Nothing was run.

**The gap is the public endpoint, not the media path.** The transport and the client already have about thirty rows queued.
What has none is what a stable product on an internet-reachable host needs, and the README puts it outside the evaluation release
("who may open a study, … operations, failure beyond a frame", `README.md` §Purpose). Read at source:

1. **Any web page can open sessions to the server.** `handle_incoming` (`server/src/transport/server.rs`) routes by the session
   path and checks no `Origin`. Any site a visitor opens can make that visitor's browser read series and use the host's bandwidth.
2. **No cap on sessions.** The accept loop spawns a task for each connection (`server.rs`, `loop { … tokio::spawn … }`), and
   `transport-conclusions.md` §9 item 9 says "no admission control at accept today".
3. **No authorization, and the list names every series** (`docs/adr/serving-by-uid.md` §9 item 6: "Not designed; default: none").
   This is deferred by scope, not decided. On a public host it is the owner's first question: ACCESS-OPTIONS writes the options.
4. **Deploy**: plain HTTP 8765 is published beside 443 on `PUBLISH_ADDR` (`deploy/compose.yml`, `web.ports`), with no HSTS.
   Certificates are renewed by hand, and the server restarts every 9 days even with a real certificate (`RESTART_AFTER`). The
   server's healthcheck only tests that a file exists (`test -s /run/wt-pacs/dev-transport.json`), so a hung server reads healthy.
5. **Nothing checks dependencies for vulnerabilities**: no `cargo audit`, `cargo deny` or `npm audit` in `scripts/gate.sh` or CI.
   PR 425 (the client decoder's OpenJPH 0.31.0 to 0.33.0, a published CVE's fix) waits for the owner's word.
6. **The bit-exact rule is broken on the release**: under `?delivery=exact` a frame checked false is painted, marked NOT EXACT.
   The fix is reviewed with no blocker (PR 495). So is the native protocol's flag (PR 496). Neither is in a release branch: RELEASE-V0-GATHER.
7. **After a deploy, a reopened page can run the old client code**. Whether to revalidate on every open or serve under a build key
   has waited for the owner since 12-04 (`docs/lines/client.md` on the release, §Waits for the owner): CODE-FRESH.
8. **The gate flakes**: `check.mjs --strip` failed 3 of 11 runs, a full-screen tap still has a timing window, and the finger check
   has failed. CI runs on `main` and older bases, but not on a push to `claude/release-*`.

**Rows appended** (§4): 12 questions, each with its review, so 24 rows. **Must**: ENDPOINT-ORIGIN, ENDPOINT-ADMISSION, ACCESS-OPTIONS,
DEPLOY-PLAIN-HTTP, CERT-RENEWAL, DEP-AUDIT, CODE-FRESH, GATE-FLAKES, RELEASE-V0-GATHER. **Should**: HEALTH-PROBE, FSYNC-PACK,
CI-RELEASE-TRIGGER. **Already queued and pointed at, not duplicated**: EXACT-RACE-C and EXACT-RACE-RUN (due since 12-05, unclaimed;
API-V0-OPTIONS needs them), ASK-BOUND, MODES-ONE, TELEMETRY-ONE-STEP, CLIENT-DOCS-TRUE (`ARCHITECTURE.md` still draws the page
view), the deletion probes, COLOUR-VIEW-MEASURE, MIDDLE-PHONE-BENCH-FIX, REVISIT-COST's phone cell.

**For the owner, with no row** (yours, or waiting on a host or the PCS):
- the words "merge #493", then "merge #494";
- PR 425's merge;
- `persist()` for the cache (CACHE-INV-QUOTA);
- one re-ask for a *view* frame after an outage longer than the re-dial budget, or forget lost frames when the session resumes
  (RELEASE-FIXES-REVIEW 452 M1: blank slices until a reload);
- the exactness safety report's carrier (decided 11-14, not built);
- the PCS note, which holds the disk layout, the metadata path and the ultrasound fixtures;
- a host;
- closing the PRs already carried (PR-BASES).

## 1. Method and scope

- *Sources*: as the screen says. Every item was checked against later rows (-FIX, -REVIEW, RELEASE-1204, RELEASE-1207, PR-BASES)
  before it was listed. Items marked "read at source" were opened at the cited line in this session. The rest are quoted as their
  sources give them.
- *Not read*: the demo-era review files (`reviews-2026-11-10` to `-13`, `demo-*`, `freeze-e2e`, `pre-main`, `merge-plan`); their
  items were superseded by the releases. No code was run, and no number here is new.
- *Classes*: **must** means V0 is not stable without it (safety, security of a public endpoint, an outage, a decided rule
  unbuilt). **should** means it matters, but V0 can ship with it stated. **after** means after V0.

## 2. The list, by area

Format: what is pending (source), then **class**, then the reason. "Queued" names the row that owns it.

**Security of the endpoint**
- Any origin can open WebTransport sessions; no `Origin` check in `handle_incoming` (`server.rs`, read at source; no document
  names it). **must**: a public host serves any site's visitors.
- No session cap or admission control at accept (`server.rs` accept loop, read at source; `transport-conclusions.md` §9 item 9).
  **must**: one client exhausts the host.
- No authorization; `/series/index.json` lists every id; under `--root` a URL names a series by its coded UIDs
  (`serving-by-uid.md` §9 item 6, §2). **must, as a question**: deferred by scope ("Not designed; default: none"), so the owner decides.
- Plain HTTP 8765 published beside 443 (`deploy/compose.yml` web ports, read at source); no HSTS (DEPLOY-STEPS-REVIEW item 4).
  Docker bypasses ufw (`deploy/README.md` §Why each step). **must**: an unencrypted copy of the page on the internet.
- No dependency audit in the gate or CI (read at source); PR 425 CVE fix unmerged (`docs/lines/client.md` §PRs). **must**.
- `script-src 'unsafe-eval'` kept for the decoders' glue (`docs/defaults.md`, CSP row, *theory*). **should**: accepted with no measurement.
- `wt-pacs/1` served on the public endpoint (PR450-OPEN-POINTS F1). **must**: fixed on PR 496, carried by RELEASE-V0-GATHER.
- Visit-report receiver: N5-N9 open (junk can starve real reports; about 71 MB a day worst case); tested on nginx 1.24, the image
  runs 1.29 (VISIT-REPORT-FIX-REVIEW). **should**.

**Deploy and operations**
- Certificate renewal by hand; a 9-day restart even with a real certificate (`RESTART_AFTER: 9d`, read at source); a public
  authority's certificate "derived, not run" (`deploy/README.md`). **must**: an expired certificate is a full outage.
- Healthcheck tests a file's presence only (read at source). **should**: a hung server reads healthy and is never restarted.
- No log rotation, monitoring or alerting; `visits.log` "no rotation built" (`telemetry-in-production.md` §Open). **should**.
- Not run: the host firewall, ARM64 to its end, rootless podman with `compose.host.yml`, io_uring under SELinux (`deploy/README.md`
  §Open, §What goes wrong). **after**, or the host's (local).
- A reopened page runs older modules than those served (`docs/lines/client.md` §Waits for the owner). **must**: every deploy
  leaves readers on stale code. CODE-FRESH.
- No host: DEMO-DEPLOY on hold; MOBILE-ROUND-RUN, CC-REAL-LINK, HOSTNET-CHECK wait for one. **must for V0's claims, the owner's**.
- PR 493 and PR 494 wait for the owner's words; stranded reviewed work (FIXTURES-GLANCE, fixtures-philips, LIST-ONE-ROW, PR 463 to
  close, re-review sections owed in PRs 451, 461, 462, 465, 469, 471); about 70 open PRs on retired bases (PR-TIDY `started` since
  11-18). **should**: tidy before V0, the owner's yes per name.

**Safety and exactness**
- A frame checked false is painted under `?delivery=exact` (PR-450 F4; `ARCHITECTURE.md` disagreement row 2). **must**: decided
  11-14 ("block"), fixed on PR 495 (EXACT-FAILED-BLOCKED-REVIEW: no blocker; m1, the withheld mark untested), not in a release.
- The exactness safety report is not built (`exactness-in-production.md` §5, `docs/client/design.md` §Open). **should**: field
  mismatches go unseen; its carrier is the owner's.
- No coded-bytes digest from ingest (bundle v2 "agreed … not built", `docs/ingest/README.md` §2, §4); a re-encoded view keeps
  stale kept frames (PR-450 F3). **should**: integrity at rest; CACHE-INV-DIGEST's recommendation 5.
- `pack-series` writes with no `fsync` (`docs/disk-layout/README.md`: "There is still no `fsync`", read at source). **should**: a
  power loss can leave a full-length bundle with unwritten blocks, and nothing detects it. FSYNC-PACK.

**Ingest and the PCS contract**
- No product path from a received package to a viewable series: the receiver writes no `metadata.json`, the display-metadata ADR is
  "not accepted", and compose deploys neither carrier nor receiver (`pacs-receiver.md`, `display-metadata.md`). **after V0** by scope
  (README §Purpose: "the PCS's real output"), and it waits on the PCS note (the owner's).
- `from_dicom.py` does not code optimal quality; only the lab's `from-parser` makes a view series (`codecs.md`; `pr-450.md` §2 row 1).
  **should**: the product route cannot make what it serves.
- No pair writer in `ingest.py`; T3's move to the Rust writer is open (RELEASE-FIX-CI). **should**.
- The two optimal-quality writers disagree above 10 bits (SIMPLIFY-AUDIT). **should**.
- Colour ultrasound has no view (0 of 182 sampled clips grey in truth, COLOUR-PIXELS). **should**: queued, COLOUR-VIEW-MEASURE.
- CLIP-RATE m2: an invalid AVI rate becomes 25/1 silently. FIXTURES-PHILIPS N1 (a refused set passes `check.py`) and N3 (age, sex,
  weight and times missing from the identifier list). **should**: N3 is a de-identification gap in the fixtures' tool.
- The id grammar (`~`, `<Study>/<Series>`), late instances, duplicates, withdrawals (`metadata.md` §Open 7; `ingest/design.md` §10, §12.10).
  **after**: the PCS's.

**Storage and disk layout**
- Layout A or B, the shard layout's ten questions, the study index (`pacs-disk-layout.md` §6, `study-index.md`). **after**: the
  team's and the PCS's. The list past about 10 000 rows needs the index.
- The series-writer build's m1-m3 (a node writer without checksums refuses every start) (LIST-ON-SCREEN-FIX-2-REVIEW). **should**,
  when that build is queued.
- nginx `if ($arg_series)` false for "0" (SEVERAL-SERIES-FIX-REVIEW N1). **should**: the two hosts diverge.
- One reader of the group file ("yes, not built", `eval-release.md` §2). **after**.

**The server**
- Fill frames that an ask overtook are sent twice, because the server never cancels a written stream (WINDOW-V1-COMMIT; *theory*,
  about 0.4 s after a jump at 18 Mbit/s). **should**: queued, ASK-BOUND and MODES-ONE.
- A stream reset on a live session is not counted lost (RELEASE-PORT-378-REVIEW item 2). **should**.
- Session cost: exact-frame CPU and every peak RSS above their bands (`codecs.md` §Owed runs). **should**: capacity for a host.
- Under `--root`, a refusal reaches the page as "Connection lost." (`pr-450.md` §2 row 5). **should**.

**Transport**: T1-T11 of V0-INVENTORY §1, owned by TRANSPORT-LINE and Amendment 22's rows; not repeated. In addition:
- Chromium's dial throttle keeps an exact slice "Not ready" for about 30 s to minutes after the server returns
  (LOSSLESS-BACK-M2-REVIEW). **should**: queued, SURVIVAL-DEVICE-PROTOCOL.
- `?client=ws` preloads the unused `session.js`; a dialling link with `?client=` typed on is refused as stale; the cache key by
  parsed URL is guarded by no test (RELEASE-1207-FIX-REVIEW m1, m2; RELEASE-1207-REVIEW m1). **should**.

**The downloader and the cache**
- HELD-WRITES: holding writes for quiet no longer pays (verdict). The change that drops it is not queued. A zero-length file cut by a
  tab close is counted kept (M1). **should**: its own row after API-V0-OPTIONS reads the probes.
- Pending writes unbounded (up to 107 MB exact for `dbts_b1`) beside the 256 MiB window (CACHE-BUILD-MINIMAL-REVIEW m2). **should**.
- No `persist()`, no eviction: an engine may clear the whole store, and Safari deletes after 7 days (CACHE-INV-QUOTA). **should**:
  the owner's.
- Firefox cache cells blocked; the cache on real links and the phone's cache read unmeasured. **after**.
- M6 (predecessor in hand) caught by no test (WINDOW-REFETCH-DECODING-REVIEW). **should**.

**The decoders**
- WebCodecs `readFrame` allocates a 24.4 MiB throwaway buffer a decode; reuse is lab-only (FRAME-RING-WHY). **should**: phone memory.
- The native pack's signed guard pinned by no test (FRAME-PACK-DEFAULT-REVIEW m2). **should**.
- First exact decode about 3x slower (192 against 60 ms, EXACT-FRAME-STAGES). **after**: warming "not shown free".
- MIDDLE-PHONE-BENCH B1 (a split arm timed over its own span). **should**: queued, MIDDLE-PHONE-BENCH-FIX.
- Hardware decode: one phone only; PR 490 and PR 480 wait. **after**: Amendment 22's phone rows.

**The view and paint**
- Revisit cost on a phone (REVISIT-COST §3 cell, not run). **should**: queued, the phone's.
- SharedArrayBuffer churn and the phone's +1.5 GB after loads unexplained (MEMORY-CHURN-CLOUD, MEMORY-LEAK-TRACE). **should**.
- The WebGL painter never ran on a real GPU (`docs/lines/client.md` §Open 5). **should**: a GPU decides; local.
- Exact asks one at a time: a far ask holds back the slice under the hand (LOSSLESS-STAYS-REVIEW M1). **should**.
- The window and the modes: queued (MODES-ONE, window-v1's O1-O5 with the owner).

**The viewer's screens**
- No real phone, iPhone, Safari or Firefox check of the screens; the owner's finger run owed (FINGER-PHONE-CHECK; WEBKIT-CHECK
  queued local). **should**: every screen claim is emulated.
- A phone in landscape gets the desktop table (19 px links; LIST-PHONE-REVIEW M1); the slice number's backing is 3.6:1 contrast
  (PHONE-SCREEN-BUILD-REVIEW m1); a touchend-cancel console error on every finger scroll; the chest wall under the slider
  (RELEASE-1207-REVIEW n1, n2). **should**: one row of screen minors after the phone's hand.
- The deploy image serves no level series (`?delivery=level`, FIT-SWITCH). **after**.

**Metadata**: a click waits for a metadata round trip; R3 owed (OPEN-FROM-LIST). **after**.

**Telemetry**
- TELEMETRY-ONE-STEP running; LINK-RECORD after it (queued). The ADR status is stale (`telemetry-in-production.md` says
  "not merged", the release deploys it). Six owner questions (p, failures from unsampled sessions, retention, GPC, receiver).
  **should**: the owner's.
- The browser check passes with the panel hidden (DEMO-METRICS-FIX-2-REVIEW m1). **should**.

**Tests and the gate**
- Flaky checks (WINDOW-STRIP-FIX-REVIEW M1: `check.mjs --strip` 3 of 11; FULL-SCREEN-CHECK-FIX-REVIEW M1; finger-check FAIL 50;
  a clock test; the worker-exit check). **must**: a flaky gate hides real failures and every merge rule rests on it.
- CI is not triggered on a push to `claude/release-*` (`gate.yml` `on.push.branches`, read at source). **should**.
- The decoders' rebuild hits Docker Hub 429; cloud runs skip Firefox, nginx, lavapipe and the ingest builds. **should**: say so in
  every gate log (the rule exists).
- The two Cargo lock files can drift (PR 424 m1). **should**.
- 16 defaults stand untested (`docs/defaults.md` §the owner's list). **after**, one by one.

**Documents**
- `ARCHITECTURE.md` draws the page view as live and lists 7 + 4 messages (the code has 12 + 12). **must**: queued, CLIENT-DOCS-TRUE.
- Stale line docs: `native.md`, `metadata.md`, `viewer.md` (11-09 to 11-24). The ADR index shows stale statuses. Queue-row names
  are linked from `docs/` (against `CLAUDE.md` §Names). **should**.
- Wording minors left for the next edit (WINDOW-ONE-PAGE M1, M2; PREVIEW-RUN R1-R3; `delivery.md:154`; `CLIENTS.md` "evictable on
  WebKit"). **after**.

## 3. Left out: decided or deferred by the owner

The view worker is the one view (12-01). WebTransport is the one wire, with the WebSocket off and chosen by URL (Amendment 2). The
native client is paused, not removed (Amendment 2, R4). Window v0 is refused as default, behind `?window=v0` (WINDOW-V0-SWAP). Coded
frames are cached, decoded frames measured later, and nothing is evicted from the device's store (Amendments 1, 2). The label is
neutral, "AV1 view" (Amendment 1). Hardware-decoded view frames are unchecked, and the exact frame is checked bit for bit (11-23).
Colour clips are exact only for now. Jumps are out of scope (Amendments 11-13). A slice asked lossless stays lossless (Amendment 13).
Telemetry is one thing, in one step (Amendment 19). The cached frame's path stays (Amendment 14). Ultrasound groups longer than one
(Amendment 6). Element playback for ultrasound (Amendment 22). Firefox for Android is out; the WebGPU painter is "no"; viewer metadata
is "no, not now". The general archive policy is the owner's, with the trade-off asked first (Amendment 1). Resolution fitting waits
on an outside dependency.

## 4. Rows appended (to `docs/queue-2026-11-30.md`, below Amendment 23's, above Amendment 22's)

| row | class | question | source of the need |
| --- | --- | --- | --- |
| ENDPOINT-ORIGIN | must | which origins may open a session, checked at accept on both wires | `server.rs` `handle_incoming` |
| ENDPOINT-ADMISSION | must | a bound on sessions, per host and per address, and what a refused one sees | `server.rs` accept loop; `transport-conclusions.md` §9.9 |
| ACCESS-OPTIONS | must (question) | who may open a series on a public host: options, nothing built | `serving-by-uid.md` §9.6 |
| DEPLOY-PLAIN-HTTP | must | 8765 off the public address, HSTS on 443 | `compose.yml` web ports; DEPLOY-STEPS-REVIEW 4 |
| CERT-RENEWAL | must | renewal without an outage; the 9-day restart only for the dev certificate | `deploy/README.md`; `RESTART_AFTER` |
| DEP-AUDIT | must | a dependency audit in the gate, and what it finds today | `gate.sh`, `gate.yml`; PR 425 |
| CODE-FRESH | must | revalidate the client's modules on every open, or a build key | `docs/lines/client.md` §Waits for the owner |
| GATE-FLAKES | must | each flaky check's cause, fixed or made deterministic | WINDOW-STRIP-FIX-REVIEW M1 and the others |
| RELEASE-V0-GATHER | must | the reviewed branches outside a release (PR 495, PR 496, and these rows) gathered | EXACT-FAILED-BLOCKED-REVIEW; NATIVE-OFF-REVIEW |
| HEALTH-PROBE | should | a healthcheck that proves the server answers | `compose.yml` healthcheck |
| FSYNC-PACK | should | `pack-series` durable like the receiver | `disk-layout/README.md`; `defaults.md` |
| CI-RELEASE-TRIGGER | should | CI on a push to `claude/release-*` | `gate.yml` |

Each has its `-REVIEW` row. The builds go on their own branches from `claude/release-2026-12-07` and are not merged:
RELEASE-V0-GATHER carries them once reviewed.

## Result

1. Read every source the brief names (§1). Three read-only gatherers did the reading; the items that became rows were checked at their lines.
2. **Gap found**: the public endpoint. There is no Origin check and no session cap (both read in `server.rs`), no authorization,
   plain HTTP beside HTTPS, manual certificates with a 9-day restart, and no dependency audit. On the media side, a decided safety
   rule is still unbuilt in any release branch (a frame checked false is painted: PR 495 waits outside a release).
3. **Appended**: 9 must and 3 should questions, each with its review. The 22 rows of the first 11 questions are due now (CERT-RENEWAL
   and HEALTH-PROBE wait in turn for the `deploy/` row before them). RELEASE-V0-GATHER and its review are due from 12-08 12:00.
4. **Not duplicated**: about 30 queued rows own transport, the client's APIs, ultrasound and the docs (§Owner's screen).
   EXACT-RACE-C has been due since 12-05 and is unclaimed.
5. **Fixtures and limits**: nothing was run. Every class is a reading of the cited documents. "must" is this row's judgement, not
   the owner's.

**For the owner, in plain words.** The things that move frames are well covered by work already queued. The thing that is not covered
is the front door. Today the server lets any website open a connection to it and read series. It accepts as many connections as
arrive. Anyone who reaches it may open anything, and its list names every series. The page is also served without encryption on a
second port. That was fine for an evaluation on a known network; it is not fine for a stable product on the internet.

Six of the new rows close those gaps. One more makes a reader get the new code after you deploy (today a returning reader can run the
old). One fixes the checks that pass or fail at random, because every merge rule rests on them. The last gathers what is already
reviewed, including the fix that stops a frame failing its check from ever being painted, into one release for your word on 12-08 or 12-09.

ACCESS-OPTIONS builds nothing. It brings you the choice of who may open a study, because that is a product decision, not ours.
Nothing was adopted or removed by this row.

**Owner decisions** (no row, yours): "merge #493", then "merge #494"; PR 425 (a decoder security fix); `persist()` for the cache; what
a view frame lost during a long outage does; the safety report's carrier; the PCS note; a host.
