state: done
started: 2026-12-21 22:48 UTC
heartbeat: 2026-12-21 22:52 UTC
by: mCtfa7VC
outputs: docs/queue/PATHS-PROPOSALS-REVIEW/findings.md on claude/work-ledger; reviewed claude/paths-inventory a9eb6ca0e (PR 595)

## Plan
Blind review of `claude/paths-inventory` (PR 595) against PATHS-PROPOSALS' brief and the reviews' brief (§The seven reviews).
(1) Each finding of `PATHS-INVENTORY-REVIEW/findings.md` (M1, m1-m5, n1-n2): closure checked in `docs/paths-inventory.md`.
(2) Each proposal: its claims re-read in the code at the release's tip (`origin/claude/release-v0`), every "deletes" list checked by
search, and argued against as well as for; the brief's required parts present (reason, strongest argument against, what is lost,
what it deletes, undo cost, what would change it; measure-first names measurement, rule, machine; decided rows say only so).
(3) Groups: buildable alone, simplest first, owner needs named. (4) The four stale lines: corrected and true at the tip.
(5) Docs rules: links (`scripts/check_links.py`), no history words in `docs/`, public-repo rule.
Findings as B/M/m/n in `docs/queue/PATHS-PROPOSALS-REVIEW/findings.md`; a blocker appends FIX/FIX-REVIEW (fix loop). Docs only; nothing merged.

## Resume

2026-12-21 22:51 UTC: findings pushed (docs/queue/PATHS-PROPOSALS-REVIEW/findings.md); next: append PATHS-PROPOSALS-FIX and -FIX-REVIEW to the queue file, then done
2026-12-21 22:48 UTC: plan pushed; reviewing claude/paths-inventory a9eb6ca0e against release aa8e4958e; next: re-read each proposal's claims by git grep at aa8e4958e, findings to docs/queue/PATHS-PROPOSALS-REVIEW/findings.md
2026-12-21 22:48 UTC: claimed. Next: the brief.

## Result

Reviewed `claude/paths-inventory` `a9eb6ca0e` (PR 595) against `claude/release-v0` `aa8e4958e`, blind; findings in `docs/queue/PATHS-PROPOSALS-REVIEW/findings.md`, each proposal argued for and against in its table.
B1: the gate fails on the PR's tip: `docs/lines/release.md` is 12 576 bytes, over 12 288 (the line-doc step, run here).
M1: C14 merges a branch that does not exist (`WireBuffers` has one path; `cap = 0` is a value). M2: D10 is the owner's open SELinux call (`deploy/README.md:868`), labelled candidate, "lost: nothing". M3: C9's and S2's measure-first name no decision rule.
m1-m6: missing per-proposal parts; groups do share files; X1 leaves out scoping the guard; C10 is a re-port and `readMin` is session code; S6's quinn-proto patch ships in every build; D11's hand use is unsourced. n1-n3: delete lists, one contradiction, counts.
The previous review's findings are closed; the four corrected lines are true at the tip; the link check matches the release (3 unresolved); the comment budget passes.
Fix loop appended: PATHS-PROPOSALS-FIX (`—`, latest 12-23 20:00) and PATHS-PROPOSALS-FIX-REVIEW. The line doc is not touched here (B1 is the fix row's). Nothing merged; no code; no fixture; the whole gate not run.
In plain words: most proposals hold, and the cheap removals stand. Before the owner reads it, the branch must pass the gate, C14 and D10 must be corrected, and the two measure-first items must say what result decides them.
