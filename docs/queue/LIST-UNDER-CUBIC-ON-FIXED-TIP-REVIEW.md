state: done
started: 2026-12-27 18:26 UTC
heartbeat: 2026-12-27 18:30 UTC
by: T6Dam9zL
outputs: claude/work-ledger fd83d62fa (findings); fix rows appended; PR 1041 not merged

## Plan

Blind (§Reviews); this session wrote none of LIST-UNDER-CUBIC, its fix or the rerun. Reading `claude/list-under-cubic` at 2d03f483b (PR 1041).
1. Order: the "Rerun on the fixed rank" section's commit time against the first counted fixed-tip row's commit (git log of page and rows).
2. Build commit: the section names it; check it holds `claude/list-in-the-product` 13df05f20d or later (git merge-base --is-ancestor) and the rank fix (`Planner.listed` = `wants > 0`, a band per list).
3. Protocol: `git diff cc1a4388d..2d03f483b` on the protocol's sections (§1–§4): nothing rewritten, only the dated section added and §5 results.
4. Recompute tests 1–5 and the verdict from `lab/want-message/rows/fixed-tip-*.jsonl` with my own script (not under_cubic.py), then compare with under_cubic.py and §5.
5. The ef28a40eb counting change: read it against the protocol's definition of "a frame handed twice"; its test and a mutant.
6. Arms at their best? Claims inside the fixtures (one container, relay, headless Chromium, no phone).
Ends "ready to merge: branch, commit" or fix rows appended with their reviews. Nothing merged.

## Resume

2026-12-27 18:29 UTC: rechecked: order (page pushed 00:55:14, first row 00:58:18), build commit holds 13df05f20 and 24bef4c60, protocol unchanged since 623cb4e3b, every test recomputed by an own script (scratchpad rv/recompute.py, bytes.py), ef28a40eb's test and 2 mutants. Next: findings.md (B1 c725 RUN tie scored refuted; m1 580 not 600), fix rows, done
2026-12-27 18:26 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/list-under-cubic` `2d03f483b` (PR 1041) against the rerun's brief: findings in `docs/queue/LIST-UNDER-CUBIC-ON-FIXED-TIP-REVIEW/findings.md`.
Holds (read): §5 pushed 00:55:14 UTC, first counted row 00:58:18; the build `25ae007c3` holds `13df05f20` and the rank fix `24bef4c60`, and no server or client code changed after it; the protocol untouched (one additions-only hunk after §5's header).
Holds (recomputed by this session's own script from the 1 012 rows): every median, ratio, VOID count and first picture of §5; tests 1, 2, 5 pass, 3 and 4 fail as the page says; verdict "by link only", off on every link run. `ef28a40eb`'s test reruns, two mutants fail it.
Blocker B1: at c725 RUN is L 5 against T 4 ms on a held frame, the tie §3 predicted, yet §5 scores the prediction refuted and tells the owner "13 to 25 % slower" (a range from BURST, not a test cell, to that 1 ms). The verdict does not move: FLICK (934 against 762 ms) and SMALL's bytes (1.072) fail test 4 at c725 by themselves.
m1: set 2 is 580 visits, not 600. m2: no row carries the build commit. m3: test 3 has no millisecond floor.
Not ready to merge: LIST-UNDER-CUBIC-ON-FIXED-TIP-FIX (wording of §5 only) and its review appended. Nothing rebuilt or run on a link here; nothing merged.
Owner: whether half a millisecond on an image already shown should fail step 1 (test 3's letter) is yours.
