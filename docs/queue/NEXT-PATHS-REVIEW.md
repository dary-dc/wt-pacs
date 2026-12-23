state: done
started: 2026-12-23 00:52 UTC
heartbeat: 2026-12-23 00:57 UTC
by: zVuTCQpL
outputs: claude/work-ledger: docs/queue/NEXT-PATHS-REVIEW/review.md 43ebeb336; rows and notes 20c5ef349; line doc b08c3f70f

## Plan

Decided: whether NEXT-PATHS's page (`docs/queue/NEXT-PATHS/page.md`, 76a32e791) and its three appended rows stand.
Checked, simplest first: (1) every quote on the page against its source at the commits it names; (2) each §1 path
against the refutations found in the documents (the page's §2 and any it missed): a path listed again needs a new
fact, quoted; (3) the "already queued" claims against the queue files' rows; (4) the three appended briefs against
the rules of their queue file (decision first, no phone, no host, the real thing). Rules out the page: a misquote that
moves a path's order or verdict, or a revival with no new fact. Output: `docs/queue/NEXT-PATHS-REVIEW/review.md` on
`claude/work-ledger`; ends "ready to merge" (nothing to merge: ledger only) or fix rows appended.

## Resume

2026-12-23 00:55 UTC: 2026-12-23 01:10 UTC: quotes checked (all found at their sources); findings: B1 the FRAMES-OVER-HTTP3-DESIGN brief's emulator return half (check 3), B2 §5 'never slower' against the page's own SMALL-XFER-CAUSE and C3 rerun quotes, m: rows done before the page called queued (HTJ2K-TRANSPORTS-RUN etc.). Next: write docs/queue/NEXT-PATHS-REVIEW/review.md, append NEXT-PATHS-FIX(+REVIEW), note under the brief, then ledger.py done
2026-12-23 00:52 UTC: claimed. Next: the brief.

## Result

Reviewed blind: `docs/queue/NEXT-PATHS-REVIEW/review.md` on `claude/work-ledger` (43ebeb336). A reading at `claude/release-v0` 524e57ed0, `claude/http3-switch-emulated` 77730d9ae and the ledger; nothing run; nothing to merge (ledger only).
Holds: about 55 quotes found word for word at their sources; no refuted path revived without a new fact (path 1 was never refuted, only left to "migration … on a phone", and the 12-22 emulator move is that fact; path 2 was blocked by nginx 1.24, now 1.29); the list, its order and the three rows stand.
B1: FRAMES-OVER-HTTP3-DESIGN's emulator cell, for the return, would rerun what the emulator failed ("fails at check 3", cellular always up): it must use `CELLULAR_HOLDERS_OFF=1` and its void rule, or read the drop only.
B2: §5 tells the owner HTTP/3 was "never slower"; the page's own quotes give the 34 MB fill W +6 to +8 % on the release, and the handover saving is the unmeasured noticing, not the 1.6–2.7 s re-dial.
m1: six rows done before the page (HTJ2K-TRANSPORTS-RUN among them: fill WT ties H3, jump ×0.30–0.55 of WT's time on HTTP arms, likely our planner, theory) called "queued". m2 reuse the lab GET path; m3 an unsourced port claim; m4 "for free".
Actions (20c5ef349): B1, m1, m2, m3 as notes under the two briefs (FRAMES-OVER-HTTP3-DESIGN starts on this row's end); NEXT-PATHS-FIX (B2, m1, m4) and its review appended.
Fixtures and limits: documents only; every number its source's, on its fixtures.
In plain words: the sorting is sound and honest about its sources. The summary oversold HTTP/3 a little (our server is a bit faster on the big load; the handover saving is not measured yet), and the planned emulator test must turn off the emulator's always-on mobile data or it repeats a test the emulator already failed. Both are fixed or queued.
