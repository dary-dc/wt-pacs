state: done
started: 2026-12-11 02:02 UTC
heartbeat: 2026-12-11 02:04 UTC
by: sPUkVnK7
outputs: claude/frame-size-scale f4590fb47 (docs/adr/stream-shape.md §Frame size and ranked streams, docs/lines/release.md); on claude/work-ledger docs/queue/FRAME-SIZE-SCALE.md (Result items 3, 5, 7 and the owner's paragraph, corrected in place) and docs/queue/FRAME-SIZE-SCALE-FIX/ (loss-bytes.py, loss-bytes.txt). No PR (none named), nothing merged, nothing re-run, product and lab code untouched.
## Resume

2026-12-11 02:04 UTC: done. Nothing to resume. (The claim's `by:` read 5D56dc7d in error; this session's token is sPUkVnK7.)

## Result

1. **B1 closed**: the ADR bullet "Most of the gain is the controller here", Result item 3 and the owner's paragraph each
   carry a dated correction, the old text kept: the release's cwnd at the first ask (44 / 331 KB) is one early
   slow-start reading; at the session's end it is 87-112 KB on LONG (2.3-3.0 Mbit/s at 302 ms) after 11.5-15.5
   congestion events and 23-37 KB on DBT LOSS after 52-75 (`FRAME-SIZE-SCALE-REVIEW/path-end.txt`, *measured*, each
   number checked against it); Cubic's back-off on random loss over a long round trip named as the mechanism, *theory*;
   the controller's share *measured* on LOSS only (RANKED-LEVERS' PB / P), *theory* on LONG. No new line says the window
   is held or capped. `docs/lines/release.md` did not repeat the mechanism; its entry names this fix.
2. **M1**: the owner's paragraph now gives AB's cost on LOSS per cell: in three of four DBT cells 1.45-1.97x the frame
   bytes written on the wire and 40-48 % of what it sent lost (11.4-14.7 MB a visit, P 0.1-0.2); `dbts_b1` J1 is the
   exception (8.0 MB sent, 0.1 lost). From the rows by `FRAME-SIZE-SCALE-FIX/loss-bytes.py` (*derived*). The review's
   "about twice ... loses about half" is the upper end of that.
3. **m1** 2 void (both P, `usb_cine` LOSS J1 round 3 and LONG J1 round 2; recounted), not 6; **m2** "never measurably
   slower", the `usb_cine` LONG J1 x1.10 tie named; **m3** the arm's `bbr` shown by `run.mjs` `ARGS.afbbr`, the
   check's premise said refuted under LONG's 0.1 % loss; **n1** the mean-frame divisor said; **n2** the orders recounted
   from the rows (rounds 0-4: P AA AB, AB AA P, AA AB P, P AB AA, AB P AA), said in the fixtures and limits.
4. Verdicts and timings unchanged; nothing else changed. `scripts/check_links.py` 0 unresolved; the gate not run
   (docs only, no code touched).
5. Fixtures and limits: those of FRAME-SIZE-SCALE (three `-q8-g8` view series, the userspace relay in one 4-vCPU
   container, headless Chromium, software decode, 5 rounds, 180 visits); this row ran only `loss-bytes.py` and the
   recounts over the same rows. No phone, no real link, not the lab host.
6. Owner: nothing to decide.

*For the owner:* the candidate's timings stand, but the earlier explanation of why today's release is slow on these
test paths was wrong and is now corrected. It said the release holds its speed at about 8 Mbit/s whatever the link
offers. That was one reading taken early, while the connection was still speeding up. By the end of a visit the
release is slower still, because the test paths drop a few packets at random and its sender halves its pace at each
loss and recovers slowly over a long round trip; nothing caps it. The write-up now also says what the candidate's speed
costs on the lossy path: in most cells it puts up to twice the needed data on the wire and loses close to half of
what it sends, which matters on a shared or metered link.
