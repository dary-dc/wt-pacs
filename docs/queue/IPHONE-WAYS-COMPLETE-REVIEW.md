state: done
started: 2026-12-23 16:47 UTC
heartbeat: 2026-12-23 16:51 UTC
by: AzMnHbQY
outputs: docs/queue/IPHONE-WAYS-COMPLETE-REVIEW/findings.md on claude/work-ledger; reviewed claude/app-options 8919bf6e0, PR 707; fix row IPHONE-WAYS-COMPLETE-FIX

## Plan

Decided: a blind review of §9 of `docs/app/evidence/ways-into-an-app.md` on `claude/app-options` at `8919bf6e0` (PR 707),
against IPHONE-WAYS-COMPLETE's brief; not merged. Options, simplest first: (1) read §9 whole and check it against the brief's
checklist (every named way present, each judged on the brief's axes, socket marked, Android pass, bindings, advocates, gap
reader, two trials appended); (2) re-fetch a sample of the cited sources and check quotes verbatim and the four no-socket
finalists' claims (scheme handler body/worker reach, `addBuffer`, `isOpaque` + Metal under the page, JavaScriptCore);
(3) look for a way the list lacks. Labels (theory/derived/measured), fixtures and limits, public-repo names, comment and
line-doc budgets on a scratch merge into `claude/app-frameworks`. Ends "ready to merge: branch, commit" or fix rows
appended with their reviews; findings in `docs/queue/IPHONE-WAYS-COMPLETE-REVIEW/findings.md`.

## Resume

2026-12-23 16:50 UTC: 17:00: §9 at 8919bf6e0 read whole; WebKit quotes O105/O126/O127 checked verbatim at d34fe31ff (hold). Gap candidates sourced (2.5.1 SPI, Safari web extension native messaging on iOS, Android content://). Next: write docs/queue/IPHONE-WAYS-COMPLETE-REVIEW/findings.md, append fix row + review.
2026-12-23 16:49 UTC: 16:58: §9 at 8919bf6e0 read whole; WebKit quotes O105/O126/O127 checked verbatim at d34fe31ff (all hold). Next: verify gap candidates (SPI 2.5.1, Safari extension native messaging, Android content://), write docs/queue/IPHONE-WAYS-COMPLETE-REVIEW/findings.md, fix row.
2026-12-23 16:47 UTC: claimed. Next: the brief.

## Result

Done. Blind review of §9 of docs/app/evidence/ways-into-an-app.md on claude/app-options at 8919bf6e0 (PR 707): not ready to merge, three blockers; findings in docs/queue/IPHONE-WAYS-COMPLETE-REVIEW/findings.md.
Holds: every WebKit quote at d34fe31ff checked (re-fetched, verbatim): the transparent page (isOpaque), the named buffer's asUTF16String, the scheme's body, its main-thread hop and a worker's reach. The counts (34, 14, 5) recompute. The two trials it queued stand.
B1: the brief's per-way questions (copies, threads, a worker's reach, memory limits, away and back, App Store rules) are answered for a few rows, not for each. "Away and back" is answered for none.
B2: ways missing: the page's own WebSocket to the server; a Safari web extension's native messaging with the page in Safari (sourced); WebKit's private interfaces, ruled out by guideline 2.5.1; iOS shared memory (not found); Android's content:// provider.
B3: one helper advocated all five finalists, where the brief asks for one advocate each.
Minors: the answer's "only as a Latin-1 string" (two places) contradicts a13; the row order.
Appended: IPHONE-WAYS-COMPLETE-FIX and its review. The scratch merge into claude/app-frameworks is clean, and the line docs are within size. Nothing was run, and no line doc was changed: the review does not push to the reviewed branch.
For the owner: the list is careful and its sources are real. It is not yet complete. It misses the page's WebSocket and a Safari-extension way, and for most ways it does not say what happens when the app goes away and comes back. A fix row adds these. None of this changes the two ways tried next.
