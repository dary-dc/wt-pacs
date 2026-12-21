state: done
started: 2026-12-21 17:52 UTC
heartbeat: 2026-12-21 17:57 UTC
by: e5s3jFo9
outputs: findings: claude/work-ledger docs/queue/SPLIT-RUN-PROTOCOL-REVIEW/findings.md (c7b03f539); PR 576 reviewed, not merged

## Plan

Decided: a blind review of SPLIT-RUN-PROTOCOL's §7 of `docs/transport/evidence/network-change.md` on
`claude/network-change-theory` (PR 576), read before its status file; findings here, nothing merged, no code, no run.
(1) Each arm of measurements 1 to 4 against §6: does §7 record what §6 says it records, and is each refutation §6
states the verdict rule's, unchanged. (2) CLAUDE.md §Measurement point by point: interleaving, mutation, page-cache,
latency or throughput, where the host saturates, the candidate rule (can each arm lose only on its merits: warm-up,
order, pace, reader state, voids applied alike). (3) The setup checks: each an intervention, each firm in theory.
(4) Round counts against the noise Arm A's run of 12-21 shows. Severity: blocker (the run would give a wrong verdict the
owner acts on), major, minor, nit. Blockers append `-FIX` and `-FIX-REVIEW` rows to the queue file.

## Resume

2026-12-21 17:56 UTC: 18:15 read §6, §7 at 9bded668d, PR 583's page and downloader, handover.py, arm A's rows; three blockers found (transport file over USB; fixed phase; early change); next: findings.md, then FIX rows appended, then done
2026-12-21 17:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of network-change.md §7 (claude/network-change-theory 9bded668d, PR 576), not merged. Findings: `docs/queue/SPLIT-RUN-PROTOCOL-REVIEW/findings.md`.
Held: §6's predictions and refutations quoted verbatim; every quantity a wait; the host cap named; C3, C4 and the voids close arm A's harness faults; C1-C8 are interventions.
B1: measurement 2 cannot show T: PR 583's page reads the transport file from its own origin, served over `adb reverse` (USB), so follow=always differs from off by ms and §6's refutation fires from the fixture.
B2: the switch at a fixed 8 s with a 937 ms pace fixes the phase (a ≈ 504 ms, derived), so 1's refutation (change precedes closed by > 0.3 s) is set by one constant; fix: a pre-drawn uniform offset per round, paired across arms.
B3: `change` also fires on rtt/downlink estimate moves (WICG draft, quoted); change=redial/recycle can fire early, dial into no route or on mobile, and lose to their implementation; the re-check covers only late or absent firing.
Major: M1 no noise rule; 2's one-R threshold ≈ the SE of two 10-round medians (62 ms, derived from arm A's rows); M2 rotation not Williams, 20 s settle under the old session's 29 s life.
Minor m1-m6 (follow=failure misplaced in 1; no pace=/askedAt on PR 583's page; time base; void reruns; 4's S + D formula; no advocates), nits n1-n2.
SPLIT-RUN-PROTOCOL-FIX and its review appended. The line doc is left to the fix row (no branch of this row's own). Gate not run: documents only, nothing merged.
In plain words: the plan is mostly sound, but as written the viewer test times a file fetched over the USB cable, every round cuts Wi-Fi at the same instant relative to the reader, and Chrome's "network changed" signal also fires when its speed guess moves; each would bend a verdict, and each has a short fix the fix row applies before any round runs.
