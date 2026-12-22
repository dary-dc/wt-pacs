state: done
started: 2026-12-22 03:04 UTC
heartbeat: 2026-12-22 03:09 UTC
by: RjjTaE8g
outputs: docs/queue/PHONE-SITTING-PLAN-REVIEW/findings.md (91ad7478c); fix rows PHONE-SITTING-PLAN-FIX, -FIX-REVIEW appended

## Plan

Blind review of PHONE-SITTING-PLAN (run sheet `docs/queue/PHONE-SITTING-PLAN/page.md`, builds on `claude/phone-sitting-builds`), against its brief and §Reviews.
1. Coverage: every cell of §The phone: one sitting has a command, build, time and stop rule; the brief's decisions (order, the cut, HOST-LOCK swaps on one UDP port, HTTPS origin, serve.py name, settings saved/restored incl. mobile_data_always_on, battery temperature) each answered with a reason.
2. Truth: each command, flag, path, port and commit cited is checked against the branches it names (exists, spelled so, does what the page says).
3. Builds: the CI workflow obeys the file's CI rules (own branch, push trigger, contents: read, no secret, pinned actions); checksums match the run's artifacts where readable.
4. Derived numbers (times, data) recomputed from the protocols; labelled derived.
5. Repo hygiene: no host name, address or serial; no vendor/person names.
Verdict: no blocker -> "ready to merge"-style pass (nothing to merge: a ledger page and a builds branch); blockers -> fix rows appended with their review.

## Resume

2026-12-22 03:04 UTC: plan pushed 475efbc3b; reviewing page.md (ledger 1a0dcdd4c) against branches lab-tools, native-switch-harness, phone-viewer-driver, app-shell-probe, phone-sitting-builds, phone-decode-memory; next: findings into docs/queue/PHONE-SITTING-PLAN-REVIEW/findings.md
2026-12-22 03:04 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of `docs/queue/PHONE-SITTING-PLAN/page.md` (ledger `1a0dcdd4c`) and `claude/phone-sitting-builds` `301c21848`. **Two blockers; not ready.** Fix rows PHONE-SITTING-PLAN-FIX and its review appended. Findings: `docs/queue/PHONE-SITTING-PLAN-REVIEW/findings.md`.
* Holding: both CI artifacts re-downloaded, checksums match the page and the cited commits (measured); the workflow keeps the CI rules; §7's Williams and three-arm orders and `o_r` match (recomputed); every flag and path cited exists at its commit; P1's two merges are clean (merged locally); G1 is real (no TLS in `dev-server.py`, and the dev web image lacks the lab page); viewer cells' 4.0 GB and 88 opens recompute.
* B1: steps 1–3 run `run-env.sh`'s `serve`, the laptop's podman recipe with a locally built telemetry image. The lab host cannot build and runs docker registry images. The server's build and route on the host are unnamed.
* B2: mobile data is about 11–13 GB (derived: the native arms alone 5–6.5 GB on dbts_a1), not "at most about 7 GB".
* Minor: m1 step 4's "up to 95 min" is not a bound (240 s cap → 5.9 h); m2 phone_net.py started twice; m3 radios restored through `settings put`; m4 a seed fixed where the decode protocol draws it; m5 "alone on the host" with the deploy up; m6 the hand checks have no commands. n1 firewall wording.
Nothing ran on a phone or the lab host. Fixtures: the cited commits; derived numbers only.
For the owner: the run sheet is close, but two things must be fixed first. It doesn't say which server build to start on the lab host, and the recipe it gives is meant for the laptop. And the sitting would use about 11–13 GB of mobile data, not 7, so check the SIM's allowance. The separate open item stays: the lab page needs HTTPS on the host before measurements 2 and 4 can run.
