state: done
started: 2027-01-01 03:45 UTC
heartbeat: 2027-01-01 03:51 UTC
by: zVPkNQKj
outputs: claude/work-ledger, docs/queue/RESEND-HOW-OFTEN-REVIEW/findings.md (c12108345b), no PR

## Plan

Decided: a blind review of `docs/queue/RESEND-HOW-OFTEN/page.md` (by L46GAAyC; this session wrote none of it); reading only.
1. Each case C1-C7 and each struck one reached in the client at `claude/ordered-list-only` 27eebeff2a by my own reading,
   every cited line opened.
2. Each quote opened at its source (Firefox pref, WebKit, Chromium quota, MDN); a quote not reachable from here says so.
3. Each derived number recomputed (view windows, coded sizes, 364 frames / 59.7 MB, Incognito quota, §4 costs).
4. A search for a path that lets go of a frame's bytes the page misses (grep the downloader, cache, store, controller).
Findings in `docs/queue/RESEND-HOW-OFTEN-REVIEW/findings.md`; ends "holds", or fix rows appended (FIX, FIX-REVIEW).

## Resume

2027-01-01 03:48 UTC: client read at 27eebeff2a: C1-C7 reached; found a missed case (a failed exact frame pressed again is named in resend) and C7's never-asked-again wrong for exact frames. Next: open the four quoted sources, then findings.md
2027-01-01 03:46 UTC: plan pushed. Next: read the client at claude/ordered-list-only 27eebeff2a against the page's cases
2027-01-01 03:45 UTC: claimed. Next: the brief.

## Result

Fix rows. Blind review of docs/queue/RESEND-HOW-OFTEN/page.md at claude/ordered-list-only 27eebeff2a; reading only, nothing run.
B1 (blocker): a missed case. An exact frame that failed (its decode, its check, or a refusal on its way) and is pressed again
is named in `resend` (downloader.js l. 717-722, 664-668, 419; controller.js l. 406 asks a failed slice again); the page strikes
it as "withheld, never listed" and C7 says "never asked again". Table, section 3, section 4, the WIRE.md lines and the owner's lines follow.
m1 C3's bound leaves out decoded, unacknowledged frames (l. 588, 974); m2 C4 cites `refused`, the path is `#wait`;
m3 dbts_a_max and dbts_c_max (12-bit) are not sized; m4 C5 misses another tab emptying the directory and cleared site data.
Holding: C1-C7 reached at their lines; Firefox, WebKit, Chromium and MDN quotes word for word at their sources' main;
every derived number recomputes (view windows, 130.6 MB, 221 MB, 1 636 / 364 / 59.7 MB, Incognito 5-6.7 % of RAM).
Appended RESEND-HOW-OFTEN-FIX and RESEND-HOW-OFTEN-FIX-REVIEW; no row waited on this review.
Findings: docs/queue/RESEND-HOW-OFTEN-REVIEW/findings.md.
Fixtures and limits: the repository's sizes as the page cites them; browser sources at main on 2027-01-01, not a release.
For the owner: the page is sound but for one case it missed — pressing lossless again on a frame that failed asks the server
for it with `resend` — which the fix row adds; nothing for you to decide yet.
