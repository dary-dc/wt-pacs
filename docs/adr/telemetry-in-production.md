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
| retention of `visits.log` | the operator's; no rotation built (*corrected 2026-12-03*: was "30 days, rotated daily"; *2026-12-18*: every user's report kept, §9 proposes how) |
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
| `series.delivery`, `.client`, `.preset` | `view`/`exact`/`level`, `ts`/`wasm`/`ws`, `on-demand`/`nearby`/`wider`/`whole-series` | which path the visit took (`window` and `read-ahead` before 2026-12-16); `.preset` replaced `.fill` (boolean) and `.window` (`release`/`v0`) on 2026-12-11 under the same schema 2 (VIEW-DK-BUILD), kept in schema 3 |
| `series.fillFrames` | frames | how many frames the fill holds at once, null under `on-demand`: equal to `series.frames`, the visit loads the whole series and `fillMs` and `allViewableMs` are its times; smaller, the page loads by where the reader is, `fillMs` is the window's, and `allViewableMs` comes only from a reader who walked every slice |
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

## 9 · Keeping every report: storage, the copy off the host, reading, feedback (proposed 2026-12-18, nothing built)

**Decided (the owner, 2026-12-18):** every report a user sends is kept and used to improve the product; losing a host must not
lose them; automated visits are not kept, and the team's visits are marked (the marking is the report's, a later row). Nothing in
this section is built: the owner reads it first. Marks as above: **(S)** a source, quoted, with its page's date; **(R)** read in
this repository; **(I)** inference or derived arithmetic, unmeasured.

**What contradicts the decision today (R).** `deploy/README.md` §Visit reports gives the operator a cron line that keeps the newest
10 000 lines once a day: past that it drops users' reports. And the receiver's host-wide limit, 6 lines a minute with a burst of
30, refuses (429) whatever comes past it, a user's report included; a visit sends one line per hide and one at the fill (§8), so at
two or three lines a visit about two or three visits leaving a minute fill it (I). Both are named in *Open* below.

```text
 page ─ beacon ─▶ nginx /visit-report ─ kept? ─▶ visits.log (today's file, append-only)  ── the record
                                                     │ at midnight: renamed visits-<date>.log, nginx reopens, then the closed file copied once
                                                     │ every 15 min: today's file copied to a far file named by today's date
                                                     ▼
                                       off-host copy (the operator's: another machine or a bucket)  ── the record's copy
                                                     │ a script, any time, from either side
                                                     ▼
                                       reports.db (SQLite, one row a visit)  ── built to be read, thrown away and built again
```

### 9.1 The record

**Options, simplest first.** (a) Today's append-only file of JSON lines stays the record; a SQLite file is built from it to read.
(b) A receiver process writes SQLite, and the database is the record.

* (b) costs two processes the operator runs and keeps running: a receiver behind nginx (§4 (b)), and, to copy the record off the
  host, Litestream as a second (9.2 (b)). It needs no migration: a receiver that writes each report's raw JSON text into
  `line(at, report)`, the table 9.4 reads, has no per-field schema (I). SQLite takes one writer at a time — *"SQLite supports an
  unlimited number of simultaneous readers, but it will only allow one writer at any instant in time"* (S, sqlite.org/whentouse.html,
  updated 2025-05-31) — which at 6 lines a minute is no constraint (I). What it buys is the loss bound: about a second, against (a)'s
  15 minutes (9.2).
* (a) changes nothing on the write path. SQLite reads JSON as it comes: *"The JSON functions and operators are built into SQLite by
  default, as of SQLite version 3.38.0 (2022-02-22)"* (S, sqlite.org/json1.html, updated 2026-11-18), and the page names this use:
  *"Raw data can be imported from CSV files, then that data can be sliced and diced to generate a myriad of summary reports"* (S,
  whentouse.html). A database built from the lines can always be built again, under any later schema (I).

**Recommendation: (a).** The lines are the record; `reports.db` is a reading copy. (a) adds no process and no daemon to the host and
changes nothing on the write path; (b) adds two, for a loss bound of a second instead of 15 minutes. At 6 lines a minute, 15 minutes
is at most 120 reports (9.2), so the second process is not worth its running yet (I); the owner chooses on that trade (Open below).
**Decides it:** the loss accepted when a host dies (9.2), and whether the reading copy is ever needed before a full rebuild finishes:
a year of the host's worst case is about 26 GB at 8.2 kB a line (derived: 71 MB × 365), about 3 GB at 1 KB a line (derived, 9.3),
so a rebuild is minutes, not hours (I, not measured).

### 9.2 The copy off the host, and what a dead host loses

**Options, simplest first, each with what it needs on a small host and what it loses.**

| option | needs on the host | lost when the host dies | rules it out |
| --- | --- | --- | --- |
| (a) a file copied on a schedule | a timer (cron) and a copy tool with a key to the other side; no daemon | the lines since the last copy: at a 15-minute copy and the host's limit, at most 120 lines (derived: 6 × 15 + the burst of 30) | nothing |
| (b) SQLite streamed to a replica (Litestream) | SQLite as the record (9.1 (b)) and one more process, a bucket or SFTP server off the host | about a second: *"Frequency in which frames are pushed to the replica. Defaults to `1s`"* (S, litestream.io/reference/config, undated, read 2026-12-18) | two processes to run and keep running: the receiver that makes SQLite the record (9.1 (b)) and Litestream; allowed, not proposed (9.1) |
| (c) a replicated SQLite (rqlite) | three hosts: *"With a 3-node cluster, it can tolerate the failure of a single node, including the Leader"* (S, rqlite.io general guidelines, modified 2026-11-23) | none acknowledged by a quorum (I) | three hosts the operator must run, for 6 lines a minute; not the only option, so allowed, but not proposed |

Litestream's model, for the record: *"It runs as a separate background process and continuously copies write-ahead log pages from
disk to a replica"* (S, litestream.io/how-it-works, undated, read 2026-12-18); *"The `restore` command recovers a database from a
replica"* (S, litestream.io/reference/restore). It is the right tool if the record ever becomes SQLite.

**How (a) is copied without tearing or skipping a file (I unless marked).** One script under one lock runs every 15 minutes; on its
first run of a new UTC day (at 00:00) it rotates the log first, then copies today's file. Today's file only grows, which is the case
rsync's append mode is for: *"This special copy mode is only applicable to update files that are known to be growing larger"*, and it
*"can be dangerous if you aren't 100% sure that all the files in the transfer are shared, growing files"* (S, rsync(1),
download.samba.org, dated 4 Nov 2026, read 2026-12-18). The same paragraph says why the far file's name matters: *"Rsync skips any
files that exist on the receiving side that are not shorter than the associated file on the sending side"* (S, ibid.). So `visits.log`
is copied with `--append-verify`, which checks the whole file, to a far file named by today's UTC date, `visits-<today>.log`: the far
file is always the same day's, never longer than the sender's, and only grows. A far file named `visits.log` would keep yesterday's,
longer than today's new one, and today's would be skipped until it outgrew it — on a quieter day, never (derived from the quoted
rule; rsync not run here).

*The rotation, in this order, the 15-minute copy not running during it (the same lock):* (1) `visits.log` renamed
`visits-<yesterday>.log`; (2) nginx told to reopen its logs (signal USR1); (3) a few seconds later, the closed file copied once, whole
and without append mode, to its far file of the same name, and its digest compared on both sides; then today's copy. nginx's control
page gives (1) and (2)'s order and when the old file is free: *"In order to rotate log files, they need to be renamed first. After that
USR1 signal should be sent to the master process."*; *"Worker processes also open new files and close old files right away. As a
result, old files are almost immediately available for post processing, such as compression."* (S, nginx.org/en/docs/control.html,
last modified 2026-12-15, read 2026-12-18). Until a worker reopens it keeps writing to the renamed file (I: an open descriptor
follows the file), so a copy before (2) would miss the day's last lines for good; "almost immediately" is not a bound, hence the few
seconds (I, not measured). nginx writes unbuffered here, no `buffer=` is set (R). A closed day file never changes after (3), so it is
not copied again. A copy of a SQLite file is not this simple: *"The backup
copy then might contain some old and some new content, and thus be corrupt"* (S, sqlite.org/howtocorrupt.html, updated
2026-04-13); `reports.db` is never copied, it is built again (9.1).

**Recommendation: (a)** every 15 minutes, to a place the operator owns off the host (a second machine over SSH, or a bucket). The
interval is the operator's: it is the loss bound. **Decides it:** whether losing at most 15 minutes of reports when a host dies is
acceptable; if not, (b) with the record moved to SQLite, accepting its two processes (9.1 (b)).

### 9.3 Growth: what bounds the disk without losing a user's report

Nothing is trimmed and anyone can post, so the bound is on what is admitted, not on what is kept (I).

* **Today's admission (R, §4):** at most 4 KiB a body, a known schema prefix, no control byte, 2 a minute an address, 6 a minute in
  all. Worst case 71 MB a day, about 26 GB a year (derived); real reports at the limit about 8 MB a day, about 3 GB a year (derived).
* **Automated visits not kept (proposed):** the report's first fields are written in a fixed order (`reportOf`,
  `client/viewer/telemetry.js`: `schema`, `visit`, `sent`, `by`) (R), so the receiver's keep test can require `"by":"user"` as well
  as the schema prefix: one pattern in the existing map, and a `?telemetry=1` visit is answered 204 and not kept (I). A poster can
  still write `"by":"user"`; this drops our automation, not an attacker.
* **Closed day files compressed** after they are copied, on both sides (I: JSON lines of repeated keys compress well; not measured).
* **The disk watched, not trimmed:** when the reports' volume passes a threshold the operator sets, the receiver answers the offer
  404 (the page then asks nobody and sends nothing, §8) instead of filling the disk the PACS shares (I).
* **What the limit costs:** a flood at the host's rate takes every admitted slot, and a user's report sent then is refused (429) and
  lost: the limit protects the disk at the price of real reports under attack (I). A token the page carries from the server raises the
  bar only for blind posters, not for one who loads the page; not proposed.

**Recommendation:** keep the admission limits; drop automated visits at the keep test; compress closed files; watch the disk and
close the offer before it fills; remove the README's 10 000-line cron. **Decides it:** the host-wide rate against real traffic
(Open below). The 429s are counted nowhere today: the location logs only kept lines (`if=$visit_kept`, R); counting them needs a
second `access_log` there with the status and time and no address (I).

### 9.4 Reading it

**The questions first** (from §8's table and the owner's 12-18 decision): how long readers wait for the first picture, the first exact
frame and the fill, by device (`device.engine`, `.mobile`, `.renderer`) and by link (`view.rttMs`, `device.link`); which path a visit
took (`series.delivery`, `.client`, `.preset`) and how its waits differ; how often a frame fails its digest or an error is counted;
how readers move through a series and where they wait (the steps and their waits, once the report carries them); every answer with
the team's visits apart.

**Then the queries (I, nothing built).** One row a visit is the line with the highest `sent` (§8: the last line of a visit is its
fullest):

```sql
CREATE TABLE line(at TEXT, report TEXT);  -- per log line l of every visits-*.log: l->>'$.at', l->>'$.report'
CREATE VIEW visit AS
  SELECT report->>'$.visit' AS visit, max(report->>'$.sent') AS sent, report
  FROM line GROUP BY visit;                                     -- SQLite takes the bare column from the max row
SELECT report->>'$.device.engine' AS engine, report->>'$.device.mobile' AS mobile,
       count(*), avg(report->>'$.firstPictureMs')
FROM visit GROUP BY engine, mobile;
```

*Checked 2026-12-18 on SQLite 3.53.1 (Python's module) with five synthetic lines of two visits:* the view keeps each visit's
highest-`sent` line and the grouping averages those; nothing real was read. `report` is the log line's `report` field unwrapped: the
log stores it as a JSON string (`log_format visit_report`, `deploy/nginx/wt-pacs.conf.template`, R), and loaded whole the view's
values are all NULL (measured 2026-12-18, SQLite 3.53.1, six synthetic lines of three visits in the log's own format: unwrapped,
each visit's highest `sent` kept, 10 over 9; whole, one row of NULLs). A median wants a window function or the rows read out; that is the reader's choice, not the store's. The team's visits are a
`WHERE` on the field that marks them; until it exists they cannot be told apart and every answer says so.

### 9.5 A feedback form beside the list's options

**Options, simplest first.** (a) Optional text only, posted like a report (a schema of its own, the visit's random id with it so the
two join, a body of a few KiB), kept in the same file, under the same limits. (b) Text and attachments (a screenshot, a file).

* **(a) still holds whatever a person types**, a patient's name included: the form says plainly not to, and the text is treated as
  possibly personal (9.6). Anyone can post to it as to the receiver; the same admission bounds it (9.3) (I).
* **(b): an attachment can hold a patient's picture and name**, so the store would hold patient data, and a public upload is a disk
  and malware door. OWASP's file-upload page asks for what this deployment has none of: *"The user should be a registered user, or an
  identifiable user"*; *"Store the files on a different server. If that's not possible, store them outside of the webroot"*; *"The
  application should set proper size limits for the upload service in order to protect the file storage capacity"*; *"List allowed
  extensions"* (S, cheatsheetseries.owasp.org File Upload Cheat Sheet, undated, read 2026-12-18). So (b) needs, at least: a login in
  front of the form, a size and type limit, storage off the web root, encrypted at rest, access to it limited and logged, and a
  retention short enough for patient data (I).

**Recommendation: (a)**, text alone, optional, beside the list's options. (b) waits on a login the deployment does not have.

### 9.6 How long reports are kept, and how one is removed

* **What identifies a report (R, §8, §4 N1):** no name, address or stored identifier; `visit` is a random id held in memory for one
  page load. A person can find their report only through the id in a report they downloaded (`telemetry-<visit>.json`). On a host
  with few visitors the image's access log can join a report's `at` to an address (§4); feedback text may name anyone (9.5).
* **Removal (proposed):** by visit id, on request. The operator removes that visit's lines from the day file and from its off-host
  copy (a closed file is rewritten once, and its digest recorded again), and rebuilds `reports.db` (9.1). A request without an id can
  be served only by time and device, approximately: said so to the person (I).
* **How long:** the owner's 12-18 decision keeps every report; a period is still owed. EU data-protection law's storage-limitation
  and erasure articles are the reference a hospital's policy will read; their text could not be fetched from EUR-Lex from this
  container on 2026-12-18 and is not quoted here (unsourced: it is named, not relied on). **Options:** (i) kept for the product's life;
  (ii) a stated period, say two years, then deleted with its copies; (iii) reports kept, feedback text two years, then deleted with
  its copies. **Proposed: (iii)** — the reports name no one by construction; the text may.

### Open, for the owner

| question | options | what decides it | default if not answered |
| --- | --- | --- | --- |
| the host-wide rate | 6 a minute (today); higher, with the disk watch as the bound | real visits leaving a minute against the 429s counted | 6 a minute, the 429s counted |
| the copy's interval and place | 15 min; shorter; streamed (9.2 (b)) | the loss accepted when a host dies | 15 min, off-host, the operator's |
| how long reports and feedback are kept | 9.6 (i)–(iii) | the deployment's policy | (iii) |
| attachments on the form | none; behind a login | a login in the deployment | none |
