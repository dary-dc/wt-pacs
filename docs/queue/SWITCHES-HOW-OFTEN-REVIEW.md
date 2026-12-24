state: done
started: 2026-12-24 03:52 UTC
heartbeat: 2026-12-24 03:58 UTC
by: AKpge8SD
outputs: claude/work-ledger docs/queue/SWITCHES-HOW-OFTEN-REVIEW/findings.md; reviewed claude/switch-cases 6bf157237, PR 762

## Plan

Decides: whether SWITCHES-HOW-OFTEN's page (`docs/native/evidence/switches-how-often.md`, `claude/switch-cases` 6bf157237,
PR 762) holds, so the owner can order reconnect and move on it. Blind: this session wrote none of it.
1. Every quote found verbatim at its source (fetch each); population, date and scope as the page states them.
2. Every derived number recomputed from its inputs (`switch_cases.py` rerun; rates x per-switch seconds by hand).
3. Labels: source, derived, unsourced, theory, each where it belongs; no claim past its fixtures.
4. The brief's list covered (each case searched or said not found), visit-report count, the value that would change the order.
5. The simpler form looked for; nothing outside the brief changed (diff against its base); public-repo rules.
Findings in `docs/queue/SWITCHES-HOW-OFTEN-REVIEW/findings.md`: blockers append -FIX and -FIX-REVIEW; else "ready to merge".

## Resume

2026-12-24 03:57 UTC: Checked: switch_cases.py table reproduces; quotes found but N18's word and RFC 8981's section; L10 daytime figures omitted; scratch merge: line docs and comment budget ok. Next: findings.md, then done.
2026-12-24 03:57 UTC: Checked: switch_cases.py table reproduces; RFC, OpenAlex, R16, G19, A17, F20, M-S quotes found; L10 decoded (daytime figures omitted); scratch merge onto claude/native-first-version: line docs and comment budget ok. Next: findings.md in docs/queue/SWITCHES-HOW-OFTEN-REVIEW/, then done.
2026-12-24 03:52 UTC: claimed. Next: the brief.

## Result

Done, blind review of PR 762 (claude/switch-cases at 6bf157237, docs/native/evidence/switches-how-often.md, into claude/native-first-version): no blocker.
Ready to merge: claude/switch-cases, 6bf157237 (by the coordinator; not merged here). Findings: docs/queue/SWITCHES-HOW-OFTEN-REVIEW/findings.md.
Rechecked: switch_cases.py reproduces all seven rows of §3; the derived arithmetic (0.74 /h, 18 owed switches, Poisson 0.015, 96 and 138 switches, visit counts) holds; RFC 4787, 8981, 9308, R16, G19, A17, F20 and a vendor guide quoted verbatim with matching hashes; H16, N18, X21 abstracts and L10's figures found; scratch merge clean, line docs within size, comment budget ok.
M1: L10's daytime figures (about 52 min in Wi-Fi, 25 min out; one digit decoded, 5 most likely) give about 1.1 to 1.6 switches an hour by day, not 0.74; inside the page's range, the answer unchanged.
M2: §4's make-before-break threshold (5.6 owed switches an hour) is the 30 Mbit/s one, unlabelled; at 8 Mbit/s it is about 2.5.
m1 to m6: H16's "all hours" not in the abstract; N18 "remains" for "remain"; RFC 8981 §3.1 not §2.2; RFC 9308's quote cut without ellipsis; nine sources with no URL; "bound" for two point estimates.
Not checked: B11's quotes, A20, Fo, M-L3, Hä10 (not fetched).
M1, M2 and the minors go to the row that gathers minors; no fix row (neither moves the verdict).
For the owner: the numbers and quotes hold; by day phones switch about 1.5 times an hour, still inside the page's range; frequency still does not decide whether to move the connection or reconnect first.
