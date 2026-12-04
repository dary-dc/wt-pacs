state: done
started: 2026-12-04 09:26 UTC
heartbeat: 2026-12-04 09:43 UTC
by: cWiBXzz1
outputs: findings here; raw rows in docs/queue/REPORT-FIRST-PICTURE-FIX-REVIEW/probes.txt; reviewed claude/report-first-picture at b2a80b61e (on 5c0a509a8); line doc docs/lines/client.md at 40ddb68c0; no blocker; nothing merged (Amendment 16: for the next release)
## Result
**Verdict: no blocker, one nit.** Blind on the diff (4 files, +16 -3); the author's status file read only to find the commit.
* **B1 closed** (*measured*). `server/dev-server.py` and the deploy's nginx (`deploy/nginx/wt-pacs.conf.template` with `visit-report.conf`, nginx 1.24.0 run here) were each sent POST `{"schema":N,"a":1}` for N = 1, 2, 3, 12, 0: all 204 on both, and both kept exactly the lines of 1 and 2. The dev host now answers as the deploy does.
* **The test** (*measured*): `server/dev-server.test.py` 16 OK. Mutants of the filter `[12]`: `1`, `[2]`, `[123]`, `[1-9]`, `\d` killed; **`[12]\d*` and `[0-2]` survive** (they would keep 12, 20-29 or 0, which the deploy drops).
* **N1, nit**: the test pins 1, 2, 3 only; a body of schema 12 or 0 added to its kept-not list would kill both survivors. Not a blocker: no page sends either, and the live probe shows the two hosts equal today.
* **ADR row vs the code** (*read*): `firstExactMs` is stamped by `shownAt` (`client/viewer/visit-report.js`) when the `shown` event's `exact` is true, which `client/view/controller.js` takes from the frame's digest check. So on the view's delivery only a *Lossless* press yields it, and on the exact and level deliveries the first whole checked frame: the new row says so. A series with no digests (`unchecked`) never stamps it; the row's "first exact frame" covers that.
* **Gate**: `scripts/gate.sh --quick` green on b2a80b61e (GATE OK in 726 s), after building wasm-pack 0.15.0 and the WASM and TS clients; its skips: numpy, pydicom, the ingest builds, lavapipe, Xvfb, Firefox, the fetched stacks, the decoders' rebuild.
Fixtures and limits: one 4-core container, loopback; synthetic bodies only, no browser visit (the page did not change); nginx from the Ubuntu package, the template's placeholders substituted by a Python replace (no envsubst here), so the image itself was not run.

**For the owner.** The fix does what the review asked. The small development server and the deployed server now keep exactly the same versions of the visit report, versions 1 and 2, and drop anything else; I sent both servers the same five reports and they kept the same two. The new test fails on most wrong versions of the rule, but two wrong rules still pass it (one that would also keep a version "12" or "20", one that would keep a version "0"); that is a small gap in the test, worth one more line someday, not a fault in the product. The design record's sentence about the "first lossless frame" time now matches what the page does. Nothing is merged: it waits for the next release.
## Resume
Done. Nothing owed by this row. The branch waits for the next release's dated branch (Amendment 16).
