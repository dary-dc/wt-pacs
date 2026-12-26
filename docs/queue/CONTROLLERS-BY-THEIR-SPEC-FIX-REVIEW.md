state: done
started: 2026-12-26 02:29 UTC
heartbeat: 2026-12-26 02:38 UTC
by: Zp25WSym
outputs: findings on the ledger (docs/queue/CONTROLLERS-BY-THEIR-SPEC-FIX-REVIEW/), PR 941 at c83313226 not merged, B1 open; CONTROLLERS-BY-THEIR-SPEC-FIX-2 appended

## Resume

2026-12-26 02:37 UTC: Findings pushed (7cb0050c1+): B1 (v3's 5-6 % 'upper bound' not one), m1, m2; next: append FIX-2 and its review to the queue file, then ledger.py done
2026-12-26 02:29 UTC: Claimed; reading findings, the fix's notes and the diff 4810db5c8..c83313226 on claude/controllers-by-spec; next: recompute B1-B3 independently, mutate the asserts
2026-12-26 02:29 UTC: claimed. Next: the brief.

## Result

Done, a blocker found: PR 941 (`claude/controllers-by-spec` at `c83313226`) is not ready to merge. Theory only; nothing timed, nothing merged.
Closed as asked: the 10 MB cap (B1), HyStart++'s CSS with K = 0 (B2, and the fix's extra step: 23–24 s to the buffer's top), BBRv3's per-ACK check and its `max` (B3), m1–m8. Every new quote is verbatim (sources refetched, hashes match), every number recomputed by hand. CI on the commit is green; the merged tree's links, comment budget and line doc fit.
B1 (new): "at most 5–6 % of the rate at 1 % random loss (an upper bound)" is not one. The draft keeps the cut's bound (`inflight_longterm`) past the next probe. It grows back 1, 2, 4… packets a round, each round tested again, and the next probe is precautionary. A packet-level model of draft-07's ProbeBW gives 7–8 % (only UP-sent losses tested) to 20–25 % (REFILL-sent too) at 1 %. That is derived on one flow, a fixed link and iid loss, a scale and not a result: `v3rounds.py`.
m1: three edge mutants of `inflight_too_high` survive `check()`. m2: the draft tests the threshold on each lost packet, from UP's start.
Appended: CONTROLLERS-BY-THEIR-SPEC-FIX-2 and its review. CONTROLLER-DECISION and CONTROLLER-AND-LIST-PAGE now wait on them. The line doc is on the page's branch and was left alone (not this row's branch).
Findings: `docs/queue/CONTROLLERS-BY-THEIR-SPEC-FIX-REVIEW/findings.md`.
For the owner, in plain words: the fix's numbers for the queue and CUBIC's start are right. One claim is too kind to BBRv3. When it backs off after a chance loss, it does not return to full speed at the next probe. It climbs back a few packets a round, and every round risks another back-off. At one packet lost in a hundred, our rough model puts the cost nearer a tenth to a quarter of the speed than "at most 5 %". BBRv3 still beats CUBIC under random loss, and BBRv1's lead over it grows.
