state: done
started: 2026-12-27 19:07 UTC
heartbeat: 2026-12-27 19:12 UTC
by: JVv1DYRx
outputs: claude/work-ledger d4af07d0b, findings.md; reviewed claude/iphone-named-buffer-live 0b08523fe (PR 1074), not merged

## Resume

2026-12-27 19:10 UTC: 19:25 UTC: read at 0b08523fe; write-after holds; source lines hold at WebKit-7625.2.8.10.7; found: link drops alignment the 7626 tag needs (wrapMapWithZeroedEdges copies), scheme arm builds its frame per fetch; next: check workflow + corrected docs, write findings
2026-12-27 19:07 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; two blockers, fix rows appended. Read claude/iphone-named-buffer-live at 0b08523fe (PR 1074), blind.
Holds: the write is after the sharing (addBuffer before the web view exists; the page reads A, asks, the app writes B and only then replies; a held string turned B, so a share, not a later copy). Every source line cited for iOS 27.2 is at WebKit-7625.2.8.10.7 at the line given. The amendment was pushed before the counted run 52155015626, and the table recomputes from its rows.
B1: the next train's tag (WebKit-7626.1.17.10.8, which the page also cites) shares only a span whose start and end are page-aligned (wrapMapWithZeroedEdges; otherwise a copy-on-write remap, i.e. a snapshot). The corrections ("any span of a read-only region is shared") and the link in words drop that rule.
B2: the scheme arm's app builds the 1 MiB frame on every fetch, inside the timed loop. So "0.4x" and "under half" may be overstated (theory: 0.5 to 1 ms of the 3.00). The direction holds unless that cost is over 1.8 ms.
m1: the 8625 to 7625 version match is derived from the tag's Version.xcconfig, not theory. m2: no mutant of the write itself. m3: the parts of the table's totals are separate medians.
IPHONE-NAMED-BUFFER-LIVE-FIX (frame built once, one rerun, text fixes) and its review are appended: docs/queue/IPHONE-NAMED-BUFFER-LIVE-REVIEW/findings.md. Gate not run (docs and a lab app; nothing merged); line doc not touched (no branch of this row's own).
For the owner: the finding stands that on iOS 27 the app can share memory live with our page. But the app must line that memory up on page boundaries, or a later iOS quietly hands the page a stale copy. The speed edge over today's route is likely smaller than reported until one rerun with a fair comparison. No decision is asked.
