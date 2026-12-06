state: done
started: 2026-12-06 01:10 UTC
heartbeat: 2026-12-06 01:12 UTC
by: qoayvRMZ
outputs: findings in this file, from claude/work-ledger f441dd125 (docs/queue/REVISIT-COST.md) and claude/revisit-cost 363543985, 337483316, 3da3126ef; no blocker; claude/revisit-cost 2e57336ce (docs/lines/client.md); nothing merged, no PR
## Resume

Done 2026-12-06 01:12 UTC. Nothing to resume. No blocker, so no fix row appended; one minor (M1, a word in the owner's paragraph) left for the coordinator.

## Findings

Read blind: `git show f441dd125` (the three corrected passages of `docs/queue/REVISIT-COST.md`), `revisit-cost.md` §2 at `claude/revisit-cost` 3da3126ef (the same §2 as 363543985 but the Scope's clause from 337483316), `docs/queue/REVISIT-COST-FIX.md` Result item 2. Then cell S re-derived from the raw rows before reading anyone's summary of them.

**Re-derivation** (*derived*, Python over `lab/revisit-cost/rows/cloud-2026-12-05.jsonl` and `review-rerun-g8-S-2026-12-05.jsonl` at 3da3126ef; counted = not void and arm held; a stall = a step with `decodedBefore` false; percentile index floor(p n), as summary.mjs):

| G | arm | n | stalls a pass, median [min max] | stall p50 / p90 ms [min max] | stalled a pass, median [min max] |
| --- | --- | --- | --- | --- | --- |
| 1 | cache | 15 | 0 [0 0] | — | 0 s |
| 1 | wire | 21 | 26 [24 29] | 320 / 447 [41 653] | 8.42 [6.09 9.94] s |
| 8 | cache | 20 | 3 [2 4] | 85 / 141 [29 229] | 0.30 [0.19 0.45] s |
| 8 | AA | 21 | 4 [2 4] | 94 / 132 [29 190] | 0.31 [0.17 0.45] s |
| 8 | wire | 21 | 4 [4 4] | 2686 / 3179 [1210 3358] | 10.31 [7.97 11.49] s |
| 8, second host | cache / AA / wire | 3 each | 1-4 / 1-2 / 4 | 56, 178 / 79, 103 / 2378, 2986 | 0.11-0.33 / 0.06-0.15 / 8.44-10.10 s |

* **Item 5** (corrected): every figure matches the rows and §2 (0; 26, 320, 447, 8.4 s; 3, 85, 141, 0.3 s; 4, 94, 132, 0.3 s; 4, 2686, 3179, 10.3 s; the second host 0.1-0.3, 0.1-0.2, 8.4-10.1 s). The A/A's 0.06-0.15 s is written 0.1-0.2, as §2 writes it; no reading moves. The quoted old wording ("G = 1 waits on 6 steps ... G = 8 on about 10 either way") is the text of b8ad5cddf verbatim, and "a count of steps over 50 ms ... mostly paint" agrees with §2 (G = 8: 166 of 227 cache and 74 of 158 wire slow steps on decoded frames; G = 1 cache 86 of 86).
* **Item 6** (corrected): "under 4 %" is item 2's 1.4-3.8 %; "0 to 0.3 s ... against 8.4 to 10.3 s ... at both G" matches; the order (frames kept, then group length, burst, window) is §2's *premise* (1) to (4). The old wording is named, not dropped.
* **The owner's paragraph** (corrected): the retracted sentence is gone and quoted in its marker ("does not help at all in the middle of a group of eight", verbatim); single step 60-100 ms with the mid-group tie is item 3 and §2's T3; "eight to ten seconds a pass" is 8.4 and 10.3 s (second host 8.4-10.1). One word does not hold: M1.
* **Nothing of the retracted reading left standing.** Searched the ledger (`grep -rn` for "either way", "does not help at all", "store is not the lever", "6 steps from the cache", "waits alike") and `claude/revisit-cost`'s `docs/design/client.md`, `docs/client/design.md` and `docs/lines/client.md`: every hit is a corrected marker or unrelated. Items 1-4 hold as written (item 3's single-step "mid-group at G = 8 nothing (0.97)" is §2's T3). `docs/design/client.md` §4's line says the same as the corrected record.
* **The pointer.** The markers cite §2 at 363543985, as the brief asked; that commit has the stall table and the re-run; the Scope's second-host clause is one commit later (337483316). Not a fault.
* **M1 (minor, not blocking): "three short ones of under a tenth of a second with groups of eight"** in the owner's paragraph (the same words in REVISIT-COST-FIX.md's and REVISIT-COST-FIX-REVIEW.md's paragraphs). From the rows, 44 of the 68 cache stalls at G = 8 are under 100 ms; p90 is 141 ms and the longest 229 ms (§2: "29 to 229 ms, a decode or two"). "About a tenth of a second each, the longest a quarter" would be true. The conclusion does not move (0.3 s a pass against 10.3 s).
* **N1:** item 7 still reads "one 4-vCPU cloud host": true of the run it describes; the second host is named in item 5 and in §2's Scope. Left as is.
* No product file, no lab file touched by the fix; comment budget not concerned (docs only); gate not run (nothing to gate).

## Result

1. REVISIT-COST-FIX-2 closes REVISIT-COST-FIX-REVIEW's B1: Result items 5 and 6 and the owner's paragraph of `docs/queue/REVISIT-COST.md` are corrected in place, each marked "Corrected 2026-12-06", each quoting what it said and pointing at `revisit-cost.md` §2.
2. Every corrected figure re-derived from the raw rows matches §2 and the fix's Result item 2 (table above); no retracted wording left standing on the ledger or the branch. M1 of REVISIT-COST-FIX-REVIEW closed (§2's Scope names the second host).
3. One minor: the owner's paragraph calls the three G = 8 cache stalls "under a tenth of a second"; about a third of them are longer (p90 141 ms, max 229 ms). No fix row appended; one phrase, left to the coordinator.
4. Fixtures and limits, unchanged: two 4-vCPU cloud hosts, headless Chromium, software AV1 decode and GPU, CPU-bound during a refill; `dbts_b1` at Q 8, G = 1 and 8, 50 frames; one relay form (`LTE`), no radio; 15-21 passes an arm, 3 on the second host. Nothing for a phone.
5. No owner decision. The REVISIT-COST chain is closed; the phone's command (§3) waits for the next phone round.

**For the owner, in plain words.** The scroll-back test's first summary said that keeping frames on the device did not help in the middle of a group of eight. That was wrong, because it counted slow drawing as waiting, and it has now been corrected where you would read it. I checked each corrected sentence against the raw measurements without looking at anyone's summary first, and they all match. Scrolling back fast over frames kept on the device, the viewer almost never waits: never with single frames, and with groups of eight about three short pauses a pass, about 0.3 s in all. Fetching the same frames again over a mobile-like link freezes the scroll for eight to ten seconds a pass. So how fast the storage is does not matter; keeping the frames does. One small inaccuracy remains: the summary calls those three pauses "under a tenth of a second", but about a third of them last longer, up to a quarter of a second. It does not change the conclusion. These are cloud numbers; no phone has been measured.
