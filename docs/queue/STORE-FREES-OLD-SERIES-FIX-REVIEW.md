state: done
started: 2027-01-02 13:00 UTC
heartbeat: 2027-01-02 13:02 UTC
by: 3xW62TQt
outputs: claude/work-ledger 24a278c5d, findings.md; reviewed claude/store-frees-old-series 1b64fc57c, PR 1121, not merged

## Resume

2027-01-02 13:01 UTC: 13:05 UTC: reviewed fcab154aa/1b64fc57c: P1/P2 fail on 2ab444294 (5 checks); 7 mutants, 6 caught (test 6 catches own-freed), one survives (recent not re-read on retry: stale name kept, minor); spec quotes verbatim. Next: gate --quick log, findings, done.
2027-01-02 13:00 UTC: claimed. Next: the brief.

## Result

Holds: `claude/store-frees-old-series` at `1b64fc57c` (code `fcab154aa`, PR 1121), blind, node and the OPFS stand-in only; not merged: `docs/queue/STORE-FREES-OLD-SERIES-FIX-REVIEW/findings.md`.
B1's probes as tests: the tip's test against `2ab444294`'s `cache.js` fails 5 checks (P1, P2); ok at the tip.
Order re-read: one helper frees-and-retries for the frame's, the manifest's and `recent`'s writes; least recently opened other series first, a name missing from `recent` first; `recent` re-read at each try.
Series in use never removed: its mutant fails test 6. Six mutants redone by hand, each caught (`mutants.py`).
Spec quote (option (1) ruled out, not taken) checked verbatim at fs.spec.whatwg.org (21 Dec 2026): the timestamp is set only at creation.
Nothing outside the brief changed. Merged in a scratch tree onto `claude/ordered-list-only`: cache test ok, line docs within size.
m1 (minor, no fix row): a mutant reading `recent` once before the retries survives; it would leave a freed series' name in `recent` (bytes only).
Gate: stops at its prerequisites here (no transport WASM build, not installed): gate.log; the seven node tests near the cache pass, comment budget ok. CI not run on this base.
Client line doc left as the fix row wrote it (not this session's branch).
For the owner, in plain words: the fix does what the review asked. When the phone's storage is full, opening a study now makes room the same way saving an image does, so the study just opened stays on the phone and the oldest other one is deleted first. The study being read is never deleted. Nothing found blocks it.
Owner decision: whether to take eviction at all (§11.11 question 5, N7), and merging PR 1121 into `claude/ordered-list-only`.
