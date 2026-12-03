state: done
started: 2026-12-03 18:26 UTC
heartbeat: 2026-12-03 18:32 UTC
by: Fa51oHSv
outputs: findings here (PR 483 at claude/visit-report 90bc545fb, read, not merged: the owner's word); VISIT-REPORT-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md
## Resume
Done. VISIT-REPORT-FIX is due (B1 below), then VISIT-REPORT-FIX-REVIEW. Nothing running. The reviewer's probe is in §Result's B1 (reproduce:
render deploy/nginx/wt-pacs.conf.template with visit-report.conf as lab/visit-report/check.mjs does, start nginx, POST 16 000 bytes of 0x01).
## Result
**Verdict: one blocker (B1), for a host that sets `VISIT_REPORTS=1` on the internet; none for the default, off.** Read at `90bc545fb` against `c5b811b9b`.

*Privacy, what leaves the device (read from the code).* Nothing unless the user pressed *Send* on a host whose `GET /visit-report` answers 204; then one
report a hide, by `sendBeacon`, same origin. It holds counts, times, the view's metrics, error **codes** and the device's kind. Every `fail()` site in
`viewer.js` (connect, lossless, frame, series/cache/worker, refused, pairing) puts a fixed word before the first colon, and `errorCode` keeps only
letters before it, at most 32: no URL, series id or name survives (a mutant without the split fails 2 of the 7 unit tests). The device is engine and
major version, system family, a mobile flag, cores, memory, `effectiveType`, screen and a renderer *kind* (a mutant sending the renderer's name fails
1 test). The visit id is a fresh UUID a page load, never stored, so two visits cannot be joined by it; only the choice is kept (`localStorage`).
Nothing in it names a patient or a person.

*The claims, in a browser* (reproduced): `lab/visit-report/check.mjs` 28 of 28 ok (one 4-core cloud container, headless Chromium, SwiftShader,
loopback, nginx 1.24 from Ubuntu where the image has 1.29, 24 synthetic grey-16 frames, `series-server` built at `90bc545fb`): asked only where offered,
nothing sent unchosen or turned off, one 914-byte line, no address in any log, 413 over 16 KiB, a burst from one address cut to 9 of 40, 404 and no
choice where off, the button saves either way. Unit 7/7, `dev-server.test.py` OK. The off/on timing was **not** re-run here; the author's interleaved
rows (20 rounds, A/A arm) stand as theirs.

* **B1 (blocker with `VISIT_REPORTS=1` on a public host): anyone can fill the host's disk.** The receiver takes any text from any origin (a foreign page's
  `fetch(..., {mode: "no-cors", body})` is text/plain, no preflight; nginx checks no `Origin`), and `escape=json` writes a control byte as six.
  *Measured* (reviewer's probe, same nginx): 16 000 bytes of 0x01 kept as a **96 047-byte line**; 16 000 of `a`, 16 047; a non-JSON body is kept.
  *Derived*: at the host-wide cap, 60 a minute, about **8.3 GB a day**; from one address, 6 a minute, about 0.83 GB a day; no rotation is built
  and the `visit-reports` volume is on the host's disk. Smallest fix: a body cap near a real report (914 B; e.g. 4 KiB), the host-wide rate lowered,
  a POST whose `Origin` is present and not the page's own refused, and the README stating the worst-case growth a day with the operator's one-line cap.
* **N1**: the report keeps no address, but the image's own access log keeps every page request's address and time; on a host with few visitors a
  report's `at` joins it to a visit. The consent sentence is true of the report; ADR §4 and README §Visit reports should say this in a line.
* **N2**: on a host of several series, `series.frames`, `codec` and `delivery` can tell which series a visit opened, against the prompt's "no study". Harmless
  for fixtures; say it in ADR §8.
* **N3**: ADR §4's recommendation still reads "rotated by the deployment" and the open table "30 days, rotated daily", while §4 now says rotation is the
  operator's and none is built: corrected in place, one wording.
* **N4**: every page load after the first picture fetches `/visit-report`, a 404 where reports are off (a console line in Chromium). Acceptable; noted.

**For the owner, in plain words.** The visit report does what it says on the device: nothing leaves the browser unless the person says *Send*, what
leaves is times, counts and the kind of device, and it cannot name a patient, a person or, on a one-series host, a study. The problem is on the
server's side: the address that receives reports accepts any text from anyone, from any website, and stores it without limit, so a stranger could fill the
server's disk at several gigabytes a day. With reports switched off (the default) this does not exist. Before reports are switched on for the public
demo, the server should accept only small reports from the viewer's own page, at a lower rate, and the instructions should say how fast the file can grow.
That is row VISIT-REPORT-FIX.
