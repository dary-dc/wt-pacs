state: done
started: 2026-12-22 02:53 UTC
heartbeat: 2026-12-22 03:01 UTC
by: wNjhwga4
outputs: docs/queue/PHONE-SITTING-PLAN/page.md (1a0dcdd4c); claude/phone-sitting-builds 6844f8528, CI run 50958338669 artifacts

## Resume

2026-12-22 02:59 UTC: CI run 50958338669 green at 301c21848 (both builds, checksums read); cell facts gathered; next: write docs/queue/PHONE-SITTING-PLAN/page.md in /tmp/wt-ledger, push, then ledger.py done
2026-12-22 02:55 UTC: Builds workflow pushed claude/phone-sitting-builds 301c21848; next: read its CI run, gather cell facts, write docs/queue/PHONE-SITTING-PLAN/page.md on the ledger
2026-12-22 02:53 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. Run sheet: `docs/queue/PHONE-SITTING-PLAN/page.md` (ledger `1a0dcdd4c`). Derived from the protocols; nothing ran on a phone or the lab host.
Builds (CI run 50958338669 at `claude/phone-sitting-builds` `301c21848`, both jobs green, checksums verified after download): the probe's two debug APKs from `349dd3fed` (JDK 17, Gradle 8.14.3) and the `aarch64-linux-android` switch client from `33756f7cc` (rustc 1.97.0, NDK r27c). The page lists each SHA-256. The line-doc push `6844f8528` started another run; the page cites 50958338669's artifacts.
Order: checks; the reading cell (m1–3); the fill; the native arms; **the cut**; viewer cells with Wi-Fi off; decode/memory; app-shell probe; local links; restore; HTTP/3 last, and only on the owner's word. The cut comes where the host's UDP 4434 and the one HOST-LOCK hold are freed and the phone's settings are restored. All swaps use the telemetry image on 4434. The native arms add `--raw-quic` and so get the server path rows.
Derived times: about 5 h for the first half and 3 h for the second. Mobile data: at most about 7 GB. Seeds are fixed now: 20261221 (§7) and 20261222 (native, decode).
Gaps named: G1, there is no TLS in `dev-server.py`, so the lab page has no HTTPS origin on the host. Until that is fixed, §7 runs its three-arm form and the fill and decode cells do not run. Also named: I2, M2 and W1r are unanswered; there is no battery reading per try; native I5–I8 have no harness mode.
Preconditions not met today: PRs 614 and 602 are not merged into `claude/lab-tools`, though both merge textually clean. The decode fix review has not run.
For the owner: the sitting is planned to the command. It is about 8 hours in two halves that can be split over a night and uses up to about 7 GB of mobile data. It installs two test apps and one test program and removes them at the end. It changes two settings and puts them back. Before its first half can run in full, it needs the two reviewed PRs merged and a small change so the lab host serves the test page over HTTPS.
