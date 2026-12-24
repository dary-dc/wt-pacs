# REPORTS-IN-SERVER-DESIGN-REVIEW: findings on PR 783, `claude/reports-in-server` `6654ffa76`

Blind review, 2026-12-24, of `docs/adr/telemetry-in-production.md` §10 and `lab/reports-in-server/` against the brief
(`docs/queue-measure-2026-12-22.md` §REPORTS-IN-SERVER-DESIGN). Read at `6654ffa76`; `claude/release-v0` at `f893d7743`, unmoved, so
the merged tree is the branch's.

## Checked and holding

* Every brief item has its place in §10: the five options in one frame with the seven columns, (1)'s sub-questions, the counts, the
  switch, the later data, a yes/no.
* Sources fetched again 2026-12-24 and found verbatim: Beacon §2.1 ("MUST schedule immediate transmission of all beacon requests when
  the document visibilityState transitions to hidden", "Beacon API does not provide a response callback"), Beacon's "no-cors" for a
  safelisted type, Fetch's "outlive the environment settings object" and its fetch-group termination ("… and keepalive is false,
  terminate record's controller"), HTML's unloading cleanup ("make disappear webSocket", "run the context cleanup steps given
  transport"). (2)'s refusal stands on them.
* The sketch rebuilt (`cargo build`, hyper 1.12.0 from the lock file) and rerun with a Node 22 client: every row of
  `run-2026-12-24.txt` reproduced (204 kept, automated/schema 5/junk 204 not kept, 17 000 bytes 413, GET 404, the WebSocket echoed);
  also a schema-4 report with no `from` is kept, as today's regex keeps it. Mutant: the `Automated` test removed, the automated
  report was kept (caught). Fixture: plain TCP on loopback, no TLS, origin, rate, day name; a cloud container; behaviour only.
* Read in the tree: `visit-report.conf` 20 lines, `entrypoint_test.sh` 25, `visit_kept_test.py` 39; the limits 2 r/m burst 5 and
  6 r/m host-wide; admission 256 and 16; `Origins::SameHost` compares hosts without port, so a beacon to `:4433` passes; the page's
  `GET` (`offered`) exists; `connect-src` takes `WT_URL`'s origin only, so the author's derived WS-CSP-PORT-443 holds.
* Nothing outside the brief changed (the ADR, a lab sketch, one line-doc line). Line docs within 12 288 bytes and the comment budget
  pass on the merged tree. No CI check ran on `6654ffa76` (the branch is not `claude/release-*`); docs and lab only.

## Blockers

**B1. Option (3) is judged below its best, and the owner's question hides an alternative to the loss it asks them to accept.**
§10.1 (3) says "in the deployment the hop does not exist" and drops it; §10.2 mentions web on the host's network only in passing. Yet
`deploy/README.md` §The WebSocket on 443 and `UDP-PORT-REACH.md`'s H2 (web on the host's network, upstream `${PUBLISH_ADDR}:4433`) and
H3 (web stays published, upstream through `host-gateway` with a bridge rule) are already-designed ways for nginx to reach the server
in host mode. With either, (3) at its best is (1)'s server code plus a pure proxy `location` (no parsing or judging; nginx touches the
report as it touches the WebSocket in published mode), and the 443-only reader's report, a failed dial's included, still arrives in
host mode: the price §10.6 asks the owner to accept. H2 would also give those readers the WebSocket on 443, the gap the README names.
Fix: (3) at its best in the frame (H2 and H3 named, what each adds to compose, the template and ufw, as UDP-PORT-REACH counts them;
whether a proxying `location` meets "nginx serves files only"), and §10.6's question restated so the owner chooses between (1) with
the loss and (1) with the H2 hop (or says why H2 is not offered).

**B2. "19 lines against 29" compares unlike code, and is labelled measured.** The sketch's `upgrade` has no origin check (today's
`read_url` closure, 11 lines), passes `None` as the WebSocket config, so tungstenite's default limits replace `MAX_FOD_LEN`, and has
no handshake deadline. Like for like the two are about equal (*derived*: 19 + about 11 + 3 against 24 to 29). "One library, hyper"
still holds on one HTTP parser in place of two; the line claim does not. Fix: say the counts are not like for like, or count the
upgrade with the origin check, the config and the deadline; name the config as owed in §10.4 step 1.

## Minors (for the gathering row)

* m1. §10.3: the template loses 18 lines, not 17 (line 109, `${VISIT_REPORT}`, as well), and `VISIT_REPORT` from its line-2 comment.
* m2. §10.2 names `reports_url` as `…:4433/visit-report`; §10.4 step 1 takes "a `POST` on any path". One of them.
* m3. §10.2 says `from` is absent only in schemas 1–3; today's regex and the sketch keep a schema-4 report without `from`. Say which
  the type does (the client always sends it, `telemetry.js:111`).
