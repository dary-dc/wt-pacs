state: done
started: 2026-12-24 23:09 UTC
heartbeat: 2026-12-24 23:13 UTC
by: iAyWwSuk
outputs: docs/queue/IOS-PAGE-THREADS-REVIEW/findings.md on claude/work-ledger; reviewed claude/ios-page-threads 73dbc3542, PR 841, not merged

## Resume

2026-12-24 23:12 UTC: 23:35 UTC: sources re-read (7623/7625 getter, SSV gates, COOP trust, MixedContentChecker, JavaScriptEvaluationResult, bugs 313972/314080); B1 W3 ruled out without a hard constraint; next: findings.md, fix rows
2026-12-24 23:09 UTC: claimed. Next: the brief.

## Result

Done: one blocker, not merged (the brief). Reviewed `claude/ios-page-threads` `73dbc3542`, draft PR 841: `docs/queue/IOS-PAGE-THREADS-REVIEW/findings.md`.
Re-read against WebKit's source at the cited tags (raw files) and bugs 313972 and 314080: the cause (7623's getter reads the process's launch mode; 7625's reads the page's COOP+COEP), the serialisation gates, COOP's trust check, the mixed-content rules, and W1, W2, W4, W5, W7 hold as quoted. Commit 78c6c2fe52ea's date and the bisect not re-verified (github.com for WebKit not open to this session).
B1: W3 is ruled out without a hard constraint. A public text carrier exists (script arguments and message replies carry a String, 7625 JavaScriptEvaluationResult.h:64-73), so W3 is costed (copies, base64's 4/3 on the IPC hop: theory), not impossible, and is the https page's fallback if W4 fails. Fix row IOS-PAGE-THREADS-FIX and its review appended.
m1 (the 17-30 % quote drops "at 4×" and the HTJ2K lab pool), m2 (W4's issuer rule not read): minors, no row.
Fixtures: source and bug tracker only; nothing run. Line docs within size and links unchanged on a scratch merge onto claude/release-v0. No line doc edited: this row has no output branch.
In plain words: the reason the iPhone app's page cannot share memory between threads is right, and so are the three ways it keeps open. One way it called impossible (load our web page and pass the image data from the app as text) is only slower, not impossible; a small fix row corrects that so the coming simulator run knows its fallback.
