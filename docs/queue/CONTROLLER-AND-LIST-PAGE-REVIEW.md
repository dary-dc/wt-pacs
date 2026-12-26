state: done
started: 2026-12-26 11:51 UTC
heartbeat: 2026-12-26 11:55 UTC
by: PXgR2eFZ
outputs: docs/queue/CONTROLLER-AND-LIST-PAGE-REVIEW/findings.md on claude/work-ledger eb1648494; fix row appended

## Plan

Decided: blind review of `docs/queue/CONTROLLER-AND-LIST-PAGE/page.md` (270a89331, by JRivkuV2) against its brief and plan; findings in
`docs/queue/CONTROLLER-AND-LIST-PAGE-REVIEW/findings.md` on the ledger; no code, so no gate and no mutants.
Checks, simplest first: (a) the brief's four parts present, plain words; (b) every number traced to the reviewed source the page names,
its label (measured, derived, theory) matching the source's; (c) "no new claim": nothing the sources do not say; (d) each correction quotes
both numbers as the sources do; (e) what is not reviewed is named so (state of each row read at 11:43); (f) links whole and official.
Blockers (a wrong number, a wrong label, a new claim, a reviewed-status wrong) append a fix row and its review; minors only are listed.
Ends "ready to merge: claude/work-ledger, 270a89331" (already on the ledger) or the fix rows.

## Resume

2026-12-26 11:52 UTC: 12:00: plan pushed (ca83daa07); sources extracted; two state errors found (RUST-CLIENT-UNDER-CUBIC and CONTROLLER-CANDIDATE-TESTS were done and reviewed before 11:43). Next: trace numbers, write findings.md
2026-12-26 11:51 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, blind (PXgR2eFZ; the page is JRivkuV2's): `docs/queue/CONTROLLER-AND-LIST-PAGE/page.md` at 270a89331 is not ready; findings in `docs/queue/CONTROLLER-AND-LIST-PAGE-REVIEW/findings.md` (eb1648494).
Holds: the four parts and the owner's paragraph are there; §1's link figures, the controllers' table, the drawn jump (914 · 255–346 · 189 ms), PR 959's ratios, §2's ten table rows, the upstream cost, LIST-BOUNDED-TRIAL's figures and §3's corrections traced to their sources with their labels; each cited PR's head is the commit named.
B1: two rows called open were done and reviewed before the page began: RUST-CLIENT-UNDER-CUBIC (10:44, PR 982: under cubic-restart no ~30 ms steps) and the candidate's K1–K3 (06:11 and 07:59: K3 missed, no K4); K3's 4 629 against 10 900 ms at 1 % also stands beside "gained nothing at 1 in 100".
B2: decision 4 says "the model says it should not [pause]" and recommends "leave a begun frame where it was", which `list-every-gesture.md` §8 counts as a rule under which it may pause; the source leaves it to the owner and a run.
M1: "what gets worse, from PR 959's own list" drops the fill under random loss (50.1 s at 1 % against 2.7 s) and the 12 000 B first flight. M2: "deprecated" is quinn PR 3014's, not 2481's. m1–m6 minors.
Appended CONTROLLER-AND-LIST-PAGE-FIX and its review. No code, no branch, no gate; official links not fetched here.
For the owner: the page's numbers are copied right, but it calls two finished results unfinished (the Rust client is fine under the new default; the lab candidate missed its test) and its fourth decision misstates what the model concluded. A fix row corrects it before you rely on it.
