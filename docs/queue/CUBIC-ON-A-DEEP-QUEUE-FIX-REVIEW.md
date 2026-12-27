state: done
started: 2026-12-27 01:16 UTC
heartbeat: 2026-12-27 01:21 UTC
by: nbRjeQJE
outputs: claude/work-ledger docs/queue/CUBIC-ON-A-DEEP-QUEUE-FIX-REVIEW/findings.md; verdict on claude/cubic-on-a-deep-queue a5ae4a590, PR 1019

## Plan

Decided: a blind review of PR 1019 at the fix's tip (a5ae4a590) against the brief and the review's findings; no code, no run beyond the models.
1. Read findings.md (B1, M1, m1–m5) and the fix's diff from 60fde01df to a5ae4a590: only the page, its model and design.md's line changed.
2. B1: recompute the drain round's steady state against its threshold by hand (read RTT m·r̂/r vs 1.25 m; the alarm 3 × least vs the cap's own 2.0–2.2 m); check the rule cannot trip on the reader's own queue.
3. Rerun the fix's model and the review's own-queue model against the new rule; compare to .out and the page's numbers.
4. M1 against quinn 0.11.19 cubic.rs; m1–m5 each on the page.
5. Merged-tree line-doc size; the gate as far as the container runs.
Ends "ready to merge: branch, commit" or fix rows (blockers/majors); minors gathered, not a row of their own.

## Resume

2026-12-27 01:21 UTC: findings pushed (ready to merge a5ae4a590; W1 to protocol); next: done
2026-12-27 01:16 UTC: claimed. Next: the brief.

## Result

Done: ready to merge: `claude/cubic-on-a-deep-queue`, `a5ae4a590` (PR 1019, into `claude/release-gather-13`; not merged by this row). Findings: `docs/queue/CUBIC-ON-A-DEEP-QUEUE-FIX-REVIEW/findings.md`.
Nothing outside the brief changed (the page, its model .py/.out, design.md's one line). The page's model reruns byte for byte.
B1 closed (derived): the drain round's read holds r̂·m in flight, so it passes while r̂/r < 1.25 and the round's least delay noise < 0.25·m; the 3 × least alarm sits above the cap's own 2.0–2.2 m.
An independent round model (probe_check.py, theory; least and filter learnt, from slow start, EWMA, 5 seeds, per-packet noise): no let-go on any of the four links over 30 s; own queue and fill agree with the page's (fill 0.991–0.999, under K1's ×1.02 tie).
M1 closed (read, quinn-proto 0.11.19 cubic.rs:102, :131, :160–161). m1–m5 handled as asked.
W1 (scope, not a fix row): with delay noise held over a whole round, Wi-Fi (10 ms base, 2.5 ms margin) lets go at 2–16 s in every seed (model); cellular and wired never do. The fallback is today's Cubic. Carried as one line into CUBIC-QUEUE-CAP-PROTOCOL's brief (log drain rounds on the Wi-Fi arm).
Minors m6 (W1's wording), m7 (§6 "exactly as today"), m8 (line doc not updated by the fix) for the gathering row.
Merged tree 5c2d687fe: line docs within 12 288 B; comment budget ok; gate stops at prerequisites (no WASM build, none installed); CI did not run; docs only.
For the owner: the corrected safety check works on a phone's own mobile line in both models: the 0.9 s → 0.2 s saving holds for the whole load, under 1 % cost. On home Wi-Fi, a delay wobble lasting longer than a round trip can make it switch the limit off within seconds, back to today's behaviour, never worse; the lab trial will watch for it.
