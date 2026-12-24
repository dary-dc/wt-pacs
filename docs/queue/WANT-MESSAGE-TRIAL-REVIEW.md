state: done
started: 2026-12-24 06:04 UTC
heartbeat: 2026-12-24 06:10 UTC
by: vYzgDwJa
outputs: docs/queue/WANT-MESSAGE-TRIAL-REVIEW/findings.md on claude/work-ledger; WANT-MESSAGE-TRIAL-FIX appended

## Plan

Decides: whether WANT-MESSAGE-TRIAL's count and run stand as the messages proposal's evidence (§Reviews, blind; not merged).
1. Page before the count: the protocol commit's time against the first counted rows' commit; what changed on the page after it.
2. Rows are what the page says: arms, links, seeded interleave, 48 visits, the two set-aside starts named.
3. Recompute: run summary.py on the rows, then by hand the sent-per-needed ratios, re-sends and times quoted.
4. Claims inside fixtures (stand-in frames, relay, headless Chromium in one container; no reader's wait quoted).
5. Arms at their best: A is today's code untouched; C built as the brief says (server skips only what the page names).
6. Code: line counts recounted from the diff; tests rerun, two mutants redone; nothing outside the brief, no default changed; simpler form looked for.
Outcome: findings.md under docs/queue/WANT-MESSAGE-TRIAL-REVIEW/; blockers append a fix row and its review.

## Resume

2026-12-24 06:07 UTC: 06:25 UTC: rows recomputed (summary.py matches the page); finding: C's re-sends come as ~11 MB bursts every ~6 steps, the server's 10 MB send window, C run without the existing send-window lever; tests and mutants running in /tmp/wt-wmt; next: findings.md, fix row and its review, done
2026-12-24 06:04 UTC: claimed. Next: the brief.

## Result

Done, blind review of WANT-MESSAGE-TRIAL (`claude/want-message-trial` `35fa2d651`, PR 812): one blocker, so not ready; findings in `docs/queue/WANT-MESSAGE-TRIAL-REVIEW/findings.md`.
Holds: page and margins pushed at `78d35d62e` before the counted run at `3f6551917`; the x amendment and its withdrawal dated and said; 48 rows as the page says; `summary.py` reproduces every median, x and ratio; 6 tests pass, two mutants redone and caught; nothing outside the brief, no default moved.
B1: C was not at its best. Its re-sends are not one a step: bursts of 9.4–13.1 MB (about 5 frames) about every 6 steps, at both RTTs (measured), which fits (theory) the server's bytes ahead at the product's 10 MB send window, not a round trip. C ran without the existing send-window lever, and its client names frames already arriving. WANT-MESSAGE-TRIAL-FIX (a C+ arm, pre-registered) and its review appended.
M1: the cause is given as Chromium's credit on the page and the send window in the Result; neither is checked. m1–m4 minors.
Fixtures: the trial's own (padded 16×16 HTJ2K at dbts_b1's sizes, relay 20 Mbit/s at 40/150 ms, headless Chromium in one cloud container); nothing rerun here but the tests.
In plain words: the trial was done honestly and its numbers add up, but the idea may have lost because of how it was set up, not because of the idea. The server sends about 10 MB ahead before it knows what the viewer still needs. Every time the viewer moves, the server sends that again. The product already has a setting that limits this, and the trial didn't use it. One more run with that setting, plus the viewer not asking again for images already arriving, will show whether "send the whole want in one message" really costs double, or only did in this setup.
