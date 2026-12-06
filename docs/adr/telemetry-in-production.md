# ADR: client telemetry in production, the visit report

**Status:** proposed 2026-10-24; **built 2026-12-03 as the visit report** (§8), by the user's choice in place of sampling
(the owner, 2026-12-03: "for a user who turned it on, a report of the visit goes to the server and is kept there; a small
button lets the user download their report; nobody is shown it unasked"), on `claude/visit-report`; **one thing in one step 2026-12-06**
(§8: the live panel and the report are *telemetry*, `?telemetry=1` turns both on with no question) ·
**Tags:** telemetry, client, deploy, privacy  
**Lab side, unchanged:** [`telemetry-instrument-clients-from-outside.md`](telemetry-instrument-clients-from-outside.md)
(the Tap) and [`telemetry-server-pipeline.md`](telemetry-server-pipeline.md). **Reporting of exactness failures:**
this record proposes the transport and the receiver that [`exactness-in-production.md`](exactness-in-production.md) §5
left open; its fields stay §5's.

The owner, 2026-10-23: client telemetry is for production too, sampled. "The default build carries no telemetry"
describes today's build, not a rule. The comparison rule stands: **the page clock, measured by the client, is what
counts**. Marks: **(S)** a source, **(R)** read in this repository, **(I)** this record's inference, to be checked.

Why an ADR, and a new one: `docs/adr/` holds one record per decision, and both telemetry records decide the lab's
instruments. This one puts code in the product page and a receiver in the deployment — structural, a new decision.

## 0 · What exists, read first

*Corrected from the row's brief.* `client/record` moved to [`lab/client-telemetry/`](../../lab/client-telemetry/) in
row 264, `de81c89` (R). That recorder, the Tap, does **not** hold dial, first exact frame, fill end or decode times: it patches
`WebTransport` and stamps each asked frame's wire stages (`queue`, `serve_plus_path`, `transfer`, `deliver`), with
`decode_us` and `paint_us` always `null` (R, `lab/client-telemetry/types.ts`). The page-clock milestones are already
**in the product**, kept for the status line and handed to a lab harness through `lab.finished` (R):

| milestone | where it is kept today |
| --- | --- |
| first exact frame painted | `firstShownMs`, `client/viewer/viewer.js` (from `issuedAt`) |
| fill end, every frame here | `fillMs`, same file |
| per frame: ask, last byte, dispatched, decode start and end | `stamps`, `client/transport/downloader.js` and `client/decode/decoder.js` |
| frames checked, by decoder path: exact, not, unchecked; the rescued (`mismatchOn`) | `stats().exact`, `client/transport/consumer.js`; `seen`, `viewer.js` |
| resumes, recycles | `stats().resumedAt`, `recycledAt` |
| errors | `errors`, `viewer.js`, as free text |
| the dial | **not stamped**: the downloader's `started` resolves the consumer's ready promise and no time is kept |

So production telemetry is a **reporter over values the page already computes**, not the Tap shipped. The Tap stays
lab-only: it patches a global, sees only WebTransport, writes a row per frame and costs tens of µs a frame
([client ADR §What installing it costs](telemetry-instrument-clients-from-outside.md#what-installing-it-costs)).

```text
 page (viewer.js, product)                                  web (nginx, the deployment)
 ┌──────────────────────────────────────────────┐          ┌───────────────────────────────┐
 │ transport file ─ telemetry.rate absent? ─▶ off, nothing loaded                          │
 │      │ rate p                                │          │                               │
 │ sampled = random() < p, once per page load   │          │                               │
 │ milestones, counts, histograms (kept today)  │          │                               │
 │      │ sampled, or a failure seen            │          │                               │
 │ import report.js after the first exact paint │          │                               │
 │ visibilitychange → hidden: sendBeacon ───────┼─ POST ──▶│ /telemetry → one JSON line in │
 │ an exactness failure: sendBeacon at once ────┼─ POST ──▶│ telemetry.log (no IP), 204    │
 └──────────────────────────────────────────────┘          └───────────────────────────────┘
        the WebTransport session to series-server is not used (§4)
```

## 1 · What is recorded, and what never is

**Options.** (a) the Tap's per-frame rows; (b) one **session report** per page load: the milestones, counts and
fixed-bucket histograms above; (c) (b) plus a capped sample of per-frame stamps. **What decides it:** the comparison
rule (page clock), the bytes a record may take (§3), and that nothing in it identifies a patient or a person.

**Recommendation: (b).** One record per page load, integers in ms on the page clock, **null ≠ 0** as in the lab:

* milestones from `performance.timeOrigin`: transport file read, dial settled (one new stamp, at `started`), first exact
  frame painted, fill end; `issuedAt` so both origins can be read;
* counts: frames asked and received, by decoder path exact / not / unchecked / rescued, resumes, recycles, beacons that
  `sendBeacon` refused since the last record;
* histograms, log buckets (not rows): decode time (`decodeEnd − decodeStart`), ask → last byte;
* errors as **codes** from a fixed list (`dial`, `lost`, `paint`, `decode`, `refused:<reason>`…), counted; never the
  free text, which can carry a URL (I);
* context: client (`ts` / `wasm`), codec, engine and major version, `hardwareConcurrency`, renderer class (hardware or
  software; never the WebGL renderer string, a fingerprinting surface (I)), `sampled`, a schema version;
* an exactness failure, at once, with [`exactness-in-production.md`](exactness-in-production.md) §5's fields.

**Never recorded:** pixels; any DICOM UID (Study, Series, SOP Instance), which PS3.15's Basic Application Level
Confidentiality Profile replaces (Table E.1-1, as `exactness-in-production.md` §Reporting cites); patient or user
names; the page URL or its query; the transport URL and certificate hash; the client IP (§4's log format omits it).
**What identifies a session:** a random 64-bit id from `crypto.getRandomValues` per page load, held in memory only (no
cookie, no storage), so two page loads never link. The series is not named while one server serves one series; once
studies are served by name, an opaque key the server issues, which only it maps back (`exactness-in-production.md`
§Reporting). A frame digest is a 64-bit hash of samples, not invertible; §5 already sends it.

**Switching later:** cheap to add a field (the schema version moves), expensive to take one back from logs already
kept; (c) can be added under its own rate.

## 2 · The sampling rule

*Corrected 2026-12-03: not built.* The owner's word replaced the draw by **the user's choice** (§8): nothing is sent until the
user says *Send*, the choice is kept on the device, and no report is sent for a user who did not choose. Failures are not
sent apart from the report. The options below stay for the record and for a later sampled cohort.

**Options.** (a) per session, probability p; (b) per frame or per event; (c) per user or device (needs a stored id);
(d) everything. **What decides it:** a rate needs a known denominator; per-frame sampling breaks the session's
milestones apart; (c) needs storage §1 refuses.

**Recommendation: (a), decided once at page load, p from the deployment, default off.** Failures are always sent:

* sampled (`random() < p`): the session report at hidden;
* not sampled, and an exactness failure or an error seen: the failure at once and the report at hidden, flagged
  `sampled: false`;
* not sampled and clean: nothing, not even the reporter's code (§6).

Rates and percentiles are read from `sampled: true` records only, which are unbiased at known p; the always-sent
records are for diagnosis (which engine, which path) and are never mixed into a rate (I). **Not covered:** a page
killed before `visibilitychange` fires sends nothing; §5 measures how often.

**Switching later:** p is configuration; a per-cohort rate (by engine, say) is a later field in the same place.

## 3 · How the page sends it

**Options.** (a) `navigator.sendBeacon`; (b) `fetch(…, { keepalive: true })`; (c) `fetchLater()`; (d) on the
WebTransport session (§4). **What decides it:** delivery when the page is hidden or discarded, and the size limit.

* **Beacon** (S, W3C Beacon, editor's draft read 2026-10-24): the user agent starts a fetch with **keepalive** set
  (§2.1, §3 step 7.1) and returns `false` when the data exceeds the keepalive limit, sending nothing (§2.1.4, §3 step
  6.2); a non-safelisted `Content-Type` makes it a CORS request (§3 step 6.3; §4); credentials are `include` (§3 step
  7.1). §1 names `visibilitychange` the only event guaranteed on mobile when a page goes to the background and advises
  against `unload`; §4 says a user agent should not skip, throttle or disable beacons, private browsing included.
* **Fetch** (S, WHATWG Fetch Living Standard, read 2026-10-24): `keepalive` is a request's boolean (§2.2.5 Requests).
  In **§4.6 HTTP-network-or-cache fetch**, a keepalive request whose body, added to the bodies of the fetch group's
  keepalive requests still in flight, exceeds **64 kibibytes** is a network error. Beacons share that budget.
* **`fetchLater()`** (S, Fetch §4.12 Deferred fetching; quota §4.12.1, non-normative): 640 KiB a top-level page, 64 KiB
  at once per reporting origin, sent by the browser when the document goes away. Shipped in Chromium only, to this
  record's knowledge (I): not a base the three engines share.

**Recommendation: (a), a JSON string body (`text/plain`, safelisted, so no preflight), same origin, one record ≤ 4 KiB**
(I: §1's record is a few hundred bytes); sent on `visibilitychange` to hidden, a later hide sending only what changed
(a sequence number joins them); an exactness failure sent at once. `pagehide` as a second trigger only where
`visibilitychange` is not fired (I: older WebKit). A `false` return is counted, not retried. No batching across page
loads, since nothing is stored. (b) is the fallback where `sendBeacon` is absent: the same budget, a response the page
can ignore. The viewer's CSP already allows it: `connect-src 'self'` covers both (R, `deploy/nginx/wt-pacs.conf.template`).

**Switching later:** one call site; (c) can replace the hide handler where it ships without changing the receiver.

## 4 · Who receives it, and where it is kept

*Built 2026-12-03 as recommended, (a)*, in `deploy/nginx/visit-report.conf`, which the entrypoint adds under `VISIT_REPORTS=1`
(`deploy/README.md` §Visit reports). Checked through the template's nginx (`lab/visit-report/check.mjs`): the `proxy_pass` does
set `$request_body`; the location's own `access_log` keeps the address out of the image's log; a body over 16 KiB is 413 and
not kept; addresses are held only in nginx's memory to limit their rate (6 a minute, a burst of 10, and 60 a minute for the
host). **Corrected 2026-12-03 (VISIT-REPORT-REVIEW's B1: anyone could fill the host's disk, about 8.3 GB a day):** a body over
4 KiB is 413; a POST whose `Origin` is present and not the page's own host is 403; 2 a minute an address (a burst of 5) and 6
a minute for the host (a burst of 30); a body is kept only if it starts `{"schema":1,` (`{"schema":2,` from 2026-12-04, §8) and holds no control byte, so
`escape=json` at most doubles it. The worst case a day is about 71 MB (*derived* from the widest line measured, 8 228 bytes);
`deploy/README.md` §Visit reports has it and the operator's cap. Not built: rotation and retention, which are the operator's
(one file, emptied with `: >`, or capped by the README's cron line). **The address is still kept elsewhere** (N1): the image's own
access log keeps every page request's address and time, and on a host with few visitors a report's `at` can join it to a visit;
the report itself names no address. **Corrected:** nginx's
error log can still name an address for a refused request; the location lowers it to `crit`, which a 413 or 429 does not reach.

**Options.** (a) nginx on the web host, a `location = /telemetry` writing one log line per record; (b) a small
receiver process behind nginx; (c) the WebTransport session, a new FoD message the server logs; (d) a database.

* (c) is a wire change, and at hidden the session may already be closed or frozen; the exactness ADR refused it for the
  same reason (§5) (R). Rejected.
* (d): no network database is decided — the catalog's engine is the owner's open call
  ([`../ingest/design.md`](../ingest/design.md) §10, 4) (R). Telemetry should neither wait on that nor become the first
  network database; an append-only file of JSON lines is enough for a rate and a histogram, and loads into any engine
  later (I).
* (a) needs no new process. Stock nginx logs `$request_body` only where the body is read, which `return 204` does not
  do (I); a `proxy_pass` to a `location` of its own answering 204 reads it, `client_body_buffer_size` keeps it in
  memory, and `log_format … escape=json` with `$time_iso8601 $request_body` and **no `$remote_addr`** writes it (I,
  to verify in §5). Bodies over 4 KiB are refused (`client_max_body_size`). The log goes to a volume of its own.
* (b) is the way out if records need validation, or a body larger than nginx will buffer.

**Recommendation: (a)**, the file on a volume of its own, retention the operator's (*corrected 2026-12-03*: no rotation is built; the
README gives a cron line that keeps the newest 10 000 lines) (default
asked below). **Switching later:** (a) → (b) is one `proxy_pass` target; the page does not change.

## 5 · What it costs: the measurement owed, pre-registered

No number is claimed. The protocol, fixed before any run (`CLAUDE.md` §Measurement):

* **Variants, interleaved and order-balanced** (`lab/order.mjs`): `off` (no `telemetry` in the transport file), `off`
  again (the null control), `on` at p = 1 (reporter loaded, record sent). Same series, same cell, page reloaded per run.
* **Primary outcome, the page clock:** first exact frame and fill end, each per run. The claim "costs nothing
  measurable" holds if `on − off` sits inside the null control's spread and `on` is better or worse in no more rounds
  than chance; otherwise the difference is the cost, quoted as a latency (not also as a throughput).
* **Secondary:** main-thread time of the reporter (serialize + send, timed around the call, and the Chromium profiler at
  200 µs as the client ADR did); the import's bytes and its timing relative to the first exact paint; bytes per record
  (the log line's length, and `Content-Length`); requests per session.
* **Delivery:** fraction of sampled sessions whose record reaches the log, by how the page ends — tab closed, navigated,
  hidden then process killed, bfcache, phone screen lock — in Chromium, Firefox and WebKit. This is the number that
  says whether §2's rates are biased.
* **The network:** bytes per record × sessions a day × p, from the delivery runs; and the receiver's CPU at a burst
  rate, with the host's saturation stated and nothing claimed past it.
* **Cells:** unthrottled and 4× CPU throttle; a phone when the rig has one (`docs/devices.md`), else said.

## 6 · How the build changes

*Corrected 2026-12-03.* Built as (a): `client/viewer/telemetry.js` (named `visit-report.js` to 2026-12-06), imported by the viewer, inert until the user chooses. Two
departures from the text below: the host's offer is **a `GET /visit-report` answered 204**, asked once after the first picture,
not a field of the transport file (several scripts write that file, one per series; the offer is the web host's, so nginx
answers it); and `check_telemetry_absent.sh` is **kept as it is**, not renamed: it guards the lab's Tap in the transport bundles
and the WASM client, where the visit report is not (it is a page module reading values the page already holds), and it stays
true on this branch.

**Options.** (a) one build: the reporter ships, inert unless the transport file sets a rate and the draw hits; (b) a
separate telemetry build served to a sampled share. **What decides it:** what a sampled session measures must be the
product others run, and one artefact to deploy.

**Recommendation: (a).** A new module, `report.js` beside `viewer.js` (name to the glossary when built), imported by the viewer
only when sampled or on the first failure, and after the first exact paint, so it is never on the path it measures.
(b) would measure a different artefact and double the deploy. The rate rides the transport file, already read by the
page and written at server start (R, `deploy/server-start.sh`): `{"telemetry": {"rate": p, "url": "/telemetry"}}`
from a `TELEMETRY_RATE` variable, absent by default. No extra round trip, which every page-open lever is counted in
(R, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The session open).

**`client/scripts/check_telemetry_absent.sh` becomes two checks.** Its present job, the Tap absent from the default
bundles and WASM package, stays word for word, renamed `check_tap_absent.sh` so "telemetry" no longer means only the
lab. New, in the viewer's browser check: with no `telemetry` field, and with `rate: 0`, the page imports no
`report.js` and sends no request to the endpoint; at `rate: 1` it sends one record whose fields match §1's list
exactly, so a field added without this record's table fails the gate. **Switching later:** (a) → (b) is a build step;
the reverse would need a migration of every deployment.

## 7 · Privacy, consent, and turning it off

* **Off is the default and the absence of a field.** A deployment that never sets `TELEMETRY_RATE` serves a page that
  loads no reporter and sends nothing; `rate: 0` is the same. A deployment can also answer `/telemetry` with 404.
* **No personal data by construction** (§1): no UIDs, no names, no IP in the telemetry log, no stored identifier, no
  cookie (the deployment sets none today; beacons carry credentials, so one set later would ride along (I)).
* **Consent is the deployment's legal call, not this repository's** (I, not legal advice): operational records with no
  personal data and no stored identifier are the case most regimes treat lightly, but a hospital's policy decides. The
  repository's part is a page that can be told off, and this list of what is sent.
* **Global Privacy Control:** proposed that a page with `navigator.globalPrivacyControl === true` is never sampled
  (failures included); the owner's call below.
* The records are telemetry about the software, never evidence about a patient's care; a log line names no study.

## Open: the owner's

| question | default if not answered |
| --- | --- |
| p for a deployment that turns it on | 0.01, set per deployment |
| are failures sent from unsampled sessions | yes, when the rate field is present at all |
| retention of `visits.log` | the operator's; no rotation built (*corrected 2026-12-03*: was "30 days, rotated daily") |
| honour Global Privacy Control | yes, nothing sent |
| a per-frame stamp sample (§1 (c)) | no |
| the receiver: nginx log or a receiver process | nginx log |

## 8 · Telemetry, as built (2026-12-03; one step 2026-12-06)

**One thing, one name.** *Telemetry* is the counters of a visit: seen live in its panel, sent as its report. Until 2026-12-06 they were
two doors, `?metrics=1` (the panel) and the visit report; the owner (2026-12-04): "telemetry is one thing, turned on in one step … a
pop-up for a person, the address for automation". The receiver keeps its wire names (`/visit-report`, `VISIT_REPORTS`, `visits.log`):
a deployed host's configuration and log; renaming them is proposed for the next deploy change, not done.

**The address turns it on: `?telemetry=1`**, for automation and for the list's *telemetry* box. The report is sent as if *Send* had
been pressed, for that visit alone: no question, the kept choice neither read nor changed, and without waiting for the host's offer (a
hide before the offer's answer would lose the visit; a host that keeps no reports answers the beacon 404 and keeps nothing). **The panel
shows with it**: what the address sends is what the screen shows, and the panel timed as a tie on the fill and the first picture
(`docs/lines/client.md`, *The live metrics panel*); an automated run that wants no paint has no use for this address. Any other value is off.

**Without the address the user turns it on.** A host that keeps reports (`VISIT_REPORTS=1`) answers `GET /visit-report` with 204; the
page asks once, after the first picture, off the frame's path. Unchosen, a line at the foot asks *Send telemetry to this server when you
leave a page, from this browser from now on? It holds times, counts and the browser's kind: no picture, patient, study, name or address.
The telemetry box in the bar turns it off*, with *Send* and *Don't send*: one press settles it for good on this device, kept in
`localStorage` (`wt-pacs.telemetry`; a choice kept under the old key `wt-pacs.visit-report` is asked once more). The bar's *telemetry* box
is off one press away, and its press is kept. A host that answers anything else shows no question and no box. A browser that keeps no
storage asks on each visit. A person's *Send* shows no panel: nobody is shown it unasked.

**It is sent at each hide** (`visibilitychange` to hidden) while on, **and once a visit when the fill has ended** (the window's frames all
held) **and it is on**, at whichever comes last, so a *Send* kept on the device or pressed after the fill sends then (corrected 2026-12-06:
it read "as the fill ends, if on by then", and a kept *Send*, applied after the host's offer answers, missed a fill that ended first, 2 of 4
such visits in its review). Each is one `sendBeacon` of a JSON string (`text/plain`, no preflight), `sent` counting the sends of the visit, so the last line of a
`visit` is its fullest. The view's counts come from one poll of the view worker a second while on (a hide cannot wait on a worker), so
they are at most a second old (`view.at` says when); the send at the fill asks them afresh.

**The button** (*report ⤓*, the bar's right corner) saves the report so far as indented JSON, `telemetry-<visit>.json`, whether
or not sending is on; it opens nothing.

**What is in it** (`reportOf`, `client/viewer/telemetry.js`; its test fails on a field added without a row here). Times are whole ms
of the page's clock, `null` where not reached or not counted (never 0):

| field | unit | the question it answers |
| --- | --- | --- |
| `schema` | integer | which table reads the line: 3; a line of 2 (to 2026-12-06) has none of `by`, `series.fillFrames`, `allViewableMs`, `allExactMs`, and its `view.decodeMs` is one mean of every kind; a line of 1 (to 2026-12-04) also no `firstExactMs`, and its `firstPictureMs` is the first exact picture |
| `visit` | random UUID, per page load, in memory | which lines are one visit; two visits never link |
| `sent` | count | which send of the visit this is (0 in a download) |
| `by` | `user`/`address`/null | who turned it on: a person's choice or `?telemetry=1` (a lab run); null in a download while off |
| `openMs` | ms since the page's module ran | how long the visit had lasted |
| `series.frames`, `.codec` | count, `htj2k`/`av1` | how big a series, which decoder; never its name or UID, but on a host of several series these and `delivery` can tell which one a visit opened |
| `series.delivery`, `.client`, `.fill`, `.window` | `view`/`exact`/`level`, `ts`/`wasm`/`ws`, boolean, `release`/`v0` | which path the visit took |
| `series.fillFrames` | frames | how many frames the fill holds at once, null on demand: equal to `series.frames`, the visit loads the whole series and `fillMs` and `allViewableMs` are its times; smaller, the release loads by where the reader is, `fillMs` is the window's, and `allViewableMs` comes only from a reader who walked every slice |
| `firstPictureMs` | ms from the dial's issue | how fast the first picture came, whatever it is: the view, a resolution preview or an exact frame |
| `firstExactMs` | ms from the dial's issue | how fast the first exact frame came: on the view's delivery, the first *Lossless* press's, null without one; on the exact and level deliveries, the first whole exact frame (the status line's is the first exact or resolution preview) |
| `fillMs` | ms from the dial's issue | how fast the fill held its `fillFrames`, null on demand or unfinished |
| `allViewableMs` | ms from the dial's issue | when every slice had first had a picture, of any kind; from the view's last poll, null until then |
| `allExactMs` | ms from the dial's issue | when every slice had first had an exact frame (digest matched), the frames asked on request included; null until then, and on the view's delivery until every slice was asked lossless |
| `frames.received`, `.exact`, `.inexact`, `.unchecked`, `.routes` | counts | did every frame arrive and pass its digest, by which decode route |
| `losslessPresses` | count | how often the reader asked for the exact frame |
| `errors` | counts by code | what failed: the words before an error's first colon (`frame`, `connect`, `lossless`), never its text |
| `view.at` | ms since the page's module ran | how old the counts below are |
| `view.held`, `.window`, `.decodedAhead` | frames | how much of the window was ready |
| `view.cached`, `.cachedAhead`, `.fromCache` | frames | what the device's store kept and served |
| `view.downloadMs`, `.paintMs` | mean ms a frame | where a frame's time went |
| `view.decodeMs.view`, `.level`, `.exact` | mean ms a frame of that kind, null where none | a decode by kind: the AV1 view's frame, a resolution preview's level picture, an exact frame (the exact series' or one asked on request) |
| `view.bytes` | bytes | the coded bytes received |
| `view.rttMs`, `.packetsLost`, `.packetsSent` | ms, counts | the link, where the browser counts it (Chromium's WebTransport stats), else null |
| `device.engine`, `.major` | `chromium`/`firefox`/`webkit`, integer | which browser, to its major version only |
| `device.system`, `.mobile` | family, boolean | phone or desktop, which system family |
| `device.cores`, `.memoryGB`, `.link` | counts, GB, `4g`… | what the device had; memory and link where the browser says |
| `device.screen` | CSS px, ratio | the screen's size and density |
| `device.renderer` | `hardware`/`software` | painted on a GPU or not; never the renderer's name |

**Never in it**: pixels, any UID, the series' name or bundle, the page's or the transport's URL, the certificate's hash, the user
agent string, the renderer's name, an error's text, the address (the host's line is `{"at", "report"}` and nothing else).

**Where it is kept**: one line of `/reports/visits.log` (the `visit-reports` volume) a send, `{"at": ISO time, "report": the body as
a JSON string}`. Read with `jq -r .report /reports/visits.log | jq .`; emptied with `: > /reports/visits.log`.

**Measured** (`lab/visit-report/rows/`, 2026-12-03; one cloud container, 4 cores, headless Chromium 158, SwiftShader, loopback,
no throttle; a synthetic series of 256 copies of the contract's 16-bit grey frame; no phone, no real link, no Firefox or WebKit):

* **Off costs nothing and on ties** (`fill-1203.tsv`, 20 rounds, a Williams order of five arms): against the parent
  (`claude/eval-release` `c5b811b9b`), the median per-round difference in fill was A2 (the parent again) +21 ms [−6, +45], B (no
  host offer) +4 [−12, +16], K (offered, *Don't send*) +9 [−18, +20], S (*Send*, the 5 s poll running) +16 [−1, +42]; in first
  picture +10 [−7, +36], +2 [−16, +28], +7 [−26, +24], +18 [−7, +30] (95 % bootstrap). Every interval holds 0 and sits inside the A/A
  arm's spread: a tie at this host's resolution, about ±40 ms on fills of 334–356 ms; nothing finer is claimed. An earlier run
  (`fill-routed-1203.tsv`) showed +70 ms on K and S: the harness's (Playwright's request routing on every request), not the page's,
  and gone once the host offered for real (`fill-pre-1203.tsv`, a tie too, `dev-server.py` mutated during part of it).
* **The send's own work**, the report built and serialized, 66 µs a report in node (`cost-1203.txt`, not in a page), done at a
  hide, never on a frame's path. A report's line at the host: 914 bytes (`check-1203.txt`), inside the 4 KiB limit (16 KiB when measured) and the
  beacon's 64 KiB.
* **The path, through the template's nginx** (`check-1203.txt`, nginx 1.24 here, the image's is 1.29): the question only after the
  first picture and only where offered; nothing sent unchosen or turned off; one line a hide when on, holding none of the address,
  the series' name, the certificate's hash, the transport URL, the user agent or the renderer's name; the download indented; a
  host without `VISIT_REPORTS` 404 and no question; 413 over 16 KiB; a forged body with newlines one escaped line; a burst of 40
  from one address, 9 kept. Three mutants of the page and the receiver each fail it. *Re-run with the corrected receiver*
  (VISIT-REPORT-FIX, `check-1203-fix.txt`, same fixtures): 413 over 4 KiB; 403 for another site's or an opaque `Origin`; a body of
  control bytes or not a report answered 204 and not kept; a report with quotes and backslashes one escaped line; the widest kept
  line 8 228 bytes from a 4 096-byte body; a burst of 40 from one address, 1 kept; 120 from 60 addresses, 25 kept; 30 more from new addresses 30 s later, 3 kept.

**One step, re-checked** (`check-1206-telemetry.txt`, 2026-12-06; the same fixtures but 24 frames, nginx 1.24, the repository's
Chromium): everything above again on schema 3, and `?telemetry=1` on a host that keeps reports: no question, the panel shown, the box on;
one line as the fill ends with the page still visible (`by: address`, `sent` 1, `fillMs`, `allViewableMs`, `allExactMs`, `fillFrames` 24),
one more at the hide; the next visit in that browser without the address asks, and shows no panel. 45 of 45; the mutants of the page that
ask anyway, send nothing at the fill, keep the address's choice, or hide the panel each fail it (`mut-page-1206.txt`). **Timed against
its parent** (`fill-1206-telemetry.tsv`, 24 rounds of the same five arms, 256 frames, the parent `claude/release-2026-12-04` `abc59e2c7`;
*S* now polls once a second and sends at the fill): the median per-round difference in fill was A2 +8 ms [−23, +27], B +6 [−2, +15],
K +2 [−14, +26], S +3 [−30, +18]; in first picture +19 [−12, +26], +8 [−2, +26], +1 [−12, +12], +6 [−18, +29] (95 % bootstrap), on fills
of 366–378 ms: a tie at this host's resolution. The address's arm (the panel painted) was not timed here; the panel alone timed a tie
before. A fill of under 0.4 s sees at most one poll, so a longer fill's cost of the 1 s poll is not measured.

**The fill's send, re-checked after its correction** (`check-1206-fix.txt`, `mut-page-1206-fix.txt`, 2026-12-06, the same fixtures):
48 of 48. A *Send* pressed after the fill sends at the press, the page visible, and once more at the hide; a kept *Send* sends one line
while visible; turned off and on after the fill, nothing more. The parent's page fails the first two in two runs of two; the page's six
mutants each fail it. The largest report is now posted from its own loopback address: the page's three sends spend most of one
address's burst of five.

**What a send at a hide does not cover** (sources: Chrome for Developers, *Page Lifecycle API*, read 2026-12-06; quoted as fetched).
It names `visibilitychange` as firing when a user "switches apps on mobile operating systems", calls *hidden* "the last state change that's
reliably observable by developers" and advises to "consider the hidden state the last reliable time to save app and user data"; of a
discarded page, "No tasks, event callbacks, or JavaScript of any kind can run in this state"; and `unload` does not fire on "closing the
browser app from the app switcher". So (theory, not measured on a phone):

* **A phone's browser ended from the app switcher**: covered. The page is hidden when the switcher opens, before the swipe ends it.
* **A tab killed while visible** (a crash, the system ending the browser in the foreground): not covered; no event reaches the page. The
  send at the fill covers the delivery's times when the fill had ended; what came after it (presses, errors) is lost.
* **A host that answers late**: the beacon is the browser's to deliver after the page is gone, so a slow answer loses nothing once it
  is queued; a slow answer to the offer delayed the question, and a hide before it lost the visit, which the address no longer waits for.
* **A beacon refused** (over the keepalive budget) returns `false` and is not retried; a report of about 1 KB is far from 64 KiB.

The send at the fill costs one beacon a visit (a line of about 1 KB at the host) and is worth it: the fill's times are what the report is
for, and the kill while visible is the one end the hide misses.

Not measured: delivery by how a page ends (§5's table: tab closed, bfcache, a phone's screen lock) on each engine; a phone; the
receiver's CPU at a burst (REPORT-VERDICT-2 measured NGINX at 1.31–1.45 % of a core at 100 a second, `claude/report-arms`,
with its own fixtures).

## 9 · The link record: a visit joined to the server's path (proposed 2026-12-06)

A real link is judged from each visit: what the page knows (§8's report) and what only the server sees of the path. Chromium
keeps no WebTransport `getStats` (R: `client/transport/ts/session.ts`, `link()`), so on a Chromium phone `view.rttMs` and the
loss counts are null and **the server's lines are the link's only RTT, loss and congestion window**. Until now a round joined
the two by order, a server's k-th session to the k-th visit at its port (R: `lab/phone/losses.py`), with `--orphan` for the
sessions no visit opened.

**The join is the visit.** With `?telemetry=1` the page dials with `visit=<its UUID>` on the session URL (`dialUrl`,
`client/viewer/telemetry.js`), the exact downloader too, and a re-dial to the transport file's address keeps it
(`followTransportFile`, `client/transport/downloader.js`). The server takes it only as a UUID (`visit_of`, else none, so no
text from the URL reaches the `session path` line or a path row; the `session refused` line logs the URL whole, as it did before;
*corrected 2026-12-06*: it read "no text from the URL reaches a log") and writes it on two lines it already had:

| line | build, switch | when | carries |
| --- | --- | --- | --- |
| `session path` (log, INFO) | every build | once, as the session ends | `visit`, `rtt_us`, `cwnd`, `sent`, `lost`, `congestion_events`, `mtu` |
| path row (`WTPACS_PATH_TELEMETRY_PATH`, JSON lines) | `--features telemetry`, `WTPACS_PATH_TELEMETRY=1` | every `WTPACS_PATH_TELEMETRY_MS` (100 in a round) | `visit`, `rtt_us`, `min_rtt_us`, `cwnd`, `lost_packets`, `congestion_events`, `t_ms` |

**On in a round, off in a comparison.** A round runs the telemetry build with path rows on and the page at `?telemetry=1`; a
comparison leaves path rows off and counts the page's clock alone (the comparison rule above). A person's *Send* names no visit
on the URL: it is chosen after the first dial, and a person's sessions stay unjoined to the server's lines.

**What each open transport question reads from it** (I; the questions are `docs/transport/design.md` §Open):

| question | the client's half (§8) | the server's half, by `visit` |
| --- | --- | --- |
| is loss congestive or radio (the controller) | `fillMs`, `series.delivery` | path rows: `rtt_us - min_rtt_us` rising before each `lost_packets` step, the rule of `transport-conclusions.md` §1 |
| the WebSocket as default, fallback or race | `series.client`, `errors.connect`, `firstPictureMs` | a visit with `errors.connect` and no `session path` line: refused, if a `session refused` line's `url` holds its visit; else its packets never reached the server (a UDP failure) or its handshake failed (a pinned hash stale after a restart, TLS, ALPN), which the server logs as an unnamed `session ended` warning, before the URL is read. Those two are told apart only by time: no such warning while the visit dialled, a UDP failure; one, either. The report cannot tell the three apart: it keeps `connect`, never the error's text (§8), though its text differs in headless Chromium: a stale pin read `Opening handshake failed.`, a refused series `Connection lost.` (measured 2026-12-06, `rows/check-1206-link-record-fix.txt`; a lost path not tried). *Corrected 2026-12-06*: it read "a visit with `errors.connect` and none never reached the server" |
| which delivery on which link | `series.delivery`, `fillMs`, `view.bytes` (goodput = bytes / `fillMs`, derived) | `rtt_us`, `cwnd`, loss, against the crossovers of `docs/design/delivery.md` §1 |

**Not in it.** The controller's trace (`WTPACS_CC_TRACE`, `WTPACS_LOSS_TRACE`) counts its own connections and is not joined; a raw
QUIC session (the native client) and a WebSocket session name no visit and have no QUIC path line respectively; a visit opened
without the address. **It removes nothing yet**: the order join of `lab/phone/losses.py` can go once a round has been recorded
with visits (the rows of 2026-12-04 were not). **The URL's one more key** changes nothing a server does (R: `store_for` reads
the path and `digest`, `parse_opening_ask` reads `ask`), so a server without it ignores it; a key on the session URL is still the
wire's, so it is the owner's to keep. Checked by `a_visit_is_taken_only_as_a_uuid` (server), the page's `dialUrl` test, the
contract's re-dial after a restart, and `lab/visit-report/check.mjs` end to end (measured 2026-12-06, headless Chromium, loopback,
nginx 1.24, the grey 24-frame series: the `session path` line of the `?telemetry=1` visit names the report's `visit`, the three
sessions before it name none; `rows/check-1206-link-record.txt`; a dial with a wrong pinned hash leaves an unnamed `session ended`
warning and no line naming its visit, and a refused series' line holds its visit in its `url`, `rows/check-1206-link-record-fix.txt`; the page dialling without it fails that line,
`-mutant.txt`). **Off, it ties its parent** (measured 2026-12-06, `lab/visit-report/fill.sh` against `9e3e25166`, 12 rounds
interleaved, 256 grey frames, the same host and fixtures): fill B − A −4 ms [−17, +16], first picture +2 [−14, +34], inside the A/A
arm's +5 [−24, +29] and +19 [−10, +36] (`rows/fill-1206-link-record.*`); both arms ran this branch's server, so only the page and
downloader are compared, and no arm dials with a visit. Not yet run in a round, on a phone or on a real link; the path rows'
`visit` is read, not run.
