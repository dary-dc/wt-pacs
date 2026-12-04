state: done
started: 2026-12-04 18:46 UTC
heartbeat: 2026-12-04 19:07 UTC
by: GyDcZveV
outputs: findings in this file (no blocker, no fix row); raw logs docs/queue/ROUND-PLAN-REVALIDATE-REVIEW/; nothing pushed to claude/phone-run-2 (not this row's branch)
## Resume
Done. Reviewed claude/phone-run-2 at cad91a9fd (e709f913b..cad91a9fd). No blocker, so no fix row is appended. The four nits below
can go to whichever row next touches claude/phone-run-2; none is needed before the next phone round.
## Result
Fixture: a cloud host, 4 cores, headless Chromium 158.0.8127.88, round_headless.sh's synthetic 10-bit pair (64 x 48, 20 frames, Q 8 G 8),
coders built by ingest/tools.sh at their pins. No phone, no adb, no Wi-Fi: this checks the record, not a phone's behaviour.
1. Measured: server/dev-server.test.py 17 OK, lab/devices/round_read_test.py 14 OK. `lab/devices/round_headless.sh --round2`, clean:
   every claim holds, "phone, code: 17 loads; each asked for its code and was answered the commit's". The same with
   client/view/controller.js changed and not committed: fails by name, all 17 loads list that file as not the commit's, "1 FAILED".
2. Mutants (12): 8 killed, 4 survived, 1 of them equivalent (`returncode == 0` -> `True`: an absent file hashes to the empty string, still differs).
3. Nit, a test gap: dev-server.test.py's "a missing script is not recorded" asks `/nowhere.js`, refused at the top-level check before the
   status test is reached; the mutant `self.status in (200, 304)` -> `True` survives. With it a missing `/client/x.js` would raise
   FileNotFoundError after its 404. Fix: ask `/client/nowhere.js`.
4. Nit, a test gap: no test holds the `.wasm` part of `CODE` (dropping it survives both tests and is not checked by the headless claim,
   which counts files, not kinds). Fix: a `.wasm` path in the unit test.
5. Nit, a test gap: the end taken after the latest opening (`e["at"] >= at`) survives; a rerun (`round.py --from K`) of a load that had ended
   in its earlier attempt would then drop all its records and read "asked for none". A false alarm, not a silent pass. Fix: an earlier
   "load ended" for load 1 in the test.
6. Nit, a doc's scope: limit 2 in lab/devices/README.md is narrower than the mechanism. Python's http.server answers 304 when the file's
   modification time, cut to the second, is at or before If-Modified-Since (CPython http/server.py send_head: `last_modif = last_modif.replace(microsecond=0)`,
   `if last_modif <= ims:`). So a write that keeps or moves back the time (cp -p, rsync -t, a tar extract) is also revalidated stale.
   git checkout and editors set the time to now, so the round's realistic cases are as the README says. One clause.
7. The two limits, judged (theory): (a) "answered, not ran". With --revalidate every response is no-cache; RFC 9111 §5.2.2.4: "the response
   MUST NOT be used to satisfy any other request without forwarding it for validation and receiving a successful response". So across
   navigations a script reused without asking can come only from outside the HTTP cache (a page restored from the back-forward cache),
   which runs no new load's code and is caught as "asked for none". No fix needed. (b) the 304 to the second: needs a rewrite within a
   second of a request, or a time-preserving copy, during a round. A fix exists (an ETag of the SHA-256 the server already computes, so a
   304 means the same bytes) but is not needed before the next round; recommended only if a round is ever run while code is being changed.

For the owner, in plain words: before this change, nothing proved that the phone ran the code of the commit a round names. Now the
test server writes down every script and WASM file it hands out, with a fingerprint of its bytes, and the reader checks each load
against the commit. I rebuilt it here and ran the whole dry round twice: once clean, where it passed, and once with one viewer file
edited and not committed, where it caught that file in every load. Its two stated blind spots are real but would need either a file
rewritten in the same second the browser asked for it or a copy that keeps old file times; neither happens in a normal round. Four
small gaps in its tests and wording are listed above; none blocks the next phone round.
