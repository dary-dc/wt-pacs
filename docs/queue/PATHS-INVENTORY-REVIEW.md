state: done
started: 2026-12-21 20:23 UTC
heartbeat: 2026-12-21 20:27 UTC
by: yH1f24dt
outputs: docs/queue/PATHS-INVENTORY-REVIEW/findings.md on claude/work-ledger 96307617e; reviewed PR 595 (claude/paths-inventory d4f389a3e); not merged

## Plan

Decided by the brief: a blind review of `docs/paths-inventory.md` (PR 595, `claude/paths-inventory` d4f389a3e) against
`claude/release-v0` aa8e4958e (the inventory's base, still the tip); findings only, nothing merged or removed.
1. My own sweep first, before reading the page's rows: grep `client/`, `server/`, `deploy/`, `common/` for query params,
   env vars, CLI flags, cargo features/cfg, build variants, option objects with alternates; list the places.
2. Re-read every row of the page in the code: paths, default, users (product/lab/tests via grep of `lab/` and tests),
   what removal deletes; each claim right, wrong or unverifiable.
3. Compare my sweep with the rows: places missed.
4. Each "decided" traced to its quoted source in `docs/lines/coordination.md` and the queue amendments.
5. The cross-origin isolation section and the four stale doc lines checked against the code and docs.
6. Findings (blocker / minor / nit) in `docs/queue/PATHS-INVENTORY-REVIEW/findings.md` here; a blocker appends the fix
   rows (the review fix loop).

## Resume

2026-12-21 20:25 UTC: client and deploy rows re-read; decided quotes traced (all found); waiting on the server sweep; next: server rows S1-S11, then findings.md
2026-12-21 20:25 UTC: client sweep done (C12 'no user' wrong: 16 lab files set ?view=); next: trace each decided quote, X1, then merge agents' server/deploy sweeps; findings to docs/queue/PATHS-INVENTORY-REVIEW/findings.md
2026-12-21 20:23 UTC: plan pushed; next: own sweep of client/server/deploy/common at aa8e4958e, then re-read each row of docs/paths-inventory.md (git show origin/claude/paths-inventory:docs/paths-inventory.md)
2026-12-21 20:23 UTC: claimed. Next: the brief.

## Result

done: blind review of `docs/paths-inventory.md` (PR 595, `claude/paths-inventory` d4f389a3e) against `claude/release-v0` aa8e4958e, the tip. Verdict: **no blocker**, not merged. Findings: `docs/queue/PATHS-INVENTORY-REVIEW/findings.md` (96307617e).
- Every row re-read in the code. The client, server and deploy were each swept blind before the page was read. Every "decided" was traced to its verbatim source, and all of them hold. X1's core claim holds, and the four stale doc lines are confirmed.
- M1: the short list's item 6 ("C10's three keys") includes `recycleAtBytes`, which `claude/delete-lab-hooks` deletes. The owner kept it on 12-09 ("(2) `recycleAtBytes` kept"). Item 6 should name two keys.
- m1: C12's "no user sets it" is wrong. Eight lab files set `?view=`, and two of them still send the refused `?view=page`.
- m2: `VISIT_REPORTS` is the owner's decided deployment switch (12-18), not just a lab switch.
- m3: some lab-lever fields compile into the default build, so they are not entirely "off the product build".
- m4: places missing include `--allow-origin`, the bind fallback, `?overlay`/`?strip`, `check_equivalence.sh --cert` and the `:sha-stats` tag.
- m5: X1 omits the nginx comment's stale "degrades silently" clause, and the lab's memory measure, which needs isolation.
- Fixtures: none. This is a text-search reading of one commit; nothing was run.
In plain words: the inventory is right where it counts. One item on its short list would delete a setting the owner said to keep, and should be cut to two keys. The rest are small corrections and a few switches it missed.
Owner: settle the short list with M1 applied. That is a one-line change by PATHS-INVENTORY's author or at the owner's reading. No fix row has been appended, because nothing blocks.
