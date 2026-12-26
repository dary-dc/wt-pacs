state: done
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:37 UTC
by: LqnorPL1
outputs: docs/queue/CONTROLLERS-BY-THEIR-SPEC-REVIEW/findings.md on claude/work-ledger b60dfaf99; reviewed claude/controllers-by-spec 4810db5c8, PR 941, not merged

## Plan
Decided here: whether `docs/transport/controllers.md` and `controllers.py` on `claude/controllers-by-spec` 4810db5c8 (PR 941) hold; blind (by GiTzUupC, this is LqnorPL1); not merged.
1. Every quotation against its source at the named revision (RFC 9002, 9438, 9406, 9330-9332, 3819, BBR draft-00, draft-ietf-ccwg-bbr newest, Copa, Prague, others cited): verbatim or not.
2. Every equation against its source; every derived number recomputed independently (own script, not controllers.py), and controllers.py run, its check() and its mutations redone.
3. The brief's coverage: each controller's frame complete (signal, state, settled rate/queue, events, ramp, share, authors' limits); links; our traffic; where theory cannot order.
4. Three advocates (CUBIC, BBRv1, BBRv3): the strongest sourced case each would make against the page; each holds or is answered.
5. Findings as blocker / minor in docs/queue/CONTROLLERS-BY-THEIR-SPEC-REVIEW/findings.md; blockers append a fix row and its review to the queue file; else "ready to merge: branch, commit".
Checked by: each finding names its line, its source and the fix it asks.

## Resume

2026-12-26 01:36 UTC: 02:20 UTC: quotes checked (all verbatim in their sources at the pinned hashes), derivations redone; three blockers found (in-flight cap, HyStart++ queue, v3 probe-crossing chance); next: findings.md, fix rows, done
2026-12-26 01:31 UTC: 01:45 UTC: plan pushed; page and script read, controllers.py run (check passes); next: fetch sources to scratchpad src/, check quotes and equations, own recompute
2026-12-26 01:28 UTC: claimed. Next: the brief.

## Result

done 2026-12-26: blind review of `claude/controllers-by-spec` 4810db5c8 (PR 941), not merged; three blockers, fix row CONTROLLERS-BY-THEIR-SPEC-FIX and its review appended. Findings: `docs/queue/CONTROLLERS-BY-THEIR-SPEC-REVIEW/findings.md`.
Sources fetched again, every SHA-256 prefix matches; every quotation verbatim; every equation as its source writes it; RFC 9438 Tables 1–2 reproduce. BBR paper still 403 here.
B1: in flight capped at one stream's 6 MiB credit, but the release sends a stream per frame; under the real 10 MB cap the cellular median's loss-based queue is 500–725 ms (not 463) and the 2.1 MB jump up to 914 ms (not 652); Wi-Fi 165–240 (not 221); the buffer overflows each sawtooth (D).
B2: HyStart++ does not leave ~4 ms of queue: CSS grows ×3 over 5 rounds and CUBIC then grows convexly (RFC 9406 §4.3, RFC 9438 §4.10); the fill's standing queue is the same as without it.
B3: BBRv3's probe-cut chance at 1 % is ~0.22–0.28 a round with the draft's per-ACK check (not 0.07–0.09), and the cut is max(tx_in_flight, 0.7·target), not 0.7 of the target; the direction stands, its size not derived.
m1–m8: seven mutations survive check(); v1/v3 jump numbers on different footing; Copa's 3.2 ms top and its jitter calibration; HyStart++ jitter; deterministic-loss model; `bbr` is the release's default; a column label; the queue's scope in the summary.
Advocates (CUBIC, BBRv1, BBRv3): none reverses a verdict; the owner's-assumption answer ("half right") stands, its numbers move.
Merge onto claude/release-v0 2c2fc1849 clean; comment budget ok, line docs within size, 3 pre-existing unresolved links; full gate not run here, CI not run.
For the owner: the page's sources and formulas are right, but three of its sums are not. The server can have about 10 MB in flight, not 6 MiB, so on a typical cellular link CUBIC's queue is fuller and a jump waits up to ~0.9 s, not 0.65. CUBIC's careful start does not keep that queue short. And BBRv3 trims its speed on random loss about three times as often as the page says. The conclusions hold; the numbers get corrected before the decision uses them.
CONTROLLER-DECISION needs only this review: until the fix lands it should read the findings file beside the page.
