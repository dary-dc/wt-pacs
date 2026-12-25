state: done
started: 2026-12-25 03:11 UTC
heartbeat: 2026-12-25 04:43 UTC
by: AX7Q8Q3P
outputs: claude/app-features-by-route fe9e12eaa, PR 838

## Resume

2026-12-25 04:43 UTC: results pushed fe9e12eaa (probe/51720677422/, Results/Verdict 5, owner's account, n12 line, line doc); next: line-doc size check merged onto claude/app-options, then ledger done
2026-12-25 04:36 UTC: counted run 51720677422 (579c26062) still running at 04:37; next as before
2026-12-25 04:17 UTC: counted run 51720677422 (579c26062) in its loads at 04:17; next: its artifact into probe/51720677422/, Results of Protocol 5, features-by-route.md n12 line, line doc
2026-12-25 03:57 UTC: setup run 51715508713 kept raw (probe/setup-51715508713/; trust store unreadable, I-net on bare cannot load: named not run); amendment b42f8d288, reader fix 579c26062 pushed; next: the counted run on 579c26062 (wkwebview-hashes), its artifact into probe/<run>/, Results of Protocol 5
2026-12-25 03:46 UTC: run 51715508713 still in its loads step at 03:47; next as before: its artifact into probe/51715508713/, Results 5
2026-12-25 03:27 UTC: run 51715508713 (wkwebview-hashes, ec44bb58b) in progress; gate --quick stops at prerequisites (no wasm-pack), log on the ledger; next: when the run completes, gh api .../actions/runs/51715508713/artifacts, unzip into docs/app/evidence/features-by-route/probe/51715508713/, write Results 5
2026-12-25 03:15 UTC: Protocol 5 pushed 890228dbf; code and job pushed ec44bb58b (wkwebview-hashes.yml fires on it); next: read the run (gh api repos/dary-dc/wt-pacs/actions/workflows/wkwebview-hashes.yml/runs), commit its artifact under probe/<run>/, write Results 5
2026-12-25 03:13 UTC: claimed 03:12; on claude/app-features-by-route (dc105da10): writing Protocol 5 in probe.md (hashes only, simulator without the CA, CA-trusted control interleaved, a wrong-hash control), then ios-hashes.sh + .github/workflows/wkwebview-hashes.yml; next: push the protocol, then the code, then read the run
2026-12-25 03:11 UTC: claimed. Next: the brief.

## Result

Done. On the iOS 26.5 simulator with no CA trusted, WKWebView (I-app) and Safari dial our server by `serverCertificateHashes` alone and carry 32 frames exact. A wrong hash is refused at TLS (client alert 46) whether the CA is trusted or not. Every cell agrees 3 of 3 (*measured*, run 51720677422 at `579c26062`; the protocol was pushed at `890228dbf` and amended at `b42f8d288`, both before the run). WebKit's source at `WebKit-7624.2.5.10.5` says the hash and a validity of at most 14 days decide, and it was quoted before the run (*theory*, which the run agrees with).
The keychain was shown empty: `bare`'s TrustStore.sqlite3 has 0 rows and `ca`'s has the CA's (`trust-store.txt`, read after boot and again after the loads).
I-net was not run on `bare`: its https page does not load untrusted in the shell (-1202, 6 of 6). Setup run 51715508713 is kept raw: its trust-store reader assumed a `sha1` column, fixed.
Fixtures: one runtime, iPhone 16 simulators on one macos-26 runner, a P-256 leaf of 10 days, three rounds. This is behaviour only, nothing about an iPhone or iOS 27.
Outputs: `probe.md` §Protocol 5, §Results of Protocol 5, §Verdict 5 and the owner's account. Also `lab/devices/features-probe/ios-hashes.sh`, workflow `wkwebview-hashes.yml`, the n12 line of `features-by-route.md` and the line doc; branch `claude/app-features-by-route` fe9e12eaa, PR 838.
Gate: `--quick` stops at its prerequisites, because there is no wasm-pack in this container (log on the ledger). The comment budget passes. CI's gate did not run on this branch. The line doc is 7356 bytes merged onto `claude/app-options`.
No product defect was found, so no fix row is needed. One harness note: the server overwrote the script's load markers in its log, and loads were matched by the job log's times instead.
In plain words: our viewer checks a fingerprint of the server's certificate, and on Apple's simulator that alone is enough. A simulator that trusted nothing of ours still connected and fetched every picture right, and a wrong fingerprint was always turned away. So an iPhone app needs no publicly trusted certificate for our fast connection, only a short-lived one whose fingerprint the page knows.
