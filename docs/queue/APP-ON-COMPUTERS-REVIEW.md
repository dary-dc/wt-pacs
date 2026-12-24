state: done
started: 2026-12-24 21:29 UTC
heartbeat: 2026-12-24 21:34 UTC
by: qb75cjie
outputs: docs/queue/APP-ON-COMPUTERS-REVIEW/findings.md (claude/work-ledger 6ddc2a055); reviewed claude/app-on-computers 65330a87b, PR 831; no fix row

## Plan

Decides: whether PR 831's page (`claude/app-on-computers` 65330a87b, `docs/app/evidence/app-on-computers.md`) stands as written, or which fix rows it needs.
Checks, simplest first: (1) every *source* quotation (S1–S15) found word for word on its official page today; (2) every
*measured* claim found at its cited page and pin with its number and scope; (3) the brief's frame per way (how, engine,
network part and language, memory/size/update, signing on managed computers, three systems, network change, pros, cons,
refutation; half a page in plain words at the top) and its labels; (4) nothing outside the page, README goal/Open 7 and
the line doc changed; the line-doc size step on the merged tree; no private name. Findings in
`docs/queue/APP-ON-COMPUTERS-REVIEW/findings.md` as B (blocker: a claim wrong or unsourced that moves the
recommendation), m (minor), n (note). Blockers append a fix row and its review to the queue file. Not merged.

## Resume

2026-12-24 21:31 UTC: 2026-12-24 21:40 UTC: all 36 source quotations S1–S15 found verbatim on the live pages (fetched to scratch); m1 S5 says nothing of per-user, names MSIX. Next: the measured claims at their cited pages (engines.md, client/design.md, ios-shell.md, routes-compared.md, decision.md §4, README Open 1, readers-devices.md).
2026-12-24 21:29 UTC: claimed. Next: the brief.

## Result

Blind review of PR 831 (`claude/app-on-computers` `65330a87b`, `docs/app/evidence/app-on-computers.md`): **no blocker; not merged** (the brief).
All 36 quotations of S1–S15 found verbatim on the official pages fetched again 2026-12-24 21:30 UTC, each in its sense; every measured
number traced to its page with its scope (engines.md, client/design.md, safari-draws-the-release.md, ios-shell.md, routes-compared.md,
decision.md §4 unreviewed, readers-devices.md). Three files changed, docs only; on `claude/app-options` merged in scratch, line docs within
12 288 bytes, links the base's own three unresolved. Minors for the gathering row, no fix row: m1 Electron's MSIX updater (S5) omitted and
"per-user" not in S5; m2 three ways miss install/update; m3 a few platform claims unquoted; m4 two attributions. Notes: n1 WebKit bug 269208
(GLib ports keep `SharedArrayBuffer` off; an env-var lever), n2 the Mac hold is Safari's only. Findings:
`docs/queue/APP-ON-COMPUTERS-REVIEW/findings.md`, with the plain-prose explanation for the owner. The line doc is the reviewed branch's; untouched.
