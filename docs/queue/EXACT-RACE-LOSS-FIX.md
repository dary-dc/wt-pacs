state: done
started: 2026-12-06 10:26 UTC
heartbeat: 2026-12-06 10:28 UTC
by: Ax8vkApk
outputs: claude/exact-race-run 6941f78f6 (lab/exact-race/README.md §The loss cells' results, verdict and plain words; docs/lines/client.md); no PR (the brief names none), nothing merged, no run
## Resume

Done 2026-12-06 10:28 UTC. Next: EXACT-RACE-LOSS-FIX-REVIEW (a session that wrote none of EXACT-RACE-LOSS, its review or this fix).

## Result

Fixtures and limits are the run's own, unchanged: rows/race-*-loss1-1206.jsonl (240 rows) and the loss-free race-18m-46-20 and
race-103m-46-20 for contrast; dbts_b1 with its view at Q 8 G 1, one 4-core cloud host, headless Chromium, the userspace link with
iid loss. Nothing re-run. owed.py re-run on the four files gives owed.txt byte for byte. Every correction is in place, dated, the
first text kept as *Was* (docs/adr/disk-access.md §2's model).

* **B1** (§Why and the plain words): candidate (1), the idle restart, excluded by the code, restart.rs on_sent quoted verbatim:
  "Nothing was owed before this send: an idle spell is no outage." The plain words no longer give it as the most likely reason.
* **M1**: the rest presses' overlap stated from owed.py (*derived*): the view still owed frames at the press in 10 of 10 loads of
  base and pauseIw (8 of 10 on pauseIw's first rest press at 103 Mbit/s), 0 to 2 of 10 of Cpause's; 0 of 10 loss-free. So (2),
  two windows, cannot explain C losing alone; left, the lab C's relay hop and an unnamed window-state difference, with the control
  that separates them (A's session through the relay; --drops alone counts every flow).
* **M2**: the "unexplained" earlier view at rest replaced: C's refill ended before the press, A's ran past it.
* **M3**: a column of view frames C / A beside every view-done delta (4/7 to 12.5/15 under loss; 15 everywhere loss-free).
* **M4**: the Mathis line (6.75 s, *derived*) labelled as no bound, since A and base beat it on every press.
The rule's outcome stands: C a trade-off for the owner, for the lab's C, provisional, reading B.

In plain words, for the owner: the race's numbers did not change, only the explanation around them. On a link losing one packet in
a hundred, the test version of the shared line was slower than today's separate line on every press, and that verdict stands. The
write-up had said the likely reason was the server letting a quiet line start fast again; the server's code does not do that, so it
now says the reason is unknown. It also now says that today's design was still downloading the view during the "at rest" presses
and won anyway, which rules out sharing the line as the cause and leaves the test build's extra relay hop as the likeliest one. A
further test, today's lossless line sent through that same relay, would settle it; it is recommended, not queued.
