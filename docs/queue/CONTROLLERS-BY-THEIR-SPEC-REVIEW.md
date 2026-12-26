state: started
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:36 UTC
by: LqnorPL1
outputs: (none yet)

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
