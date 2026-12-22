state: done
started: 2026-12-22 03:55 UTC
heartbeat: 2026-12-22 03:58 UTC
by: wjfwX8XC
outputs: docs/queue/PHONE-SITTING-PLAN-FIX-REVIEW/findings.md (29a80f3f9); fix rows PHONE-SITTING-PLAN-FIX-2, -FIX-2-REVIEW appended

## Plan
Blind review of PHONE-SITTING-PLAN-FIX (page.md 1a0dcdd4c -> f1a6045ee) against `docs/queue/PHONE-SITTING-PLAN-REVIEW/findings.md` and §Reviews.
1. B1: the image tag and commit exist (image run green, features as stated); the `docker run` line's flags read against `run-env.sh` serve, the server's CLI and the seccomp path at that commit; where rows land and how they leave the host.
2. B2: data per step recomputed from the series' sizes cited; the total and the owner's line agree; the cut order is stated.
3. m1-m6, n1 each as the findings word them.
4. Nothing else changed: every hunk of the diff maps to a finding.
5. Hygiene: no host name, address, serial or private names.
Verdict: no blocker -> "ready to merge: ledger page, commit" (nothing to merge on a branch); blockers -> fix rows appended with their review.
## Resume

2026-12-22 03:56 UTC: 2026-12-22 03:56 UTC: B1 read: the named image aa8e4958e lacks the path rows' remote (added by 9d1c98fe4 on lab-tools, not 'only tests'): C5, m3 refutation, native I1/I2 need it -> blocker. Next: B2 recompute, minors, nothing-else diff, then findings.md in docs/queue/PHONE-SITTING-PLAN-FIX-REVIEW/
2026-12-22 03:55 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of PHONE-SITTING-PLAN-FIX (`docs/queue/PHONE-SITTING-PLAN/page.md`, ledger `1a0dcdd4c` to `f1a6045ee`). **One blocker; not ready.** Findings: `docs/queue/PHONE-SITTING-PLAN-FIX-REVIEW/findings.md`; PHONE-SITTING-PLAN-FIX-2 and its review appended.
* Holding: the image `wt-pacs-server:aa8e4958e…-dev` exists (image run 50850980886 green, all four jobs; dev features as stated). The `docker run` line matches `serve`'s flags, variables, seccomp and limits. The rows leave by `docker cp`. B2's 11–13 GB recomputes (10.8–13.0), and so do its cut order and `--rounds 6`. m1–m6 and n1 are closed as worded. Every hunk maps to a finding. No host name, address or serial.
* B1 (not closed): the page says `claude/lab-tools` adds "only server tests" over `aa8e4958e`. In fact `9d1c98fe4` adds the path rows' `remote`, which is not in `claude/release-v0` or its image. With the named image, C5 reads one `null` and measurement 3 stops. §5.3's I1 and I2 cannot read the new address either. Fix: the dev image of a release commit holding `9d1c98fe4`, or a CI-built image of P1 loaded on the host.
* Minor: m1 `$SW` appends the checks' net rows to the reading cell's net log; m2 C7's warm-up runs as a fill, not at 937 ms; n1 `up`'s fixed `sleep 3`.
Nothing ran on a phone, on the lab host or under docker. Fixtures: the cited commits; derived numbers only. The line doc on `claude/phone-sitting-builds` is not pushed, because a push there reruns the builds (as the fix row noted).
For the owner: the corrected run sheet is close, and its data estimate of 11–13 GB checks out. But the server image it now names is older than the lab code the sitting needs. That image doesn't record which network address the phone is using, and three of the sitting's checks depend on that. Either the lab tools have to be merged into the release so a new image gets built, or the image is built separately and copied to the lab host.
