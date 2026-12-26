state: done
started: 2026-12-26 11:43 UTC
heartbeat: 2026-12-26 11:47 UTC
by: JRivkuV2
outputs: docs/queue/CONTROLLER-AND-LIST-PAGE/page.md on claude/work-ledger 270a89331

## Plan

Decided: a synthesis page only, no new claim; output `docs/queue/CONTROLLER-AND-LIST-PAGE/page.md` on the ledger.
Sources, reviewed by 11:43 UTC: the Results and pages of CONTROLLERS-BY-THEIR-SPEC (+FIX, FIX-2), CONTROLLERS-BY-THEIR-CODE (+FIX),
LINKS-AND-NEEDS (+FIX), CONTROLLER-DECISION (+FIX), CONTROLLER-RELEASE-DEFAULT (+FIX, FIX-2), LIST-EVERY-GESTURE-THEORY (+FIX),
LIST-BOUNDED-THEORY (+FIX), each with its review's verdict. Not reviewed, named as such: LIST-BOUNDED-TRIAL (review running),
LIST-GESTURES-TRIAL, LIST-PROPOSAL, LIST-IN-THE-PRODUCT-BRANCH (not run).
Steps: read Results and reviews; collect each number with its label and source; corrections = a later fix or review that changed
an earlier number (both quoted); draw one ASCII queue-and-jump example from a reviewed page, not new numbers; decisions from the
pages' owner-decision lines. Check: every number traced to a reviewed file (a source column), links copied whole from those pages.

## Resume

2026-12-26 11:45 UTC: 12:10: sources read (controllers, links, decision, release default, list rows). Next: write page.md under docs/queue/CONTROLLER-AND-LIST-PAGE/ and push
2026-12-26 11:44 UTC: 11:55: plan pushed (74fb126f9); read controllers/links results. Next: list rows' results, then write docs/queue/CONTROLLER-AND-LIST-PAGE/page.md
2026-12-26 11:43 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `docs/queue/CONTROLLER-AND-LIST-PAGE/page.md` on claude/work-ledger (270a89331). No new claim; every number copied from a reviewed page with its label (measured, derived, theory) and its source named.
(1) The links and the seven needs (links-and-needs.md, PR 950), the six controllers by specification, one drawn jump behind the tower's queue (914 · 255–346 · 189 ms, derived); start with `cubic-restart` (PR 959) and what gets worse; after: the lab candidate (PR 963), K1–K4, BBRv3 waiting on a pacer.
(2) The list gesture by gesture against today (list-every-gesture.md, PR 951, model): the whole list loses only the short burst back; only-new rejected.
(3) Eighteen corrections, each with the old and the new number.
(4) Five decisions, each with a recommendation and what happens if none is chosen.
Not reviewed, named so: LIST-BOUNDED-TRIAL (review running at the start); not run: LIST-GESTURES-TRIAL, LIST-PROPOSAL, LIST-IN-THE-PRODUCT-BRANCH. *(Corrected 2026-12-26 by CONTROLLER-AND-LIST-PAGE-FIX, review B1: this listed RUST-CLIENT-UNDER-CUBIC, done and reviewed at 10:44, PR 982; and K1–K3, reviewed by 07:59, K3 missed, no K4; both now on the page.)*
Official links checked 200 (RFCs, draft-07, Copa, Sprout, TS 23.501); the quinn PR pages refuse this container (403), linked as the code row read them.
No line doc changed: the output is on the ledger, no output branch. No code, so no gate.
For the owner: on a phone the danger is the tower's deep queue and silent slowdowns, not loss; no controller handles everything. The release should go back to CUBIC because quinn's BBR is broken in its code; the costs are written in PR 959. The whole wanted list beats today's asks on every gesture modelled but one short burst; the lab trial (not reviewed) kept today's messages by its rule.
Owner decision: merge PR 959 first; the other four are on the page's §4.
