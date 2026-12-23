state: done
started: 2026-12-23 14:59 UTC
heartbeat: 2026-12-23 15:03 UTC
by: CmZCAgxC
outputs: claude/work-ledger, a33f6f16d, docs/queue/ONE-CONNECTION-TRIAL-REVIEW/findings.md (PR 747 reviewed at fd044a96b)

## Plan

Decides: whether ONE-CONNECTION-TRIAL's page and verdict (PR 747, `claude/one-connection-trial` at fd044a96b) stand.
Checks, by §Reviews (measurement): (1) the page, theory and predictions pushed (af399a59a) before the first counted row's time;
(2) the rows are what the page says (arms, cells, rounds, seeded interleave, voids reported); (3) every quoted figure recomputed
from the raw rows with the page's own summary.py and an independent pass; (4) the claim stays inside the fixtures (stand-in,
one container, relay); (5) no arm below its best (the port's relay, PR's and REL's settings as in their own trial);
(6) the code: lab-only diff, nothing in server/ or client/, comment budget, the line doc's size on the merged tree.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file. Not merged (the row says so).

## Resume

2026-12-23 15:01 UTC: page pushed 14:19:27 before first row 14:20:27, page above Results unchanged; summaries recompute exactly, independent bootstrap agrees; found: J1 LTE vs PR misquoted (+378 is vs REL; vs PR +134 [95,327] n5), owner text 0.4-1.3 s should be 0.1-1.3; voids per arm unreported (PR 33/96). Next: code diff, arms at best, line doc size.
2026-12-23 14:59 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge. Two blockers. Fix row ONE-CONNECTION-TRIAL-FIX and its review appended. Findings: docs/queue/ONE-CONNECTION-TRIAL-REVIEW/findings.md.
Holds (checked): the page was pushed first (af399a59a at 14:19:27; first counted row 14:20:27) and nothing above §Results changed after. The rows are what the page says (288 = 3 arms x 2 cells x 4 forms x 12 rounds, Williams order, 0 errors, 73 void). summary.py rerun reproduces both summaries byte for byte, and an independent paired bootstrap agrees. Only lab/ and docs/ change. On the merged scratch tree: comment budget, line-doc size and links pass (links: the base's 3, no new one).
B1: "refuted on all three terms" counts the first picture, which the page itself puts down to the stand-in's relay hop. The J1 variant is left "owing a trial" with no row. The press term alone refutes (b), whatever the jump's rank: C ties PR on LOSS and DEEP18. Subtracting the hop gives a derived tie on both, and LTE cannot make two of three.
B2: J1 LTE against PR is quoted +378 [+253, +442] n 7. The summaries give +116 [+95, +327] n 4, or +134 n 5 with the top-up. The derived J1 does not hold on LTE. The owner text says "0.4 to 1.3 s"; the rows give 0.1 to 1.3 s.
Minor: m1, voids by arm (PR 33 of 96, REL 19, C 21), with no sign of bias. m2, bytes sent twice under C: "every form" and "one frame" are wrong. m3, the run ended 14:47, not 14:45.
Fixtures: as on the page. One 4-vCPU container, the link relay, dbts_b1, a stand-in relay; LTE X not read. Not run here: scripts/gate.sh (no wasm-pack); CI runs no gate on a PR into this base.
Plain words: the trial was run fairly and its numbers are right but three. Its conclusion stands: keep two downloaders. One shared connection is not faster than the pause already measured. The page should give that as the reason. The slower first picture comes from the test's go-between and would not happen in the product, so it is not a reason. Making the jump faster would not change the answer either. Some figures are wrong, among them one in the summary for you: the extra wait after a jump is 0.1 to 1.3 s, not 0.4 to 1.3 s. These are text fixes; nothing needs to be run again. Owner's decision: none.
