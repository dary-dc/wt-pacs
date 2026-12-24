state: done
started: 2026-12-24 15:41 UTC
heartbeat: 2026-12-24 15:45 UTC
by: w1AFMZHE
outputs: findings docs/queue/MEMORY-BUDGET-FROM-DEVICE-REVIEW/findings.md (ledger 29fc1c1ff); reviewed claude/memory-budget-from-device 74254bdf1, PR 820, not merged

## Plan

Decides: whether PR 820's design (claude/memory-budget-from-device 74254bdf1) answers its brief's five parts and holds up; not merged (row's output).
1. Sources: re-open each quoted official page where reachable; quote must be verbatim and say what the page claims (free now, own limit, warning, what happens when ignored).
2. Our own use: recompute every derived MiB figure from the code at the branch tip (frame size, store, scratch, credits); check "not known" items name a measurement.
3. Rule: simplest first; floor 8 frames, whole groups; shrink/grow without swinging; what happens below the floor; theory labelled.
4. Browser and refuting test: least change or none; the test can refute the rule.
5. Rules of the file: nothing outside the brief changed (diff stat), names (no queue/lever words in docs/), comment budget, line doc, links.
Ends with findings and fix rows if blockers; minors gathered as the file's rules say.

## Resume

2026-12-24 15:42 UTC: 2026-12-24 15:42 UTC: plan pushed; §2 code and arithmetic checked (floor ~374 not ~340 MiB; AV1 out copy N×4P uncounted; cache optional). Next: sources §1, then findings file docs/queue/MEMORY-BUDGET-FROM-DEVICE-REVIEW/findings.md
2026-12-24 15:41 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/memory-budget-from-device` 74254bdf1 (draft PR 820): one blocker, four minors, not merged (the row's output). Findings: `docs/queue/MEMORY-BUDGET-FROM-DEVICE-REVIEW/findings.md`.
Checked: scope (four docs files, no code); merged onto `claude/release-v0` in a scratch tree without conflict, native line doc 11 566 bytes, check_links 3 unresolved as base; every §1 quote re-fetched 2026-12-24 and found verbatim (Windows, kernel, Apple incl. the memory-pressure WARN/NORMAL constants, Android incl. "Starting in API level 38"); every §2 default and size recomputed from the code (P 13.63 M, s 26 MiB, 4P 52 MiB, credits bound decoded frames to K).
B1 (*derived*): the AV1 decode path collects a second Vec<i32> (decode.rs `payload`), 4P per AV1 decoder, 156 MiB at N = 3 on a series the size of dbts_b_max, uncounted in §2, U and the floor; the floor's sum by the page's own terms is 374 MiB plus a coded frame, not about 340. Fix row MEMORY-BUDGET-FROM-DEVICE-FIX and its review appended (a page fix; no code while the native path is paused).
Minors: m1 the native cache is optional (default none, so a frame let go costs a fetch); m2 with a cache, eviction waits for writes; m3 iOS's ½ has no other apps to leave room for; m4 design.md Open 6 lists no options.
No line doc touched: the review owns no branch; the fix row updates `docs/lines/native.md`.
Fixtures and limits: a design, nothing run; numbers by arithmetic on dbts_b_max's shape; four secondary sources not re-fetched (named in the findings).
For the owner: the design is sound and its sources are real; one sum is wrong — the app holds about 150 MB more than the page counts while decoding the compressed (AV1) series — and is being fixed before you adopt the rule.
