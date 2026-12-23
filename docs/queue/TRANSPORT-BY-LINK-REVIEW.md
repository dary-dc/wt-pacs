state: done
started: 2026-12-23 01:45 UTC
heartbeat: 2026-12-23 01:48 UTC
by: DjTEwa2h
outputs: findings docs/queue/TRANSPORT-BY-LINK-REVIEW/findings.md on claude/work-ledger; PR 697 at 2c04503b3 not merged; TRANSPORT-BY-LINK-FIX and its review appended

## Plan

Decided: blind review of PR 697 (`claude/transport-by-link` 2c04503b3, a theory page, no run) by §Reviews; no merge (row: "not merged").
Checks, simplest first: (1) every **measured** number on the page against the row on file it cites (fast-link.md §7 and its summary,
stacks.md §6.1, exact-frames-under-loss.md §11, wire.md §1, ARCHITECTURE.md §Session survival, a-jump-during-a-fill.md);
(2) each **derived** number recomputed; (3) each **source** quote re-read where reachable (MDN BCD, WICG netinfo, Android, Apple,
Microsoft, NetworkManager), else named as not re-read; (4) the brief's four parts each answered, the claims inside the fixtures,
labels right; (5) the design.md T6 line and lines/transport against the page. Rules out "ready to merge": a wrong number that moves
the verdict, a misquoted source, a brief part unanswered. Output: findings in docs/queue/TRANSPORT-BY-LINK-REVIEW/findings.md
on the ledger; blockers append a fix row and its review to the queue file.

## Resume

2026-12-23 01:47 UTC: numbers checked vs fast-link §7, stacks §6.1, exact-frames §11, jump-wait, ARCHITECTURE; sources spot-checked (BCD 8.1.14, netinfo, Android, Apple); found B1 (stacks ENT omitted). Next: findings.md + fix rows
2026-12-23 01:45 UTC: plan pushed; next: check the page's measured numbers against fast-link.md §7, stacks.md §6.1, exact-frames-under-loss.md §11 on claude/transport-by-link
2026-12-23 01:45 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 697 (`claude/transport-by-link` 2c04503b3), findings `docs/queue/TRANSPORT-BY-LINK-REVIEW/findings.md`; **not ready to merge**, not merged.
Held: every measured number matches its row (fast-link.md §7, stacks.md §6.1, exact-frames-under-loss.md §11, jump-wait §6, ARCHITECTURE.md); every derived one recomputes; the sources re-read today verbatim (MDN BCD 8.1.14 data.json, WICG netinfo, Android NetworkCapabilities and ConnectivityManager, Apple NWPath linkQuality and isExpensive); Windows and NetworkManager pages not re-read; links: the same 3 old unresolved paths before and after.
B1 (blocker): stacks.md §6.1's ENT cell, WS ×0.842 of WT's fill on the enterprise Wi-Fi form (a uniform 10 ms reorder, 90 Mbit/s, 2 ms; unbalanced, five paired rounds, the 11-18 build), is left out, so "WS leads only at 300 · 40", rule D's "no row on file" and design.md T6's "one clean lead" are untrue as written; and that lead is on a wireless form, the opposite of the owner's idea.
M1: a race to frame 0 (dial both, keep the first) is not costed; on the rows it would take the ~190 ms at 300 · 40 without telling the link.
m1-m4, n1-n2: a bar sentence, the stake stated two ways, the AD jump cell uncited, the scroll.
Appended: TRANSPORT-BY-LINK-FIX (not before 12-23 01:48) and TRANSPORT-BY-LINK-FIX-REVIEW.
In plain words: the page's numbers and quotes are right, but it missed one test on file where the WebSocket was 16 % faster, on a jittery enterprise Wi-Fi model, which is weak evidence but cuts against "WebSocket on wired"; the author must add it and say whether "no rule" still holds, and also weigh simply racing both connections.
