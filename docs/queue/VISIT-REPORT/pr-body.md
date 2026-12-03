**Draft, not to merge** (the queue's row VISIT-REPORT: "No merge"; VISIT-REPORT-REVIEW reviews it, the owner decides).

## What

The owner, 2026-12-03 (Amendment 12): "Telemetry is finished: for a user who turned it on, a report of the visit goes to the server and is
kept there; a small button lets the user download their report; nobody is shown it unasked." PR 370's load report (`claude/telemetry-client`,
2026-11-11) brought to the release and finished:

1. **The user turns it on.** A host that keeps reports answers `GET /visit-report` with 204; the page asks once, after the first picture,
   *Send this visit's report to this server when you leave the page? It holds times, counts and the browser's kind: no picture, patient,
   study, name or address.* — *Send* / *Don't send*. The answer is kept on the device (`localStorage`); the bar keeps a *send* toggle. A
   host that does not keep reports shows no question and no toggle.
2. **It reaches the server and is kept.** `VISIT_REPORTS=1` on the `web` service adds `deploy/nginx/visit-report.conf`: each report is one
   line of `/reports/visits.log` (the `visit-reports` volume), `{"at", "report"}`, no address; 16 KiB at most; 6 a minute from one address
   (burst 10), 60 a minute in all. `deploy/README.md` §Visit reports: how to read and empty it.
3. **The user can have their own.** *report ⤓* in the bar's right corner saves the report so far as indented JSON, sending on or off.
4. **What is in it**: the table of `docs/adr/telemetry-in-production.md` §8, each field with its unit and question; nothing it holds names
   a patient, a study, a series, a person or an address. The ADR is corrected in place (§2 sampling not built, §4 and §6 as built).

`client/scripts/check_telemetry_absent.sh` is kept as it is: it guards the lab's Tap in the transport bundles and the WASM client, where
this report is not; it stays true. `server/dev-server.py --visit-reports FILE` mirrors the nginx endpoint for development and the lab.

## Measured (fixtures: one 4-core cloud container, headless Chromium 158, SwiftShader, loopback, a synthetic series of 256 copies of the contract's 16-bit grey frame; no phone, no real link, no Firefox or WebKit)

* Fill and first picture against the parent `claude/eval-release` `c5b811b9b`, 20 rounds, five arms interleaved (Williams), A/A arm:
  every arm's interval holds 0 and sits inside the A/A spread (fill: A2 +21 ms [−6, +45], off +4 [−12, +16], offered and declined
  +9 [−18, +20], sending +16 [−1, +42]). A tie at this host's resolution (about ±40 ms on 334–356 ms fills). `lab/visit-report/rows/fill-1203.*`.
* The send's own work: 66 µs a report in node (not a page), at a hide only. A report's line: 914 bytes.
* `lab/visit-report/check.mjs`, through the deploy template's nginx (1.24 here; the image runs 1.29): passes; three mutants (send while
  unchosen, the address-keeping log, a silent default) each fail it. `client/viewer/visit-report.test.mjs` 7 tests, 14 mutants killed;
  `server/dev-server.test.py`'s new test, 5 of 6 mutants killed, the sixth equivalent.

## Not done

Delivery by how a page ends on each engine (ADR §5); a phone; rotation and retention (the operator's). Global Privacy Control is not read:
the choice is explicit (an owner's question in the ADR's table stays open).

## Gate

`scripts/gate.sh` on `8715fd2a5`, one 4-core cloud container: `GATE OK in 315 s; skipped: the decoders' rebuild — no docker: the committed builds were checked against their manifests alone` (no docker daemon here). The first run failed at `deploy/check_equivalence.sh`, which renders the template itself; fixed in this branch.
