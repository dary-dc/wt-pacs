state: done
started: 2026-12-25 02:08 UTC
heartbeat: 2026-12-25 02:16 UTC
by: tUcimqmX
outputs: no branch; findings docs/queue/IOS-PAGE-THREADS-RUN-REVIEW/findings.md; PR 855 reviewed at 3b64e317a, not merged

## Resume

2026-12-25 02:14 UTC: 02:30: findings pushed (docs/queue/IOS-PAGE-THREADS-RUN-REVIEW/findings.md): no blocker, M1, m1-m3. Next: gate --quick --no-browser --parts lab,native on 3b64e317a, then ledger done.
2026-12-25 02:08 UTC: 02:15: claimed; reading PR 855 (claude/ios-page-threads-run 3b64e317a). Next: protocol vs rows, WebKit builds, W2/W4 vs predictions; findings in docs/queue/IOS-PAGE-THREADS-RUN-REVIEW/findings.md
2026-12-25 02:08 UTC: claimed. Next: the brief.

## Result

Blind review of PR 855 (`claude/ios-page-threads-run` `3b64e317a`, draft into `claude/ios-page-threads`): **no blocker**, not merged (the brief). Findings: `docs/queue/IOS-PAGE-THREADS-RUN-REVIEW/findings.md`.
* Protocol pushed before the first counted row: section added by `2d2f57652` 01:13:34 UTC; the counted run `51699962146` is that commit's (01:13:40); only the two listings and two pilots ran before.
* WebKit build read, not inferred: `CFBundleVersion` of each runtime's `WebKit.framework/Info.plist`, in the counted run's own artifact: iOS 26.5 `8624.2.5.10.4`, iOS 27.2 `8625.2.8.10.7`. The tag match is derived (not re-read here: no other repository open to this session).
* Rows: the counted artifacts equal the committed 90 rows; `verdict.py` gives the page's table. W2 rows load `http://127.0.0.1:8765/iso/` from the app's listener, isolated, shared, decoding; W4 rows record the `127.0.0.1` server-trust challenge, trust `ok`, echoes exact, with the loopback CA not in the simulator's store. Both E as predicted on both runtimes.
* Replication (measured): three later uncounted runs, same harness, give identical verdicts.
* M1: pilot 2 (same harness) had already given every outcome before the predictions were pushed (disclosed); the run replicates rather than tests. Text fix for the Results; no fix row.
* m1 runtime and SDK confounded (26.5/27.1 SDKs); m2 the `76xx` tag form quoted as the read build; m3 the workflow runs on doc pushes.
Fixtures: committed rows and the four runs' artifacts; nothing run on a simulator. Gate `--quick --no-browser --parts lab,native` green on `3b64e317a` (gate.log); the product part not run.
In plain words: the run was done as promised and its numbers check out: on the iOS 27.2 simulator the app's own page can use several threads; on 26.5 both loopback ways work. One caveat: the predictions were written after a trial run had already shown the answer, so the run confirms rather than predicts.
