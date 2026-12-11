state: done
started: 2026-12-11 01:17 UTC
heartbeat: 2026-12-11 01:20 UTC
by: S1Wyavyq
outputs: this file; `docs/queue/FRAME-SIZE-SCALE-REVIEW/path-end.py` and `path-end.txt` (the path at the first ask against the session's end, from the rows alone); FRAME-SIZE-SCALE-FIX and FRAME-SIZE-SCALE-FIX-REVIEW appended to `docs/queue-2026-12-09.md` (B1, M1, m1-m3, n1, n2). Nothing on `claude/frame-size-scale` changed, nothing merged (the brief names no merge), nothing run against the host.
## Resume

2026-12-11 01:20 UTC: done. Nothing to resume.

## What was read (blind: the author's conclusions checked against the code and the rows, not taken)

`claude/frame-size-scale` `0c56f791c` (from `claude/ranked-deep-cause` `e01d4b480`, 8 commits, 11 files); the row's status
file on `claude/work-ledger` at every commit (`c4bd658b1` to `88993b2ec`); the code of P (`d5def12b7`) and A (`83d56fb8c`).

1. **The theory before the rows: holds.** §Theory, its rule and its setup checks were pushed at `21b36bdb1` (2026-12-11
   00:01:55 UTC); the first counted rows at `6a01e51b9` (00:28:32). `git diff 21b36bdb1 88993b2ec` changes nothing in
   §Theory: only state, Resume and Result.
2. **Each frame-counted quantity found in the code: holds** (*read*, both commits): `askDepth: 4`
   (`client/transport/downloader.js:26`, used at :356, :376, :381), `perDecoder: 2` (same line), `memoryWindow` 256 MiB
   (`client/view/controller.js:60`) with the two-group floor `Math.max(2, Math.floor(w / g))` (:40, :55), `serveKeep`
   (`downloader.js:310`), W's margin `2 * largest` (`server/src/transport/lab_levers.rs:63-64`). The floor's 436 MB for
   `dbts_b_max` re-derived: 3328 x 4096 x 2 B = 27.3 MB a frame, w = 9, floor(9 / 8) = 1, so 2 groups, 16 frames (*derived*).
3. **The rows re-derived: equal.** `scale.py` re-run on `rows-1211.jsonl` is byte-identical to `scale-1211.txt`; every
   ratio, interval and verdict of the Result's items 1 and 2 and the ADR's table is in it. `sessions.py`'s "8 of 120
   release visits, 2 of 60 AB" re-counted from `rows-sessions-1211.jsonl`: equal. The order: 5 rounds use 5 of the 6
   orders of three arms (n2).
4. **The new test fails on its mutants**: `session_test.mjs` 5 pass; dropping the first-ask guard
   (`&& row.askCwnd === undefined`) fails 1; swapping cwnd and rtt fails 1.

## Findings

* **B1 (blocker): the release's slowness is explained by a reading that does not show it.** Result item 3, the ADR's
  bullet "Most of the gain is the controller here" and the plain words say the release's cwnd "stays" at 44 KB (LOSS)
  and 331 KB (LONG), "about 8 Mbit/s on both paths, whatever the link offers", "with almost no loss on LONG". The reading
  is one instant, the first ask, about 300 ms after frame 0 is shown: on LONG that is one or two 300 ms round trips into
  the connection, and 331 KB in nearly every visit (329-331 KB) is a slow-start point, not a held window. The same rows
  at the session's end (`path-end.txt`, *measured*, medians): the release's cwnd on LONG falls to 112 KB (`dbts_b1`) and
  87 KB (`dbts_b_max`), about 3.0 and 2.3 Mbit/s at 302 ms, after 11.5 and 15.5 congestion events a visit; on DBT LOSS
  to 37 and 23 KB after 52.5 and 75 events; the release sends 2.5-3.0 Mbit/s on LONG and 4.3-4.5 on LOSS over the visit
  (bytes sent / (ask + fill), *derived*). "Almost no loss" (0.02 MB) is still 11-15 losses a visit, each a Cubic
  back-off on a 300 ms path, which BBR does not make (*theory*, consistent with the event counts). So the window is
  neither held nor at 8 Mbit/s, and "whatever the link offers" points the owner at a cap that the rows do not show. On
  LOSS the controller's share is supported by RANKED-LEVERS' PB / P (fill x0.28-0.29, *measured* on `dbts_b1`, another
  run); on LONG no PB arm ran, so "most of the gain is the controller" there is *theory*, not *derived*. Fix: the
  mechanism corrected in place (Result item 3, the ADR bullet, the plain words), a dated correction line each, the old
  text kept; the verdicts and every timing unchanged.
* **M1: the plain words leave out what AB's speed costs on the lossy path.** AB on DBT LOSS sends 28-31 MB to deliver a
  15-17 MB fill and loses 7.9-11.7 MB of it (medians; 11-15 MB in three of four cells by the Result), at a 140-156 ms
  round trip against the release's 43 ms (it fills the 200-packet queue), with 3 098-4 897 congestion events a visit
  (`path-end.txt`). The Result and ADR state the bytes; the owner's paragraph says only "four to ten times faster". One
  sentence there: on the lossy path the candidate sends about twice the bytes and loses about half of what it sends,
  which a shared or metered link would pay (*not read* here, as RANKED-LEVERS says).
* **m1: "6 void" is 2.** Result item 7 says "180 visits, 6 void, 5 failed"; the rows hold 2 void (P, `usb_cine` LOSS J1
  round 3 and LONG J1 round 2) and 5 failed (all AB, `dbts_b1` LONG).
* **m2: "never slower" in the plain words.** `usb_cine` LONG J1 fill is AB / P x1.10 [0.75-1.13], a tie by the rule with
  its point at +10 %; say "never measurably slower" or name it.
* **m3: a setup check replaced after the rows.** The check written first ("AB's lost bytes on LONG near zero ... or the
  arm is not what it says") failed; the Result shows the arm's `bbr` "by its cwnd instead", a check chosen after the
  rows. The arm's identity is shown by what launched it (`lab/ranked-deep-cause/run.mjs:74`, `afbbr: BBR`); say that,
  and that the check's premise (`bbr` loses nothing behind a deep queue, from DEEP18) is refuted under LONG's 0.1 %
  random loss, rather than leaving the arm in question.
* **n1:** frames in flight divide by the mean frame written (`scale.py` `frame_bytes`, twice-sent frames included),
  where §Theory said the median frame; immaterial for these near-uniform frames, said once.
* **n2:** "Williams order" over 5 rounds uses 5 of the 6 orders (`AA, P, AB` never), so arm positions are not balanced
  (AB first twice, last twice); said in the fixtures and limits.

## Result

1. FRAME-SIZE-SCALE read blind against the code and its rows: the theory came before the rows (`21b36bdb1` 00:01:55,
   the first rows 00:28:32, §Theory unchanged since), every frame-counted quantity is in the code where it says, the
   rows re-derive byte for byte, the new test fails on two mutants.
2. The verdicts stand: AB against the release costs in none of 24 readings, helps in 23 (4 provisional), and fails to
   decode in 5 of 10 `dbts_b1` LONG visits.
3. **B1 (blocker)**: the explanation of the release's slowness (its cwnd "stays" near 8 Mbit/s "whatever the link offers")
   rests on one early reading; at the session's end the release's window is 87-112 KB on LONG (2.3-3.0 Mbit/s) after
   11-15 congestion events, and on LOSS 23-37 KB after 52-75: Cubic backing off on random loss, not a held window.
4. M1: AB's loss on the lossy path (about half of what it sends) belongs in the owner's paragraph. m1 (2 void, not 6),
   m2 ("never slower" against one +10 % tie), m3 (the failed setup check replaced after the rows), n1, n2.
5. Fix rows appended: FRAME-SIZE-SCALE-FIX (docs only on `claude/frame-size-scale`, nothing re-run) and its review.
6. Fixtures and limits: those of FRAME-SIZE-SCALE (three `-q8-g8` view series, the userspace relay in one 4-vCPU
   container, headless Chromium, software decode, 5 rounds, 180 visits); this review ran nothing but `scale.py`, the
   unit test and its mutants, and `path-end.py` over the same rows. No phone, no real link, not the lab host.
7. Owner: nothing to decide here.

*For the owner:* the measurement holds up: the candidate (a stream per frame, ranked, with the BBR sender) was never
measurably slower than today's release for small or large frames, and its one real problem is the decode failure on
one DBT volume. What needs correcting is the reason given for why today's release is slow on these test paths. The
write-up said the release keeps its sending window at about 8 Mbit/s "whatever the link offers", which sounds like a
cap. It is not: that number was read once, early, while the connection was still speeding up. By the end of each visit
the release's window is smaller still, because both test paths drop a few packets at random and the release's sender
(Cubic) halves its speed at each loss and, over a 300 ms round trip, takes a long time to recover; BBR ignores such
losses. That same habit has a price the write-up should tell you: on the lossy path the candidate sends about twice
the data it needs and loses about half of it, which would hurt other traffic on a shared link or cost on a metered one.
