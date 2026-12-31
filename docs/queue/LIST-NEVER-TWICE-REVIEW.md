state: done
started: 2026-12-31 18:36 UTC
heartbeat: 2026-12-31 18:45 UTC
by: cHTSjUa6
outputs: ledger docs/queue/LIST-NEVER-TWICE-REVIEW/ and queue-list fix rows at 0588ea6d38; nothing built; no PR

## Plan

Decided: whether LIST-NEVER-TWICE's page holds against its brief (plan items 1 to 4) and §Reviews; nothing built.
Checks, cheapest first: (1) rerun `check/orders.py` and its wider run, results byte-compared with the pushed ones;
(2) read the checker's rules against the page's pseudocode and the claim "every order": the events the brief lists
(lost, late, replaced list; landing; loss; eviction; reconnection) each present, the bounds stated; (3) redo the
seven faults and add mutants of my own to each survivor (`forget`, count, new connection), each must be caught;
(4) the model rerun (LIST-TWO-GAINS, LIST-SIMPLEST-SERVER arms) recomputed, and the derived 0.16 s / 0.87 s from
their inputs; (5) the simpler form looked for, the proposal under twenty lines, the jump away and back followed.
Ends "holds" or fix rows (a fix row and its review appended, needs of ORDERED-LIST-ONLY-BUILD extended).
Findings in `docs/queue/LIST-NEVER-TWICE-REVIEW/findings.md` on the ledger.

## Resume

2026-12-31 18:44 UTC: findings.md pushed (B1 cut frame never, B2 forget once per letting go, m1-m3); next: fix rows in the queue file, ORDERED-LIST-ONLY-BUILD's needs, coordination line, done
2026-12-31 18:42 UTC: orders_rev.py pushed: a frame cut on its way is never under 7' and R (CUT=1); deferred forget holds, forget-every twice; next: model counts, quotes, findings.md
2026-12-31 18:39 UTC: checker rerun: results.txt byte-identical; wider run running; next: read the checker's rules against the page, own mutants
2026-12-31 18:36 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/queue/LIST-NEVER-TWICE/page.md` at `19b3fa6145`: does not hold yet, two blockers, fix rows appended.
Findings: `docs/queue/LIST-NEVER-TWICE-REVIEW/findings.md`; checker with the added cases: `docs/queue/LIST-NEVER-TWICE-REVIEW/orders_rev.py`.
Holds (rerun): `results.txt` and `results-wider.txt` byte-identical; the seven faults caught; the model's 131 and 60 twice, 71 in AWAY-BACK and identical waits recomputed from `rows.jsonl`; §4's 0.16, 0.87 and 0.15 s redone (derived).
B1 (checked): a frame failed on its way (stream cut, envelope unreadable, `docs/WIRE.md` l. 33-36) is never sent again under A and under B; treated as had (forget, or re-dial), both hold, wider too.
B2 (checked): `forget` must go once per letting go; "every listed frame once had" sends twice and while held; a set of frames let go, named when listed, holds. Page state for 7' is that set.
Minors: a paraphrase in quotation marks; §4's slow start against the server's BBR-based controller; §3's events to name the cut.
Fixtures: 3 frames, 3 views, up to 4 moves, 2 losses, 1 re-dial, 3 frames on their way; model rows only (orders and bytes); nothing built, no phone, browser or lab host.
Appended LIST-NEVER-TWICE-FIX and LIST-NEVER-TWICE-FIX-REVIEW; ORDERED-LIST-ONLY-BUILD now also needs LIST-NEVER-TWICE-FIX-REVIEW done.
For the owner: the answer stands (lists alone cannot do it; `forget` is the smallest addition), but two rules must be added first: a frame that fails in transit counts as received, and a frame goes in `forget` once each time it is let go.
