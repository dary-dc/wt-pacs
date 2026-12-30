# ADR: client telemetry in production, the visit report

**Status:** proposed 2026-10-24; **built 2026-12-03 as the visit report** (§8), by the user's choice in place of sampling; **received and kept by the server, not nginx, since 2026-12-24** (§10, the owner's yes; built §10.7)
(the owner, 2026-12-03: "for a user who turned it on, a report of the visit goes to the server and is kept there; a small
button lets the user download their report; nobody is shown it unasked"), on `claude/visit-report`; **one thing in one step 2026-12-06**
(§8: the live panel and the report are *telemetry*, `?telemetry=1` turns both on with no question) ·
**Tags:** telemetry, client, deploy, privacy  
**The recorders, product code off by default since 2026-12-22 (the owner):** [`telemetry-instrument-clients-from-outside.md`](telemetry-instrument-clients-from-outside.md)
(the Tap) and [`telemetry-server-pipeline.md`](telemetry-server-pipeline.md). **Reporting of exactness failures:**
this record proposes the transport and the receiver that [`exactness-in-production.md`](exactness-in-production.md) §5
left open; its fields stay §5's.

The owner, 2026-10-23: client telemetry is for production too, sampled. "The default build carries no telemetry"
describes today's build, not a rule. The comparison rule stands: **the page clock, measured by the client, is what
counts**. Marks: **(S)** a source, **(R)** read in this repository, **(I)** this record's inference, to be checked.

Why an ADR, and a new one: `docs/adr/` holds one record per decision, and both telemetry records decide the lab's
instruments. This one puts code in the product page and a receiver in the deployment — structural, a new decision.

## 0 · What exists, read first

*Corrected from the row's brief.* `client/record` moved to `lab/client-telemetry/` in
row 264, `de81c89` (R), and back to [`client/telemetry/`](../../client/telemetry/) on 2026-12-22, product code off by default (the owner). That recorder, the Tap, does **not** hold dial, first exact frame, fill end or decode times: it patches
`WebTransport` and stamps each asked frame's wire stages (`queue`, `serve_plus_path`, `transfer`, `deliver`), with
`decode_us` and `paint_us` always `null` (R, `client/telemetry/types.ts`). The page-clock milestones are already
**in the product**, kept for the status line and handed to a lab harness through `lab.finished` (R):

| milestone | where it is kept today |
| --- | --- |
| first exact frame painted | `firstShownMs`, `client/viewer/viewer.js` (from `issuedAt`) |
| fill end, every frame here | `fillMs`, same file |
| per frame: ask, last byte, dispatched, decode start and end | `stamps`, `client/transport/downloader.js` and `client/decode/decoder.js` |
| frames checked, by decoder path: exact, not, unchecked; the rescued (`mismatchOn`) | `stats().exact`, `client/transport/consumer.js`; `seen`, `viewer.js` |
| resumes, recycles | `telemetry()`'s `resumedAt`, `recycledAt` (`stats()` until 2026-12-22) |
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

**Recommendation: (a), a JSON string body (`text/plain`, safelisted, so no preflight), same origin, one record ≤ 4 KiB** (*corrected 2026-12-18*: ≤ 16 KiB since schema 4 carries the reader's steps, §8)
(I: §1's record is a few hundred bytes); sent on `visibilitychange` to hidden, a later hide sending only what changed
(a sequence number joins them); an exactness failure sent at once. `pagehide` as a second trigger only where
`visibilitychange` is not fired (I: older WebKit). A `false` return is counted, not retried. No batching across page
loads, since nothing is stored. (b) is the fallback where `sendBeacon` is absent: the same budget, a response the page
can ignore. The viewer's CSP already allows it: `connect-src 'self'` covers both (R, `deploy/nginx/wt-pacs.conf.template`).

**Switching later:** one call site; (c) can replace the hide handler where it ships without changing the receiver.

## 4 · Who receives it, and where it is kept

*Superseded 2026-12-24 by §10: the server receives and keeps the report; nginx's receiver below is removed (§10.7).*

*Built 2026-12-03 as recommended, (a)*, in `deploy/nginx/visit-report.conf`, which the entrypoint adds unless `VISIT_REPORTS=0` (*corrected 2026-12-18*: was under `VISIT_REPORTS=1`, off by default)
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

**Corrected 2026-12-23: no hop.** Until then the `proxy_pass` went to `127.0.0.1:8765`, nginx calling itself over TCP; a
host whose nginx has a network stack of its own may not reach that address (*not known*: no such host tried), another site
may hold the port, and with the hop unmade nginx still starts, still answers `GET /visit-report` 204 (the page offers reports)
and answers each POST 502, keeping none (*measured*, 1.31.11). nginx's documentation, verbatim: `$request_body` "The variable's
value is made available in locations processed by the proxy_pass, fastcgi_pass, uwsgi_pass, and scgi_pass directives when
the request body was read to a memory buffer"; of `upstream`'s `down`: "marks the server as permanently unavailable". The
receiver now `proxy_pass`es to `upstream visit_report_body { server 127.0.0.1:9 down; }`: the proxy reads the body before
it picks a server (`ngx_http_proxy_handler`: `rc = ngx_http_read_client_request_body(r, ngx_http_upstream_init);`, 1.24.0 and
1.31.11), finds none live and answers 502 without a connection (its "no live upstreams" is logged at `error`, under the location's `crit`), and `error_page 502 =204 @visit_report_kept` logs
the line there. Tried first and refused, *measured* on 1.24.0, 1.28.3 and 1.31.11: the same hop over a unix socket works and
survives a reload, but nginx makes the socket `rw-rw-rw-` (any local user may connect) and leaves the file behind when killed,
after which it does not start ("bind() … failed (98: Address already in use)", "still could not bind()"); on a host
whose nginx serves other sites, every site. Not used: `client_body_early_read` (nginx 1.31.5, server-wide body settings, so
`return 204` keeps the body): it works on 1.31.11, and 1.28.3 refuses it ("unknown directive"). The new form, today's form
and the mutant that never reads the body, through the template on 1.24.0, 1.28.3 (no HTTP/2) and 1.31.11
(`lab/visit-report/receiver.sh`, removed 2026-12-24 with the receiver (§10.7), built from nginx.org's sources in a Linux container): both forms keep a user's and a team's
report, not an automated one, refuse another site's POST (403) and a body over 16 KiB (413), keep a body of 16 KiB, admit 6 at
once from an address and 31 from the host, keep after a reload and in the new file after a rotation; the mutant keeps none.
One report over HTTP/2 and TLS on 1.31.11 is kept. A build without the proxy module refuses the configuration, as it refused
today's ("unknown directive \"proxy_pass\""). Rows: [`lab/visit-report/rows/receiver/`](../../lab/visit-report/rows/receiver/).
Not run: the image, the gate's compose step and Chromium; nothing on a host.

**Options.** (a) nginx on the web host, a `location = /telemetry` writing one log line per record; (b) a small
receiver process behind nginx; (c) the WebTransport session, a new FoD message the server logs; (d) a database.

* (c) is a wire change, and at hidden the session may already be closed or frozen; the exactness ADR refused it for the
  same reason (§5) (R). Rejected.
* (d): no network database is decided — the catalog's engine is the owner's open call
  ([`../ingest/design.md`](../ingest/design.md) §10, 4) (R). Telemetry should neither wait on that nor become the first
  network database; an append-only file of JSON lines is enough for a rate and a histogram, and loads into any engine
  later (I).
* (a) needs no new process. Stock nginx logs `$request_body` only where the body is read, which `return 204` does not
  do (I); a `proxy_pass` to a `location` of its own answering 204 reads it (*corrected 2026-12-23*: to an upstream with no live server, above), `client_body_buffer_size` keeps it in
  memory, and `log_format … escape=json` with `$time_iso8601 $request_body` and **no `$remote_addr`** writes it (I,
  to verify in §5). Bodies over 4 KiB are refused (`client_max_body_size`). The log goes to a volume of its own.
* (b) is the way out if records need validation, or a body larger than nginx will buffer.

**Recommendation: (a)**, the file on a volume of its own, retention the operator's (*corrected 2026-12-03*: no rotation is built; the
README gave a cron line that kept the newest 10 000 lines; *corrected 2026-12-18*: it is gone, the log grows until the operator moves
it, `deploy/README.md` §Visit reports) (default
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
* **The client's telemetry has one switch, the user's yes** (the owner, 2026-12-18): whoever turns it on has their report kept, with
  no second setting to know about; a deployment that wants no reports sets `VISIT_REPORTS=0` and the page offers none (§8).
* **No personal data by construction** (§1): no UIDs, no names, no IP in the telemetry log, no stored identifier, no
  cookie (the deployment sets none today; beacons carry credentials, so one set later would ride along (I)).
* **Consent is the deployment's legal call, not this repository's** (I, not legal advice): operational records with no
  personal data and no stored identifier are the case most regimes treat lightly, but a hospital's policy decides. The
  repository's part is a page that can be told off, and this list of what is sent.
* **Global Privacy Control:** proposed that a page with `navigator.globalPrivacyControl === true` is never sampled
  (failures included); the owner's call below.
* The records are telemetry about the software, never evidence about a patient's care; a log line names no study.
* **A report that holds more than the words named asks everyone again** (the owner, 2026-12-24, for the breaks of schema 6:
  when the connection ended or changed, why as the page saw it, and its type): new words and a new key, a *Send* under the old words
  asked again and sending nothing until answered, a *Don't send* standing (§8). Before it, the default was not to ask again.

## Open: the owner's

| question | default if not answered |
| --- | --- |
| p for a deployment that turns it on | 0.01, set per deployment (*answered 2026-12-18*: no sampling, the reader's yes is the one switch, §7) |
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
The bar's *telemetry* box, which says the visit is sent, shows only once the host's offer answers 204; any other answer stops the
sending and leaves the panel alone (2026-12-18: before, the box showed ticked and each report was answered 404 and lost). The list's
*telemetry* box is offered on the same answer, asked as the list is drawn, never before it: a host that keeps no reports shows none.

**Without the address the user turns it on.** A host that keeps reports (unless `VISIT_REPORTS=0`; *corrected 2026-12-18*: was only at `VISIT_REPORTS=1`) answers `GET /visit-report` with 204; the
page asks once, after the first picture, off the frame's path. Unchosen, a line at the foot asks *Send telemetry to this server when you
leave a page, from this browser from now on? It holds times, counts, how you moved through the slices, when the connection broke or
changed and whether it was Wi-Fi, mobile or another kind, and the browser's kind: no picture, patient, study, name or address. The
telemetry box in the bar turns it off*, with *Send* and *Don't send*: one press settles it for good on this device, kept in
`localStorage` (`wt-pacs.telemetry-breaks`). A choice made under earlier words is read so: a *Send* kept under `wt-pacs.telemetry-steps`
(2026-12-18 to 2026-12-24), whose words named no breaks, or under `wt-pacs.telemetry`, whose words named no steps, is asked again and
sends nothing until answered, and a *Don't send* under either stands (2026-12-24, §7; the steps' rule since 2026-12-18); one
kept under the older key `wt-pacs.visit-report` is asked again, as it was since 2026-12-06. The bar's *telemetry* box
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
| `schema` | integer | which table reads the line: 8; a line of 7 (to 2026-12-30, and on every branch without `claude/wider-and-whole-removal`) also has `view.cachedAhead`, and `.preset` may be `wider` or `whole-series`; a line of 6 (to 2026-12-25) has steps of three, without `where`; a line of 5 (2026-12-24) has none of `breaks`, `breaksLeftOut`; a line of 4 (to 2026-12-24) has no `memory` either; a line of 3 (to 2026-12-18) has none of `from`, `steps`, `stepsLeftOut`, `view.decodedBehind`, `view.cacheQueuePeak`, `view.linkFrames`; a line of 2 (to 2026-12-06) has none of `by`, `series.fillFrames`, `allViewableMs`, `allExactMs`, and its `view.decodeMs` is one mean of every kind; a line of 1 (to 2026-12-04) also no `firstExactMs`, and its `firstPictureMs` is the first exact picture |
| `from` | `user`/`team`/`automated` | who the visit is from: `automated` where a WebDriver drives the browser (`navigator.webdriver`), `team` on a device marked once by `?team=1` (kept in `localStorage` as `wt-pacs.team`, unmarked by `?team=0`), else `user`; second in the line, so the receiver reads it; an automated visit is not kept |
| `visit` | random UUID, per page load, in memory | which lines are one visit; two visits never link |
| `sent` | count | which send of the visit this is (0 in a download) |
| `by` | `user`/`address`/null | who turned it on: a person's choice or `?telemetry=1` (a lab run); null in a download while off |
| `openMs` | ms since the page's module ran | how long the visit had lasted |
| `series.frames`, `.codec` | count, `htj2k`/`av1` | how big a series, which decoder; never its name or UID, but on a host of several series these and `delivery` can tell which one a visit opened |
| `series.delivery`, `.client`, `.preset` | `view`/`exact`/`level`, `ts`/`wasm`/`ws`, `on-demand`/`nearby` | which path the visit took (`window` and `read-ahead` before 2026-12-16); `.preset` replaced `.fill` (boolean) and `.window` (`release`/`v0`) on 2026-12-11 under the same schema 2 (VIEW-DK-BUILD), kept in schema 3 |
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
| `view.decodedBehind` | frames | how many frames in a row behind the reader, against the reading direction, were decoded: what a turn finds ready |
| `view.cached`, `.fromCache` | frames | what the device's store kept and served |
| `view.cacheQueuePeak` | bytes | the most coded bytes ever waiting for their write to the device's store: how near the store's writes came to the memory beside the view (`docs/client/evidence/ask-model.md` §12.12) |
| `view.downloadMs`, `.paintMs` | mean ms a frame | where a frame's time went |
| `view.decodeMs.view`, `.level`, `.exact` | mean ms a frame of that kind, null where none | a decode by kind: the AV1 view's frame, a resolution preview's level picture, an exact frame (the exact series' or one asked on request) |
| `view.bytes` | bytes | the coded bytes received |
| `view.linkFrames` | frames | the frames that came over the link, a frame asked again counted again, the store's reads not: against `frames.received`, how often a frame let go was fetched again |
| `view.linkOwed` | frames | the frames asked of the link whose bytes have not come, at the report's `view.at`: what the network still owes; absent (read as null) from a line of 5 written before 2026-12-25 |
| `view.rttMs`, `.packetsLost`, `.packetsSent` | ms, counts | the link, where the browser counts it (Chromium's WebTransport stats), else null |
| `device.engine`, `.major` | `chromium`/`firefox`/`webkit`, integer | which browser, to its major version only |
| `device.system`, `.mobile` | family, boolean | phone or desktop, which system family |
| `device.cores`, `.memoryGB`, `.link` | counts, GB, `4g`… | what the device had; memory (`navigator.deviceMemory`) and link where the browser says |
| `device.screen` | CSS px, ratio | the screen's size and density |
| `device.renderer` | `hardware`/`software`/`null` | painted on a GPU or not, `null` while no renderer is named (no WebGL2, a context lost at start); never the renderer's name |
| `memory.windowFrames`, `.windowMiB` | frames, MiB | the memory window the view was sized to (`memoryWindow`, `client/view/controller.js`): its whole decoded frames, and their MiB; null where the metadata gives no frame size |
| `memory.frameBytes` | bytes | one whole decoded frame of the series |
| `memory.tabBytes` | bytes | the tab's memory as Chrome counts it (`performance.measureUserAgentSpecificMemory()`, a cross-origin isolated page only), asked once after the fill, at rest: it resolves at a garbage collection, up to about 20 s later, so the send at the fill and a hide before it resolves carry null; null on other browsers and in Playwright's headless shell, which has no such call (measured once by hand, 2026-12-24, a 3-frame synthetic series in headless Chromium 159: null at the fill's send, 5 467 975 at a hide 25 s later, resolved 17.9 s after the ask) |
| `memory.discarded` | boolean | `document.wasDiscarded`: the browser discarded this tab before this load (Chromium only), null where not said |
| `steps` | `[ms, frame, ms, where]` each | how the reader moved through the slices: each step by a key, the wheel, the slider or a finger, in order, as ms from the page's module running, the frame it went to, ms until a picture of that frame was painted, `null` where none was (on any step but the last, the reader stepped on before it; on any step, the reader may have started cine before it), and where the view found the frame at the step: 0 a picture held, 1 none while the opening fill ran (`fillMs` still null), 2 none after it, `null` until the view told it (schema 7); cine's own steps are left out, the view worker's and not the reader's; the opening's first frame is not a step |
| `stepsLeftOut` | count | how many of the visit's steps the line does not hold: the first steps are kept until the next would take the line past 16 KiB (`MOST_BYTES`) |
| `breaks` | `[ms, cause, detail, owed, ms]` each | each end of the visit's session and each change of network the page hears, in order: ms from the page's module running, its cause and detail (below), whether the reader's frame had no picture on screen (`owed`: none yet, or a step or the cine still waiting), and ms until the next picture painted after it, kept for an owed one only, `null` until painted. Before steps in the line, so never cut by them |
| `breaksLeftOut` | count | breaks past the first 64 (`MOST_BREAKS`), counted, not kept |

**A break's cause**, as the page can know it (schema 6, 2026-12-24); the downloader sees a session's end, the page the rest:

| cause | when | detail |
| --- | --- | --- |
| `closed` | the session was found closed under the page: at once with a frame owed, at the next ask when idle (its time is then the ask's) | the close's code, `null` where none reached the page; 0 where the browser's close carried none (`closedReasonOf` writes 0), so 0 is also "no code" |
| `silent` | no byte for the stall's wait (3 s, doubled at each in a row) while a frame was owed, so the session was dropped and re-dialled; its time is the stall's end, so the reader's wait began earlier | `null` |
| `offline`, `online` | the window's events | `null` |
| `type` | the connection's type changed (`navigator.connection.type`, Chromium on Android; desktop Chromium, Firefox and Safari have none) | the new type, one of the API's words, else `other` |
| `back` | the page visible again after hidden | ms hidden |

**What a page cannot tell apart** (*theory*, from the code and `docs/WIRE.md` §Refusing a series): over WebTransport the server's close code
never reaches the page (measured 2026-10-26, Chromium 153: "Connection lost.", no code), so a server's restart, the idle timeout and a
path the browser saw fail are each `closed` with `null`; over the WebSocket the code is there (1006 for a socket that dropped, the
refusals' 1 to 5). `silent` is any path gone dark: a change of network the browser announced nothing for, a NAT rebinding, a crashed
server, Safari's stalled WebTransport. A `type`, `offline` or `back` just before a `closed` or `silent` names the likely cause; nothing
proves it. A change of network with no event and no frame owed leaves no break until the next ask finds the session closed, or none at
all if the session survived it. A re-dial at a change to a new network type is not a break: the page heard the change (*corrected 2026-12-25*: was the lab's `networkChange`, now every page's).
Only the view's session is recorded: an optimal-quality series' exact series has a session of its own on the same path, which a drop
ends too, so recording both would count one drop twice; the exact session's end alone (its own idle timeout) is not recorded. Checked on
emulated drops and the other causes: [`breaks-by-cause.md`](../client/evidence/breaks-by-cause.md) (18 of 18 rounds right).

**Never in it**: an address or a network's name (a break holds a connection's type at most), pixels, any UID, the series' name or bundle, the page's or the transport's URL, the certificate's hash, the user
agent string, the renderer's name, an error's text, the address (the host's line is `{"at", "report"}` and nothing else).

**Of the view's counts, every one is in it** since schema 4: `decodedBehind`, the store's write queue's peak and the frames over the
link were the three the report dropped. A step records nothing but its time, frame, wait and whether its frame was held: the picture's quality, its window and its
exactness stay with the counts above.

**At most 16 KiB a line's body** (`MOST_BYTES`, the receiver's limit): a report without steps, about 1 KB here, leaves room for
about 880 steps (derived: a step of ms in five digits is about 17 bytes with its `where`, 15 before schema 7); a longer visit keeps its first steps and counts the rest.
The browser's beacon takes 64 KiB. The receiver's day at its rate limits: `deploy/README.md` §Visit reports.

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

**The steps, timed** (pre-registered 2026-12-18 19:55 UTC by the session that built the steps, before any run;
`lab/scroll-report/waits.mjs`). *Claim:* the record adds nothing to a step. *Arms:* the parent (`claude/release-v0` `25a8a4f1b`) and this
tree, each with telemetry off and with `?telemetry=1` (the 1 s poll, the panel and the sends running), in a Williams order over the four,
12 rounds. *A visit:* 500 ms after the first picture, 120 `ArrowRight` steps 16 ms apart (a fast wheel); a step's wait is from its key to
the page's receipt of the next `shown` event of its frame, read by a listener of the harness's own, the same on both trees; a step with
none before the next key is left. *Verdict:* per round, this tree's median wait minus the parent's, off and on apart; a tie when the
median of the 12 differences has a 95 % bootstrap interval holding 0 or inside ±0.5 ms, and likewise for the steps left. *Fixtures:* this
container (4 cores, no GPU), headless Chromium of Playwright 1.63.0, SwiftShader, loopback, no throttle; one `series-server`, each tree's
`dev-server.py`; a synthetic series of 256 copies of the contract's 16-bit grey frame. No phone, no real link, no other engine.
*Result* (measured 2026-12-18, `lab/scroll-report/rows/waits-1218.jsonl`, `summary-1218.txt`, 12 whole rounds, 5 760 steps): off,
the median wait 9.5 ms on the parent and 9.1 ms here, the median per-round difference −0.08 ms [−0.63, +0.65]; on, 8.8 and 9.5 ms,
+0.68 ms [−0.10, +1.10] (95 % bootstrap); no step left in the medians of either. **A tie by the rule, off and on**, at this host's
resolution; on, the interval reaches +1.1 ms, so a cost under about 1 ms a step with telemetry on is not ruled out here. A wait of
about 9 ms is mostly the view worker's paint under SwiftShader on small frames the fill likely held already (not checked per step): a scroll that outruns the fill is not timed.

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

## 10 · Where a report is received and kept: the server's own door (proposed 2026-12-24; the owner's yes 2026-12-24; built §10.7)

**The owner, 2026-12-24:** nginx should serve files only, and user data be received and controlled by our server; is an endpoint of
the server's the right shape? **Decides:** where a visit report is received and kept. §4 is judged again here from zero, against that
goal. Marks as above: **(S)** a source, quoted, read 2026-12-24; **(R)** read in this repository at `claude/release-v0` `f893d7743`;
**(I)** inference or derived; **measured** where a run says so. The deployment named is `deploy.sh`'s, the server on the host's network
(`compose.host.yml`); *published* is `compose.yml` alone, where nginx tunnels the WebSocket on 443 (`deploy/README.md` §The WebSocket on 443).

```text
 today                                              proposed
 page ─ GET /visit-report (offer) ─▶ nginx 443      page reads reports_url in the transport file (absent: no offer, no GET)
 page ─ beacon POST ───────────────▶ nginx 443      page ─ beacon POST ─▶ series-server TCP 4433, the WebSocket's listener
        regexes, limit_req, log_format ─▶ visits.log      (published, or host mode with web on the host's network (H2, 10.1 (3)): nginx's /id/ tunnel on 443, nothing added to nginx)
                                                    typed check ─▶ one task ─▶ /reports/visits-<UTC date>.log
```

### 10.1 The five options in one frame

| | (1) `POST` to the server's TCP 4433 | (2) the session's own stream | (3) nginx hands the request to the server | (4) a receiver program of its own | (5) nginx as today (PR 772's form) |
| --- | --- | --- | --- | --- | --- |
| what runs | `series-server`, as now | `series-server`, as now | nginx and `series-server` | nginx, the server and a third process | nginx alone |
| what the page does | one beacon to the transport file's address | a write on the open WebTransport or WebSocket session | one beacon to its own origin | one beacon to its own origin | one beacon to its own origin, a `GET` first for the offer |
| what a host must open | nothing new: TCP 4433 is open for the WebSocket (`host-setup.sh`, R) | nothing new | host mode: web on the host's network (H2) or a bridge route to the server (H3), below; ufw already allows TCP 443 and 4433 (`host-setup.sh:47`, R) | a port or socket between nginx and it | nothing new |
| lost when the page closes | nothing the beacon has queued (below) | the write, unless it had left: the session is torn down (below) | as (1) | as (1) | as (1) |
| the native client | an HTTPS client it lacks | its own stream, no new client | an HTTPS client | an HTTPS client | an HTTPS client |
| lines (I unless marked) | about +130 in the server, −44 nginx and entrypoint, −64 of their tests (10.3) | a wire change: a FoD message and its reader on both carriers | (1)'s server code and its −44; the beacon to `/id/` on the page's origin needs no new `location`; H2: about 4 lines of compose and setup, one entrypoint name | a new program, its image and compose service; nginx keeps a `location` | none |
| what a stranger can do | post to the server's TLS listener; the origin rule, the admission bound, a per-address rate and a day's byte cap answer it (10.2) | nothing without a session; with one, write reports inside it | as (1), but every report arrives from nginx's one address, so a per-address bound is host-wide (below) | as (1) | today's: §4, a host-wide 6 a minute |

* **(2) refused, again, now from sources.** A report's last send is at a hide or a close. The Beacon spec's user agent "MUST schedule
  immediate transmission of all beacon requests when the document visibilityState transitions to hidden" and initiates the fetch "with the
  keepalive flag set" (S, W3C Beacon §2.1); a keepalive request is what Fetch lets "outlive the environment settings object" (S, WHATWG
  Fetch §2.2.5), and "When a fetch group fetchGroup is terminated: For each fetch record … if record's controller is non-null and record's
  request's done flag is unset and keepalive is false … terminate record's controller" (S, Fetch §2.4): a keepalive one is spared. A
  stream has no such clause: the document's unloading runs, "For each WebTransport object transport whose relevant global object is
  window, run the context cleanup steps given transport", and "For each WebSocket object webSocket … make disappear webSocket" (S, HTML
  *Unloading document cleanup steps*); WebTransport's cleanup terminates the session and errors each send stream, and nothing in it sends
  what was pending (S, W3C WebTransport §6.7, §6.5 step 15, as read). So the spec promises the beacon and not the write. What each of the
  three engines does with either at `pagehide` is not measured here (§8 checked the beacon in Chromium only); it is theory per engine. (2)
  also makes a report a wire change, which the exactness ADR refused for the same reason (§4 (c)).
* **(3) at its best** is (1)'s server code and a pure proxy: the page beacons to `https://DOMAIN/id/visit-report`, its own origin on
  443, and nginx's `/id/` tunnel (`websocket.conf`, R) hands the request on unread, as it hands on the WebSocket; no `location`, regex,
  rate or log of nginx's (I). In published mode that is (1) itself (10.4 step 4). In host mode nginx on Docker's bridge cannot reach the
  server on the host's network (`deploy/README.md` §The WebSocket on 443, R); two shapes are already designed for it, H2
  and H3 in the host-mode table of the page that README section cites (R), and here neither needs that page's server flag, which
  was for a server on TCP 443: the deployment's server keeps 4433 whatever `WT_PORT` is (`host-setup.sh:22`, R; derived).
  **H2, web on the host's network:** compose gives web `network_mode: host`, `ports: !reset []` and `WS_UPSTREAM`
  `${PUBLISH_ADDR}:4433` in place of `""`, and `host-setup.sh` writes `WS_URL` in published form (about 4 lines); the template's `listen 443 ssl`
  takes `PUBLISH_ADDR`, one entrypoint name, so nginx binds what the published port bound; ufw adds nothing, TCP 443 being allowed
  already and 8765 on loopback with TLS (`entrypoint.sh:18`, R); Docker's resolver `127.0.0.11` is absent off the bridge, so the
  upstream is an address, which nginx dials without one (I, to test). Web loses the bridge's isolation: nginx shares the host's network,
  its loopback included (I). **H3, web stays on the bridge:** `WS_UPSTREAM` the host's address or `host-gateway`; with the default
  `PUBLISH_ADDR=127.0.0.1` it is unreachable, and the bridge's traffic is the host's input, so ufw must pass it (that page says a
  rule is owed; `host-setup.sh` already allows TCP 4433 from anywhere, so a host bound on its own address may need none: derived, not
  tried). With either, the 443-only reader's report, a failed dial's included, still arrives in host mode, and H2 also gives that reader
  the WebSocket on 443, the gap the README names. **Whether a proxying hop meets "nginx serves files only":** it meets "user data
  received and controlled by our server" (nginx neither reads, judges nor keeps a report), not the words "files only": nginx already
  proxies the WebSocket in published mode, and H2 makes host mode the same. That is the owner's to say (10.6).
  **Its cost in both modes:** through the tunnel every request's peer is nginx (R: `websocket.rs:116` admits `peer.ip()`), so the
  per-address rate and the 16-an-address admission become host-wide: published mode's WebSocket already has this today (derived, not
  run). *Corrected 2026-12-24*: under `--websocket-behind-proxy` (published mode) both count the reader nginx names in `X-Real-IP`
  (`server.rs` test `behind_a_proxy_each_named_readers_reports_are_counted_apart`); host mode with web on the host's network keeps
  the host-wide count (`deploy/README.md` §Visit reports).
* **(4)** adds a process to run for a door the server can open in about a hundred lines; it is the answer only if reports must survive
  the server's restart cycle (`timeout $RESTART_AFTER`), which a beacon refused at a restart does not justify (I: a restart is seconds,
  and a minted-certificate host is not one that keeps reports, 10.2).
* **(5)** fails the goal: nginx parses and judges user data with regular expressions (`$visit_kept`, `$visit_foreign`) and writes it.

### 10.2 Option (1), read and named

* **One HTTP parser for the upgrade and the `POST`: shown on a sketch; "fewer lines" withdrawn.** `hyper` 1.12.0 is in the lock file
  through `carrier`, not in the server's tree (R; `carrier/src/tcp.rs` already serves HTTP/1.1 over `tokio-rustls` with it).
  `http1::Builder::serve_connection(…).with_upgrades()` and `hyper::upgrade::on` hand an upgraded connection to
  `WebSocketStream::from_raw_socket`, with the accept key from `tungstenite::handshake::derive_accept_key` (R, the crates' sources). A
  sketch on plain TCP (`lab/reports-in-server/sketch.rs`, its run `run-2026-12-24.txt`; no TLS, no origin check, no rate, no day file)
  served a WebSocket echo from Node 22 and the `POST`s on one listener (measured: behaviour only). Its upgrade, 19 lines, was set
  against today's handshake and called fewer lines, labelled measured; **that claim is withdrawn**: the two are not like for like. The
  sketch has no origin check, passes `None` as the WebSocket config, so tungstenite's default limits stand where `MAX_FOD_LEN` does,
  has no deadline and checks only the key. Like for like (derived, not built): today's handshake is 23 lines (`websocket.rs`, from
  `let mut url` to the deadline, R); hyper's is the sketch's 19, the origin check in hyper's form about 10, the config 3, a deadline
  on the TLS accept and hyper's `header_read_timeout` about 2, less the six hand-built lines of the 101 that
  `tungstenite::handshake::server::create_response_with_body` gives with the request's checks (S, tungstenite 0.28.0
  `src/handshake/server.rs`: it refuses a method other than `GET`, a version below HTTP/1.1, no `Connection` `Upgrade`, no `Upgrade`
  `websocket`, a `Sec-WebSocket-Version` other than 13): about 28 against 23, about equal. What holds is one HTTP parser for both
  paths, where two would read and replay the first bytes into tungstenite and frame a body by hand (I). **One library, hyper**, for
  one parser, not for lines. The `POST`'s read, check and answer are 25 lines in the sketch.
* **The origin rule** the listener already has is `Origins::SameHost`: a page "whose host is the host the session dialled, on any port or
  scheme", or `--allow-origin`'s list (R, `server/src/transport/origin.rs`). A beacon from `https://DOMAIN` to `https://DOMAIN:4433` passes
  it; another site's page does not; a request with no `Origin` is "not a browser" and passes, as a WebSocket's does (R). nginx's rule
  today is the same host and port (`$visit_foreign`, R). A beacon's `POST` carries `Origin` (I: Fetch's request-`Origin` rule for a method
  that is not `GET` or `HEAD`; to be asserted by the build's test).
* **The admission bound** (256 sessions, 16 an address, taken before the handshake, R `admission.rs`) counts a connection, so a `POST`
  takes a place only while its connection lives: the answer closes it (`keep_alive(false)`), and hyper's header timeout bounds a slow
  one as the 10 s `HANDSHAKE` does now (I). It bounds connections, not reports: **two bounds are added**, a per-address rate keyed as
  admission keys an address (an IPv6 one by its /64), today's 2 a minute with a burst of 5, and **a byte cap a day** on the day's file,
  past which a report is answered 503 and not kept. The cap is what bounds the disk, which is what the host-wide 6 a minute stood in for;
  at 64 MiB a day it is today's worst case (71 MB, §4, derived) and no rate on readers (I). A flood still spends the day's cap and the
  reports after it are lost that day: today a flood spends the host-wide rate, and every report after it is lost (§9.3, I).
* **A beacon to another port of the same host.** A safelisted `Content-Type` makes the beacon `no-cors`, with no preflight (S, Beacon
  §3 step 6.3 and §4: "the request mode is `no-cors`"); credentials are `include` (§3 step 7.1): the deployment sets no cookie (R, §7). The
  page's answer is never read: "Beacon API does not provide a response callback" (S, §2.1). The page's `connect-src` already names
  `https://DOMAIN:4433` (`WT_ORIGINS`, R `entrypoint.sh`); CSP's `connect-src` covers "APIs like `fetch()`, [XHR], [EVENTSOURCE],
  [BEACON]" (S, CSP3 §6.1.2). With `WT_PORT=443`, `WT_URL` is `https://DOMAIN/` and `WT_ORIGINS` names no 4433, so the report's
  origin must be added, and so must the WebSocket's `wss://DOMAIN:4433`, which today's `connect-src` would refuse to `?client=ws` there
  (derived from `entrypoint.sh` and `host-setup.sh`, not run; its fix row is appended to the queue). COOP, COEP and CORP govern what the page may load and who may embed it, not a request it sends (I). Only on
  a certificate the browser trusts: a beacon cannot pin a hash, so a host with a minted certificate offers no reports (I, as the
  WebSocket, `deploy/README.md` §The shape).
* **The page learns the address from the transport file**, which the server's start writes (R, `server-start.sh`, `series-root.sh`):
  `"reports_url": "https://DOMAIN:4433/visit-report"` when the server keeps reports, `https://DOMAIN/id/visit-report` through the
  tunnel; the server takes a `POST` on any path (10.4 step 1), and the start names `/visit-report` so a log reads plainly.
  Absent, the page offers nothing: the `GET /visit-report` that asks (`offered`, `client/viewer/telemetry.js`, R) goes away, and so does
  the bar's wait on its answer (§8).
* **Validation by type.** The body is parsed as JSON into a type: `schema` 1 to 5, `from` one of `user`/`team`/`automated` or absent,
  a JSON object (absent is kept in any schema, as today's regex keeps it; the client always sends it, `telemetry.js:111`, R); an `automated` one is answered 204 and not kept. In place of two regular expressions that depend on the
  order of the first fields (R); the sketch kept a report whose fields came in another order, which today's regex drops (measured, the run).
  The line written is serialized by `serde_json`, so no control byte reaches the file (I). The line's shape stays `{"at", "report"}`.
* **One file a day, written by one task off the sessions' loop.** The handler hands a line to a bounded channel (full: 503, not kept);
  one thread owns `/reports/visits-<UTC date>.log`, opens the next at midnight UTC and appends each line in one write (sketch: the
  channel and the thread, 6 lines). The day in the name is §9.2's rotation done by construction: no rename, no `USR1`, no wait, and a
  closed day file never changes (I).
* **A reader whose network lets only 443 pass.** In the deployment the beacon goes to TCP 4433, so such a reader's report is lost, **the
  report of a dial that failed included**, which nginx's 443 receives today. With UDP 4433 the same reader has no picture either
  (`deploy/README.md` §The transport on UDP 443's table, R); with `WT_PORT=443` they see one and their report is lost. How many such
  readers there are is not measured. **A host that wants those runs published mode**, where the report rides nginx's 443 tunnel to the
  server like the WebSocket (10.4), or host mode with web on the host's network (H2, 10.1 (3); not built).

### 10.3 What leaves nginx and the entrypoint, counted (R, lines at `f893d7743`)

| file | leaves |
| --- | --- |
| `deploy/nginx/visit-report.conf` (removed, §10.7) | the whole file, 20 lines |
| `deploy/nginx/wt-pacs.conf.template` | `log_format visit_report`, `$visit_kept`, `$visit_foreign`, both `limit_req_zone`s and their comments, `${VISIT_REPORT}` (line 109): 18 lines; `VISIT_REPORT` from the line-2 comment |
| `deploy/nginx/entrypoint.sh` | the `VISIT_REPORTS` case and its comment, 6 lines; "and the visit report's hop" from a comment |
| `deploy/entrypoint_test.sh`, `deploy/visit_kept_test.py` (removed, §10.7) | both, 25 and 39 lines, and their two lines in `scripts/gate.sh` |
| `deploy/compose.yml` | web's `VISIT_REPORTS` and its `/reports` mount move to the server |
| `deploy/Containerfile` | `visit-report.conf` from the `COPY` |

nginx is left serving files and the WebSocket's tunnel in published mode. The server gains, estimated from the sketch: the hyper
listener for the upgrade (about the lines it replaces), the report's handler and type (about 30), the rate and the cap (about 30), the
day file's task and a UTC date (about 30), a `--reports <dir>` flag; and tests. `lab/visit-report/check.mjs` and `server/dev-server.py`'s
receiver point at the server's instead.

### 10.4 The switch, step by step, the reports already kept untouched

1. **Server:** the WebSocket's listener on hyper, a `POST` on any path a report (as any path is one series' WebSocket), off unless
   `--reports <dir>`; owed past the sketch: the origin check, the WebSocket config's `MAX_FOD_LEN` for message and frame passed to
   `from_raw_socket`, the handshake's deadline, and `create_response_with_body`'s checks (10.2); through nginx's tunnel a `POST` arrives with `Connection: upgrade` and no `Upgrade` (R, `websocket.conf`), which hyper
   must serve as a plain request (I, to test); tests for each answer above, mutated.
   Timed interleaved against its parent on the WebSocket's first picture and fill (the upgrade's code moves).
2. **Start:** `server-start.sh` and `series-root.sh` write `reports_url` when `REPORTS=1` and the certificate is supplied.
3. **Page:** `send` beacons to `reports_url`; the offer is its presence; the `GET` and `ENDPOINT` go. Checked in the viewer's browser check.
4. **Deploy:** the `visit-reports` volume mounted in the server at `/reports`; its directory handed once to the server's uid (10001),
   `visits.log` itself not opened, moved or rewritten; nginx's receiver removed (10.3) in the same image. Published mode sends
   `reports_url` through `/id/`; no `location` is added.
5. **Read:** `visits.log` and every `visits-*.log` hold the same line's shape and are read together (§9.4's load takes both). `at` is
   written as UTC with `Z` where nginx wrote `+00:00` (I: both ISO 8601).

### 10.5 What else would use the same door

* **An exactness failure's report** (`exactness-in-production.md` §5: "an HTTP endpoint beside the series's"): yes, a `schema` of its own
  on the same `POST`, sent at once with `fetch(…, { keepalive: true })` as §5 says; it is always on, so its door is offered whenever the
  server keeps reports. Its fields stay §5's.
* **§9.5 (a)'s feedback text:** yes, a schema of its own, the same bounds.
* **Not:** anything the page must read an answer from (a beacon has none), the page's own files, which stay nginx's; §9.5 (b)'s
  attachments, which wait on a login; the lab's Tap rows and the server's own telemetry, which are not user data sent by a page.

### 10.6 Recommendation

**(1): the server's own `POST` on the listener the WebSocket uses, on hyper, behind `--reports`; nginx never reads a report.** It is
the one option that moves the reader's data under the server's code and adds no process. What host mode does with the reader on a
network that passes only 443 is a second, separate choice, because the server's code is the same either way (10.1 (3)):

* **(a) host mode as now:** the beacon goes to TCP 4433, and that reader's report, a failed dial's included, is no longer received;
  nginx serves files and, in published mode only, the tunnel.
* **(b) host mode with H2:** web on the host's network, every reader's report and WebSocket on 443 through the tunnel nginx forwards
  unread; about 4 lines of compose and setup, one entrypoint name; web shares the host's network; nginx proxies in both modes.

Both carry the tunnel's one address (10.1 (3)), (a) in published mode and (b) in both, as the WebSocket does today; its fix row is in
the queue.
*Owner:* move the report's door into the server as 10.4 says, yes or no; and if yes, (a) or (b)?

### 10.7 As built (2026-12-24)

**The owner, 2026-12-24:** yes to §10's design; the pass-through on 443 an option of the host's `deploy/.env`, described in the guide
and off. Built on `claude/reports-in-server-build`; nothing deployed. Marks as above.

* **Server.** `websocket.rs` serves each TCP connection with hyper's HTTP/1.1: a request with an `Upgrade` header is the WebSocket,
  answered by tungstenite's `create_response_with_body` (its checks, §10.2) and handed to `from_raw_socket` with `MAX_FOD_LEN`; any
  other `POST` is a report under `--reports <dir>` (needs `--websocket`), else 404. The origin rule is the session's; one deadline,
  `HANDSHAKE`, bounds the TLS accept, the request's head (hyper's `header_read_timeout`) and a report's body; a report's answer carries
  `Connection: close`, so its admission place lasts its request. Under `--websocket-behind-proxy` a request's reader is the address
  in `X-Real-IP` (none: 400): an upgrade takes its admission place there, and a report's rate counts it. `reports.rs`: the typed check (a JSON object, `schema` 1 to 6 (6 from 2026-12-24, the breaks), `from`
  absent, `user` or `team`), the rate (one each 30 s after a burst of 5, by `client_of`, every request counted), the day's cap (64 MiB,
  counting what the file held at the start), a queue of 64 to one thread that appends to `visits-<UTC date>.log`. The line keeps the
  body whole, as sent, as `report`; `at` is the UTC second with `Z`.
* **Start and page.** `server-start.sh` passes `--reports /reports` and writes `reports_url` (`WS_URL`'s host and `/id/visit-report`
  when set, else `WT_URL` and `/visit-report`) when `VISIT_REPORTS` is unset, empty or 1 and the certificate is supplied;
  `series-root.sh` writes it into every series' file. The variable keeps nginx's name so a host's `VISIT_REPORTS=0` keeps meaning off.
  The list and the viewer offer telemetry where `reports_url` is named and beacon there; `offered`, `ENDPOINT` and the `GET` are gone.
* **Deploy.** The `visit-reports` volume moves to the server at `/reports`; `deploy.sh` hands its folder (not `visits.log`) to uid 10001
  before each start. nginx's receiver is removed (10.3's list), its test files with it; `entrypoint_test.sh` now checks `TLS_ADDR`. **(b) as
  an option:** `WEB_HOST_NETWORK=1` in `deploy/.env` adds `compose.web-host.yml` (web on the host's network, `ports: !reset []`,
  `WS_UPSTREAM` and `TLS_ADDR` from `PUBLISH_ADDR`, the server's `WS_URL` `wss://DOMAIN/`): H2 of 10.1 (3). Not run on a host.
* **Checked (measured, behaviour only, this cloud container, loopback, Node 22, Playwright's headless Chromium):** 6 unit tests of
  `reports.rs` and 2 of the listener over TLS (kept by its own address and through the tunnel's `Connection: upgrade`; 404 without
  `--reports`; 403, 413, 429; the WebSocket on the same listener); the server's 164 tests before it passing, unchanged but for the helper's call. 13
  mutants of the server's new code, each caught by a named test; 4 of the page's, each caught by the browser checks
  (`claude/work-ledger:docs/queue/REPORTS-IN-SERVER-BUILD/`). `lab/visit-report/check.mjs`, rewritten against the server, end to end
  (`lab/visit-report/rows/check-1224-in-server.txt`): the widest kept line 32 795 bytes; a burst from one address cut at 5 of 40, the
  admission bound closing 24 before TLS; two each from 60 addresses all kept, since no host-wide rate remains, the day's cap bounding
  the disk. `client/viewer/series-check.mjs`'s telemetry check, kept and not.
* **Lines (physical, `git diff --numstat`, against 10.3's count):** the server's product code +257 (`reports.rs` 177, the
  listener in hyper's form +70 net, the flag and its plumbing 10) against about +130 estimated: the civil date, the writer's thread and the types were not in the
  estimate; nginx and its entrypoint −41 net (the template −21, the receiver −19, the entrypoint −3 with `TLS_ADDR`'s +3) against −44;
  the start scripts +14; deploy +16 (`compose.web-host.yml` 12, `deploy.sh` 4); the page −4; the dev host's receiver −29. Tests: the
  server's +233 (`reports.rs` 135, `server.rs` +98); nginx's −96 (`visit_kept_test.py`, `receiver.sh`) against −64 (10.3 left out
  `receiver.sh`); the dev host's −38, the page's −10, deploy's +43.
* **The upgrade on hyper, timed (measured, 10.4 step 1):** the WebSocket's first picture and fill against the parent's server,
  interleaved, within the noise floor on both over 60 rounds, after a first run of 18 whose median rule read over on the fill from the
  mix of two modes ([`../transport/evidence/websocket-upgrade-on-hyper.md`](../transport/evidence/websocket-upgrade-on-hyper.md); loopback,
  tiny frames, this container).
* **Owed:** `WEB_HOST_NETWORK=1` and the change-over on a host; with `WT_PORT=443` the page's `connect-src` must name `:4433`
  for the beacon as for the WebSocket (its own row).

