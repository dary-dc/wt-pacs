state: done
started: 2026-12-31 02:32 UTC
heartbeat: 2026-12-31 02:37 UTC
by: 3xNgMjS1
outputs: claude/work-ledger, 7c3607cbb1 8c24fcf0ae e691da8476, no PR (the page lives on the ledger)

## Resume

2026-12-31 02:36 UTC: page.md fixed and pushed (B1, B2, m1–m5, §8); next: self-check the diff, line doc docs/lines/client.md, done
2026-12-31 02:35 UTC: regions.py and regions.txt pushed (m1, m2, W table); next: page.md edits B1, B2, m1–m5
2026-12-31 02:33 UTC: Read findings, page, regions.py; next: regions.py (m1 W_t−F, m2 D·F at rest, §4 W table), then page edits B1,B2,m1–m5 in docs/queue/LIST-IN-THEORY/page.md on the ledger
2026-12-31 02:32 UTC: claimed. Next: the brief.

## Result

Fixed in place on the ledger: `docs/queue/LIST-IN-THEORY/page.md`, `regions.py`, `regions.txt` (7c3607cbb1, 8c24fcf0ae; script 1st). Theory and reading only; ORDERED-LIST-TRIAL's rows not opened.
B1: §7 now says the design fails spec §9 by theory on the jump from rest while the window fills, by (F/2 + L) ÷ R on every link (P2 +0.43 s, 2 MB, 20 Mbit/s); the finish rule was costed against "10 MB written ahead", which A9 corrects; gain and loss not weighed (different gestures). Gains kept with their scope.
B2: W derived from a stated bound, no more memory than today: 10 MB (14 GB vs today's 18 GB at 1 000 sessions, 2 MB frames); ceiling 351 Mbit/s at 200 ms vs today's 284–356. Under Cubic it queues as today's fill does. P5: +2.6 to +2.8 s at 2 MiB, 0 at 10 MB. Proposed line 3 follows.
m1: today's ceiling (W_t − F) to W_t; 5 MB §2.1 losses where W binds become ties, the most now +0.27 s (2 MB). m2: D·F bounds a fill at rest (D = 15 an input); §3 §2.2-Cubic: 50 KB ties on every link. m3, m4, m5 as written. §8 shows each changed figure with its arithmetic.
Fixtures and limits: the page's own (5–1 000 Mbit/s, 10–200 ms, 50 KB–5 MB, a ≤ 25 ms, t_r 1 ms assumed, no loss, no disk or decode, the browser's flow-control credit not read).
For the owner: by the theory the list beats today when the reader scrolls faster than the link, but loses about half a picture on every link when the reader jumps while the screen is still filling, because it finishes the picture it is sending. Your spec's test forbids any slower gesture, so as built the design does not pass it. And W, its limit on bytes in flight, should be today's 10 MB: it costs no more memory than today and is as fast as today everywhere.
Owner decision: (a) keep finishing and amend §9 to name that loss (proposed line 4), or (b) let the newest list's first frame pass the frame being written (cancel or pause, as spec §4 weighed); and whether a W under 10 MB is worth a shorter Cubic queue.
