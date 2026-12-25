state: done
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 19:49 UTC
by: dKpJ7aNk
outputs: claude/native-transport-arms, 106bdd98c, PR 900 (draft)

## Resume

2026-12-25 19:33 UTC: Counted run 51828616413: 8 of 20 form jobs done, all success. Next: rows, summary, §11.
2026-12-25 19:13 UTC: Counted run 51828616413 still running (~85 min in; ~100 min expected). Next: rows, summary, §11.
2026-12-25 18:53 UTC: Counted run 51828616413 still running (~55 min in). Next: rows, summary, §11.
2026-12-25 18:34 UTC: Counted run 51828616413: 20 jobs running. Next: rows, summary, §11.
2026-12-25 18:23 UTC: Counted run 51828616413 at c0fd18e78 (protocol c373b0d79), 20 jobs. Next: download artifacts, strip runner prefix, rows/native/counted, summary.py --ref NQ and WT reading, page §11, line doc, done.
2026-12-25 18:06 UTC: Pilot run 51825288622 in progress; CHANGE row appended on the ledger (6a32b5751). Next: native-timeouts.json from pilot artifacts; mode counted.
2026-12-25 17:55 UTC: Mutants all fired (run 51823178945). Pilot pushed 840cc5c4f. Next: native-timeouts.json from the pilot's rows/*-pilot.timeouts.json artifacts; mode counted.
2026-12-25 17:38 UTC: Amended protocol 2834f9e0b (re-ask moment per arm, after smoke run 51820548735). Mutants run in progress. Next: pilot (mode pilot), native-timeouts.json from pilot artifacts, set page=protocol commit, counted.
2026-12-25 17:16 UTC: Smoke 1 found two harness faults (NWS socket read after exit; NQS late fill stream); fixed b1ba91a32, smoke again. Draft PR 900. Next: read smoke; mutants; pilot; counted.
2026-12-25 17:04 UTC: Protocol pushed 209ff169a. Smoke run 51818801866 (e64de93b5) in progress. Next: read smoke; then native-plan.json mode mutants with page=<protocol commit>, then pilot, native-timeouts.json, counted.
2026-12-25 17:00 UTC: 1d6a92a99: native arms in run.mjs + workflow native-transport-arms.yml; smoke run 51818468303 queued. Next: protocol page docs/transport/evidence/native-transport-arms.md pushed before counted; then mutants, pilot, counted via native-plan.json mode.
2026-12-25 16:57 UTC: lab-get ported, lab/native-arms built and smoked on loopback (all four arms exact). Next: native arms in run.mjs, the protocol page, the workflow, pilot.
2026-12-25 16:44 UTC: Branch claude/native-transport-arms at 851d5130c. Next: step (1) theory page docs/transport/evidence/native-transport-arms.md with protocol; then native client arms in lab/htj2k-transports/run.mjs (a Rust client binary) and a workflow.
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result

`docs/transport/evidence/native-transport-arms.md` on `claude/native-transport-arms` (draft PR 900 into `claude/release-v0`): protocol pushed before any counted row (2834f9e0b, amended c373b0d79), the run in §11.
Built: `lab/native-arms` (native clients of our raw QUIC, QUIC with the fill stopped at an ask, HTTP/3, HTTP/2, WebSocket), their arms in `lab/htj2k-transports`, a push-only workflow, the `lab-get` path ported; every mutant fired (run 51823178945).
Measured (runner run 51828616413, 2 560 visits, 10 forms × 2 runs, 20 Mbit/s relay, Linux runners, Chrome 158; host not saturated): outcome C on every lossy form.
HTTP/3 (hyperium on quinn) ties our QUIC on the fill; HTTP/3 and HTTP/2 jump in ×0.31–0.60 of its time; HTTP/2 and WebSocket fill ×1.02–1.13 slower; G not decided.
Our wire with the fill's streams stopped at the ask jumps in ×0.50–0.73: that part of our slower jump is what the server had written, the subject of JUMP-WAIT (PR 632), so no new fix row.
Without the browser our QUIC is at least as good as the page's WebTransport (F tie, JF better on 9 of 10 forms).
Bytes at 150 ms: quinn's senders offer twice the TCP arms', sent-bytes.md's known excess, nothing new to do. CPU: nginx's not counted, read for the client only.
Step (3), the platform's clients at a network change, appended as NATIVE-TRANSPORT-ARMS-CHANGE and its review.
Gate: `scripts/gate.sh` stops at its prerequisites in this container (no wasm-pack); CI's gate did not run on PR 900.
For the owner: no speed result says our transport earns its code, and none says a standard client replaces it; a standard HTTP/3 client (HttpEngine, URLSession) is a real candidate, decided by the network-change row.
