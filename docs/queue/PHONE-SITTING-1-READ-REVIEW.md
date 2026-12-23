state: done
started: 2026-12-23 05:00 UTC
heartbeat: 2026-12-23 05:06 UTC
by: csQ8HCNP
outputs: ledger docs/queue/PHONE-SITTING-1-READ-REVIEW/findings.md (9394cc220); fix rows appended; PR 708 not merged

## Plan

Decided: whether PHONE-SITTING-1-READ's read and its design lines (PR 708, `claude/phone-sitting-1-read` 34ad0db15) hold, blind (§Reviews, measurement form).
1. Was the page with its rules pushed before the sitting's first counted run: page commit vs. first row's time.
2. Are the rows what the page says: the raw rows' fields and counts against the page's steps.
3. Recompute: rerun the read's tools on the raw rows, and recompute the headline numbers independently (cell S waits, the 2.23-2.93 s linger, the OS default move, link frame bands) by my own short script.
4. Each rule applied as written, not bent; "cannot be applied" where it cannot.
5. Claims inside fixtures (one S23, one evening, one series); derived/theory labelled.
6. The design lines on the branch: each change follows from the read; nothing outside the brief; no private names.
7. CI on PR 708; gate here as far as the container allows.
Ends "ready to merge: claude/phone-sitting-1-read, <commit>" or fix rows appended to the queue file.

## Resume

2026-12-23 05:04 UTC: 05:25 rows and tools recomputed independently (all reproduce); findings drafted: design lines overclaim S's split and §7 'explained', third-reading verdict bent. Next: gate on the branch, findings.md on the ledger, fix rows, done.
2026-12-23 05:00 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: PHONE-SITTING-1-READ reviewed blind; not ready to merge, two blockers, both labels on design lines (`docs/queue/PHONE-SITTING-1-READ-REVIEW/findings.md`).
Holds: the rules were fixed at ledger d63efa482 (22:05 UTC) before the first switch (00:27 UTC); the read's tools rerun to recomputed.txt byte for byte; an independent parser of the rows gives every cell S wait, every network interval (2.01-2.08 / 1.70 s, 2.23-2.93 s, 0.03-0.17 s) and every link median and band verdict as the read has them.
B1: transport/design.md and network-change.md §5 say "so the rest is the browser's noticing" as measured; it is derived across two evenings and assumes mobile carries packets at the OS's move, which the rows do not show.
B2: the third reading (fixed: 5.4-5.5 s) is called "seen" and §7 "explained"; measured 7.6 s, derived 5.7-6.1 s: not seen as written, consistent with (derived).
Minor m1-m6: lag 0.31 s not 0.33; step 2's CALLBACK_LOST 0.08 s; "Switching" lines name no network; fill-rate line not in tools; "maker sets it shorter" is theory; on-demand step medians 11.5-14.5 ms.
PR 708: docs only, link check no worse than claude/release-v0, budget and personal paths pass; full gate stops at prerequisites here, no CI on 34ad0db15.
Fix rows appended: PHONE-SITTING-1-READ-FIX and PHONE-SITTING-1-READ-FIX-REVIEW (not before 12-23 05:30). No line doc changed: this row has no output branch.
No owner decision.
