state: done
started: 2026-12-06 00:49 UTC
heartbeat: 2026-12-06 00:50 UTC
by: ghyZijjs
outputs: claude/work-ledger f441dd125 (docs/queue/REVISIT-COST.md, Result items 5 and 6 and the owner's paragraph corrected in place); claude/revisit-cost 337483316 (revisit-cost.md §2 Scope names the second host), 3da3126ef (docs/lines/client.md); not merged, no PR
## Resume

Done 2026-12-06 00:50 UTC. Nothing to resume. REVISIT-COST-FIX-2-REVIEW is next.

## Result

1. B1: `docs/queue/REVISIT-COST.md` corrected in place, nothing dropped. Result item 5 now reads the scroll by its stalls (G = 1: cache 0 a pass, wire 26, 8.4 s; G = 8: cache 3, 0.3 s; A/A 4, 0.3 s; wire 4, 10.3 s; the second host's 0.1-0.3 / 0.1-0.2 / 8.4-10.1 s), item 6 names keeping the frames as the lever for a fast scroll back before the group length, the burst and the window, and the owner's paragraph says the same. Each is marked "Corrected 2026-12-06" with a pointer to `docs/client/evidence/revisit-cost.md` §2 at `claude/revisit-cost` `363543985` and quotes what it said before.
2. M1: `revisit-cost.md` §2's Scope names the review's second 4-vCPU cloud host for cell S at G = 8 (3 rounds).
3. The figures are those of `docs/queue/REVISIT-COST-FIX.md` Result item 2 (*measured*, cloud), copied, not re-derived; item 3's single step "mid-group at G = 8 nothing (0.97)" is still true and kept.
4. Fixtures and limits, unchanged: two 4-vCPU cloud hosts, headless Chromium, software AV1 decode and GPU, CPU-bound during a refill; `dbts_b1` at Q 8, G = 1 and 8, 50 frames; one relay form (`LTE`), no radio. Nothing for a phone.
5. No run, no product file; gate not run (docs only), `scripts/comment_budget.sh` ok on the branch.
6. No owner decision.

**For the owner, in plain words.** The first summary of the scroll-back test, the one you would read in the queue, still said that keeping frames on the device "does not help at all in the middle of a group of eight". That came from counting slow paints as waits, and the later check showed the opposite. I corrected those three passages where they stand, kept a note of what they said before, and pointed them at the evidence: scrolling back fast over frames kept on the device almost never waits, while fetching them again over a mobile-like link freezes for eight to ten seconds a pass. Storage speed does not matter; keeping the frames does. These are cloud numbers; no phone has been measured.
