state: done
started: 2026-12-03 16:00 UTC
heartbeat: 2026-12-03 16:59 UTC
by: idvZFR3v
outputs: claude/visit-report 90bc545fb (from claude/eval-release c5b811b9b), draft PR 483 into claude/eval-release (not to merge); body docs/queue/VISIT-REPORT/pr-body.md
## Resume
Done. Nothing left running. VISIT-REPORT-REVIEW is due (a session other than this one).
## Result
* Built on `claude/visit-report` (draft PR 483, not merged): `client/viewer/visit-report.js`; the page asks once, after the first picture, only
  where the host keeps reports (`GET /visit-report` 204), the choice kept on the device, a *send* toggle; sent at each hide by `sendBeacon`
  while on; *report ⤓* saves it as indented JSON either way. nginx keeps it under `VISIT_REPORTS=1` (`deploy/nginx/visit-report.conf`): one
  `{"at","report"}` line a send in `/reports/visits.log`, no address, 16 KiB, 6/min an address (burst 10), 60/min in all. `dev-server.py
  --visit-reports` mirrors it. ADR `telemetry-in-production.md` corrected in place (§2 sampling not built, §4, §6) and §8 the field table.
* Fixtures: one 4-core cloud container, headless Chromium 158, SwiftShader, loopback, synthetic 256 x grey-16 frames; nginx 1.24 (the image
  1.29); no phone, no real link, no Firefox or WebKit.
* Measured, interleaved against `c5b811b9b`, 20 rounds, A/A arm: off, declined and sending all tie (fill: A2 +21 ms [-6, +45], off +4
  [-12, +16], declined +9 [-18, +20], sending +16 [-1, +42]; host resolution about +-40 ms). Send's own work 66 us (node). A line: 914 bytes.
* Checks: unit test 7 tests, 14 mutants killed; dev-server test 5/6 killed (1 equivalent); browser check through the template's nginx
  passes, 3 mutants killed. Gate `GATE OK in 315 s`, the one skip (decoders' rebuild, no docker daemon).
* `check_telemetry_absent.sh` kept as is (it guards the lab's Tap in the transport bundles, not this page module); stays true.
* Not done: delivery by how a page ends per engine (ADR §5); a phone; rotation and retention (the operator's).
* Owner: Global Privacy Control is not read, the choice being explicit (the ADR's open table keeps the question); PR 370 is superseded.

**For the owner, in plain words.** Nothing about a visit leaves the browser unless the person using the viewer says so. When the server is set
up to keep reports, a short question appears at the bottom of the screen after the first picture: send this visit's report, yes or no. The
answer is remembered on that device and can be changed with a small *send* box in the bar. If they said yes, each time the page is hidden
(another tab, the phone locked, the page closed) the browser sends a small summary, under 1 KB: how fast the first picture and the whole
series came, how many frames arrived and passed their check, the average download, decode and paint times, the link's round trip where the
browser counts it, and the kind of device (browser and version, phone or desktop, cores, screen). It never holds the picture, the
study or series name, any patient detail, the address or the browser's full identity string. The web server writes each summary as one line
of a file and keeps no address. Anyone can press *report* to save the same summary to their own device. Measured on a cloud machine, the
viewer is as fast with this on as without it; whether every summary arrives when a phone locks has not been measured yet.
