state: done
started: 2026-12-02 04:26 UTC
heartbeat: 2026-12-02 04:55 UTC
by: ubTa7H23
outputs: claude/simplify-build-view (from claude/eval-release 014822c5e; client 0c2dd9df5, lab/checks 608c3f422, docs 1d7bc1d7e and after), draft PR 466 into claude/eval-release; SIMPLIFY-BUILD-VIEW-REVIEW appended; tag view/page-last NOT pushed (git proxy HTTP 403)
## Resume
Done. Nothing more is owed by this row; its review is SIMPLIFY-BUILD-VIEW-REVIEW. Owed outside it: the tag
view/page-last at 014822c5e, from a machine whose push is not refused.
## Result
One view, the view worker: ?view=page refused, the page path, the controller's ask-by-ask path and the four start
settings out (now the code, as round 2 ran them), the cine on the worker's timer with the page following what it
paints; client/lab/scripts +259 -472. Departures: painter.js kept for the paint check; clock.js's other sources kept;
writer=decoders refused. Unit tests, 11 mutants killed; gate --quick OK in 689 s (gate.txt). Timed (measured), 12
rotated rounds, median ratio [95% boot]: B over the parent's view worker ties every cell (fill 1.043 [0.944-1.117]);
B over the parent's default page view: fill 1.263 [1.173-1.328] (241.5 -> 305 ms), first picture 1.088 [0.994-1.156],
on demand 1.021, cine equal. Fixtures and limits: 200 x one 160x160 16-bit HTJ2K frame, loopback, headless Chromium
on SwiftShader, one container; no DBT, AV1, link, jump during the fill, Firefox or phone timed; first picture counted
from the connect, not the navigation.
In plain words: the page used to run one of two views; the phone round picked the one that keeps working when the
page is busy, so the other is gone, and the code is simpler for it. The cine button now uses the same clock the round
measured. On the cloud's software GPU the kept view fills a small test series about a quarter slower than the old
default did; the code is not the cause (the parent's own copy of that view is just as slow), the view choice is.
Owner decision: whether that cloud cell counts as a slowdown that blocks, against round 2's device reads; the review
row decides or asks.
