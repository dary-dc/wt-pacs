state: done
started: 2026-12-26 03:04 UTC
heartbeat: 2026-12-26 03:09 UTC
by: pLXKtaDY
outputs: docs/queue/IPHONE-MEMORY-DOORS-REVIEW/findings.md on claude/work-ledger (dfcd41e61); PR 954 not merged

## Resume

2026-12-26 03:08 UTC: rows = artifacts (both runs), every number recomputed, WebKit quotes hold; findings: B1 channel arm not pre-registered, B2 iOS 27 misattributed (uncommitted artifact of 51856917321), M1 webkit.buffers object on 26.5, M2 copy yardstick under clock; next: findings.md, fix rows
2026-12-26 03:04 UTC: claimed; reading PR 954 (claude/iphone-memory-doors 5e21bf46f) against §Reviews; next: protocol-before-runs check, recompute rows
2026-12-26 03:04 UTC: claimed. Next: the brief.

## Result

Done. PR 954 (claude/iphone-memory-doors at 5e21bf46f): not ready to merge, two blockers; not merged. Findings: docs/queue/IPHONE-MEMORY-DOORS-REVIEW/findings.md.
Holds: the protocol (12d9d110f) pushed before the counted run 51865418978 (76922e98e); both runs' rows byte-identical to their artifacts; every median, ratio, 18 of 20 and 0 of 20 recomputed; both mutants fail what they touch (read from the artifacts, not rerun); every WebKit line cited matches at WebKit-7626.1.17.10.8; line docs and comment budget pass with the branch merged onto claude/app-docs-gather (full gate not run).
B1: the data-channel arm, the verdict's one door, was never pre-registered (no prediction, not in the protocol; the page mutant's channel spoil undescribed).
B2: iOS 27's misses are put on the runner, but 51856917321's uncommitted artifact and two other jobs show the app launched and wrote no row at all (not even the JavaScriptCore row): cause unknown, "the app and job are ready" unsupported.
M1: iOS 26.5's page has webkit.buffers (an object; 26.2 undefined), unreported. M2: the copy yardstick sums 1 ms-quantized per-MiB intervals (rounds 1-9 ms), so P3's 2x test is noise. m1: P2 holds by source, not measured. m2: iOS 27 job details.
Appended: IPHONE-MEMORY-DOORS-FIX and IPHONE-MEMORY-DOORS-FIX-REVIEW (not-before 12-26 03:05).
No line doc changed: this review has no branch of its own.
Owner: none asked.
