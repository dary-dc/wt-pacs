state: done
started: 2027-01-01 03:58 UTC
heartbeat: 2027-01-01 04:01 UTC
by: Dye9VG2D
outputs: claude/work-ledger, 63a95565f8, no PR

## Plan

Decided: reading only, no build, no run, nothing merged; the fix is 8cc28f69cd on the ledger (RESEND-HOW-OFTEN-FIX, by fzxrEbYN).
1. Diff the page at the fix against its parent: every changed hunk belongs to B1 or one of m1–m4, or is a finding.
2. B1: reach C8 in `claude/ordered-list-only` at `27eebeff2a` by my own reading (`downloader.js`, `controller.js`), each cited line opened; say whether the case is real and whether the page's who/how often/seen/removable hold.
3. m1–m4: each against its finding's text, closed or why not; each code line it cites reopened.
4. Follow-on text (table, §3, §4, WIRE.md lines, owner lines) consistent with eight cases.
Ends "holds" or blocked for the owner; findings in `docs/queue/RESEND-HOW-OFTEN-FIX-REVIEW/findings.md`.

## Resume

2027-01-01 04:00 UTC: 2027-01-01 04:00 UTC: findings pushed at 63a95565f8 (holds; n1, n2 wording). Next: client line doc entry, then ledger.py done.
2027-01-01 03:58 UTC: claimed. Next: the brief.

## Result

Done 2027-01-01: holds. Blind review of the fix `8cc28f69cd` to `docs/queue/RESEND-HOW-OFTEN/page.md`; findings in `docs/queue/RESEND-HOW-OFTEN-FIX-REVIEW/findings.md` (63a95565f8). Reading only at `claude/ordered-list-only` `27eebeff2a`; nothing built or run, nothing merged.
B1 reached by this reading: a failed exact frame (decode failed, check false, refused on its way) pressed again is named in `resend` (`downloader.js` l. 717–722, 646, 431–437, 235, 664–668, 659, 419; `controller.js` l. 406, 415, 433, 445–446), and the product's test `controller.test.mjs` l. 619–627 asks it again on purpose. C8's who, "not known", theory labels and removability hold; the struck item, C7 and the follow-on sections carry it.
m1–m4 closed, each cited line reopened, the pixel counts recomputed (derived). Every hunk of the fix belongs to B1 or m1–m4.
Wording minors, no fix row: n1, "four of the eight cases" removable is five cases by four changes; n2, §5 does not place C8 (nor C3, C4) among the store values.
Fixtures and limits: the repository's sizes as the page cites them; the client at one commit; no run of any kind.
For the owner: the corrected page is right. There are eight ways a frame can be needed again; one of them, a lossless frame that failed and that the reader asks for again, is now on it, and the code does ask for it again on purpose. How often any case happens in the field is still not known. One sentence of the summary is off: five of the eight cases, not four, could be removed by the page, with four changes. The decision on `resend` is yours.
