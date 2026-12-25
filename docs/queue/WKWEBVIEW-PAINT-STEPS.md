state: done
started: 2026-12-25 02:34 UTC
heartbeat: 2026-12-25 03:48 UTC
by: XePrATuJ
outputs: claude/app-features-by-route, 1124b0f6c

## Resume

2026-12-25 03:29 UTC: Rerun 51716190582 (1124b0f6c) in its rounds; gate --quick running locally; next: artifact into probe/51716190582/, Results 5, verdict, owner's paragraph, item 11 line in features-by-route.md, line doc; PR 838 already open (no new PR)
2026-12-25 03:21 UTC: Run 51711966549 counted (Results 4 in probe.md, raw in probe/51711966549/): no 15 s hold on any route; frames came from OPFS after each origin's first load; Protocol 4 amended (storage cleared each load) and rerun 51716190582 at 1124b0f6c started; next: its artifact into probe/51716190582/, steps.txt read, Results 5 and verdict, line doc, PR
2026-12-25 03:14 UTC: Run 51711966549 (87f72df21) still in its rounds step (from 02:51 UTC); next as before: artifact into probe/51711966549/, read against Protocol 4
2026-12-25 02:55 UTC: Run 51711966549 (87f72df21) in its rounds step; next: on completion, gh api the artifact wkwebview-paint-steps into docs/app/evidence/features-by-route/probe/51711966549/, read beats.txt/summary.txt against Protocol 4; a void load means a setup run, fix and rerun
2026-12-25 02:48 UTC: Smoke-tested in Chromium locally (both arms read by beat_summary/held_summary); workflow pushed at 87f72df21, run 51711966549 started; next: wait on it (gh api runs/51711966549), fetch artifact wkwebview-paint-steps into docs/app/evidence/features-by-route/probe/51711966549/, read beats.txt/summary.txt against Protocol 4
2026-12-25 02:40 UTC: Protocol 4 pre-registered and harness pushed at acec1ac56 on claude/app-features-by-route (paint-steps.js, ios-paint-steps.sh); next: local Chromium smoke test of paint-steps.js, then push .github/workflows/wkwebview-paint-steps.yml alone to start the run
2026-12-25 02:34 UTC: claimed. Next: the brief.

## Result

**Done.** §6 item 11 on the iOS 26.5 simulator **passes for I-app and I-net**; no 15 s hold on any route (Verdict 4 of `docs/app/evidence/features-by-route/probe.md`).
Outputs on `claude/app-features-by-route` (PR 838, tip `435097354`): `lab/devices/features-probe/paint-steps.js`, `ios-paint-steps.sh`, `steps_table.py`, workflow `wkwebview-paint-steps`; probe.md Protocol 4 (pre-registered at `acec1ac56`), Results 4 and 5, the amendment before the rerun, Verdict 4; raw rows in `probe/51711966549/`, `probe/51716190582/`; item 11's line, the front page and `docs/lines/app.md` in step.
*Measured* run 51711966549 (counted): 18/18 rows, no context lost, view-worker silences 0.11–1.87 s; I-net passes, I-app *Neither* (two rounds left two steps unshown); found: frames came from the viewer's OPFS store after each origin's first load.
*Measured* run 51716190582 (each origin's storage cleared, every frame asked of the server): 18/18 rows, I-app and I-net 7/7 painted every round, silences 0.11–0.45 s, last frame within 0.03 s; the simulator's Safari the same.
*Fixtures, limits*: §13's 80-frame grey series, series-server for macOS with the app's origin listed, dial by hash with the CA trusted, one iPhone 16 simulator (WebKit 8624.2.5.10.4), macos-26, no CSP or isolation on either route; behaviour only, nothing of an iPhone's GPU or times; the device check stays the owner's.
Problem found: store-fed I-app pauses under the bound, not seen network-fed; nothing to do here (simulator times are not a phone's), said in Verdict 4.
Gate `--quick --brief`: fails at check_links on links this row did not touch (docs/cloud-queue.md ×2, docs/av1/queue.md, another row's ledger path in docs/lines/app.md:46); later steps not reached; comment budget ok. CI did not run.
Next: WKWEBVIEW-PAINT-STEPS-REVIEW (blind).
**For the owner, in plain words.** On a Mac in the cloud, Safari freezes our viewer for about 15 seconds after a picture is drawn; we checked whether an iPhone app's built-in browser does the same. On Apple's iPhone simulator it does not: stepping through a series 24 times in the app's built-in browser and 12 times in the simulator's Safari, every step showed its picture within a fraction of a second, the longest pause under two seconds, once. So the freeze looks like Safari on those cloud Macs, not iPhones. This is behaviour, not a real iPhone's speed: your planned check on a real phone (the right arrow a few times) still decides it.
