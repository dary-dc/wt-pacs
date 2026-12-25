# IOS-PAGE-THREADS-RUN-REVIEW: findings (2026-12-25)

Blind review of `claude/ios-page-threads-run` `3b64e317a` (draft PR 855 into `claude/ios-page-threads` `73dbc3542`):
`docs/native/evidence/ios-shell.md` §Which WebKit isolates the app's page (protocol, results, plain words), the
`docs/native/design.md` line, `lab/devices/ios-shell-probe/`, `.github/workflows/ios-page-threads.yml`, the line doc.
The reviewer wrote none of it. Fixtures: the branch's committed rows, the run artifacts of GitHub Actions runs
`51699962146` (counted) and `51702048621`, `51702072593`, `51702931279` (later pushes, same harness), downloaded
with the API; nothing run on a simulator. Not re-read: the WebKit source at `7624.2.4`, `7624.2.5.10.5` and
`7625.2.8.10.7` (no repository but this one is open to this session); the earlier review re-read the 7625 lines.

## Checked (each holds)

* **Protocol before the first counted row.** The section is added by `2d2f57652` (committed 01:13:34 UTC); the counted
  run `51699962146` is that commit's push run (`head_sha` `2d2f576…`, created 01:13:40). The only harness runs before
  it are `5d87fc249`, `b7a158613` (runtime listings), `b1fc15082` and `c7cf71495` (pilots 1 and 2), as the page says.
  `c7cf71495..2d2f57652` changes the workflow's rounds, the probe's README and docs only.
* **The WebKit build read, not inferred.** `run.sh:91-92` reads `CFBundleVersion` from
  `<runtimeRoot>/System/Library/Frameworks/WebKit.framework/Info.plist` (`simctl list runtimes -j`); the counted run's
  own `runtimes.jsonl` artifact gives `8624.2.5.10.4` (iOS 26.5, 23F77) and `8625.2.8.10.7` (iOS 27.2, 24B8117), as
  committed; the user agent (`iPhone OS 18_7`) is not used. The tag match is labelled derived, with `7624.2.5.10.4` not a
  tag and bracketed by two that are: sound, not re-read here.
* **The rows are what the page says.** The counted run's two artifacts, sorted, equal the committed
  `rows-2d2f57652.jsonl` row for row (90 = 15 checks × 3 rounds × 2 runtimes); `verdict.py` on them gives the page's
  table: every check one outcome in 3 of 3 rounds; i1c-plain on 26.5 is R by its rule and stated so.
* **W2 against its prediction.** Every w2 row's `href` is `http://127.0.0.1:8765/iso/…`, served by the app's
  `NWListener` bound to loopback (`Probe.swift` `LoopbackPage`); `crossOriginIsolated` true, the memory shared both
  ways, w2c-plain and w2c-global three 64×64 frames, w2-socket both echoes exact; with and without the ATS key. E as
  predicted on both runtimes.
* **W4 against its prediction.** Only the page's CA is added to the simulator (`run.sh:103` `add-root-cert ca.pem`); the
  loopback CA is bundled for the delegate only. Every w4 row records a `127.0.0.1:<port> NSURLAuthenticationMethodServerTrust`
  challenge and `loopbackTrustEvaluated: "ok"`, both echoes exact, the https page isolated. E as predicted, with the
  challenge the prediction names (the rule checks only the echoes; the rows carry the rest).
* **Replication** (measured, not in the page): the three runs after the counted one, same harness (`2d2f57652..3b64e317a`
  touches docs only), 90 rows each, give `verdict.py` output identical to the counted run's, the same two WebKit builds.
* No arm below its best found: W1 on 27.2 is shown with the global defined, W2 at a fixed port, W4 with the delegate.
* Line doc on the merge (a fast-forward of `claude/ios-page-threads`): `native.md` 12 270 bytes, within 12 288.

## No blocker

## M1: the predictions were pushed after pilot 2 had given every outcome

Pilot 2 (`c7cf71495`, one round, the counted harness) gives, check for check on both runtimes, the outcomes the
counted run gives (`verdict.py` on `pilot-c7cf71495.jsonl`), and the page's Disclosure says its rows were read before
the section was pushed. So "pre-registered" and "every row matches its prediction" carry no predictive weight: the run
replicates pilot 2, it does not test a prediction. The verdict stands (deterministic behaviour, five agreeing runs
counting pilot 2 and the three later ones), but the Results should say so in place of "the protocol above, pushed
before it", and add the three later runs as replication. Text only; no fix row (not a blocker under §Reviews).

## m1: runtime and SDK are confounded

Each runtime's app is built with a different SDK (26.5 / 27.1), as the page's Limits say. The verdict "iOS 27.2 isolates
the app's page" holds for an app built with SDK 27.1; an older-SDK build on 27.2 is not run. The source read (no SDK
check in the getter) predicts the same; the verdict line could carry "built with SDK 27.1".

## m2: the tag form quoted as the build

The verdict bullets and `design.md` say "WebKit 7625.2.8.10.7" and "7624.2"; the build read is `8625.2.8.10.7` /
`8624.2.5.10.4`, the `76xx` tag form derived. One word ("tag", or the read number) in each.

## m3: the probe workflow runs on every push

`ios-page-threads.yml` runs on every push to the branch, docs included: three uncounted macOS runs (`87a93de2f`,
`1bd30682d`, `3b64e317a`). A `paths:` filter on `lab/devices/ios-shell-probe/**` and the workflow would stop it.

Verdict: no blocker; M1, m1 to m3 for whoever next edits the page. Not merged (the brief).
