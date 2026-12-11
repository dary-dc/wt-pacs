state: done
started: 2026-12-11 02:23 UTC
heartbeat: 2026-12-11 02:25 UTC
by: v2q33tAz
outputs: findings in this file; docs/queue/FRAME-SIZE-SCALE-FIX-REVIEW/ (tx-below-written.py, tx-below-written.txt) on claude/work-ledger. Read claude/frame-size-scale f4590fb47 and claude/work-ledger e48818ccf. No PR (none named), nothing merged, nothing run but the scripts over the rows; no blocker, so no fix row.
## Resume

2026-12-11 02:25 UTC: done. Nothing to resume.

## What was read

This session wrote none of FRAME-SIZE-SCALE (by YrQKkp7i), its review (S1Wyavyq) or its fix (sPUkVnK7). Read: the
review's §Findings; the fix's diff on `claude/frame-size-scale` (`f4590fb47`: `docs/adr/stream-shape.md`,
`docs/lines/release.md`) and on the ledger (`e48818ccf`: `FRAME-SIZE-SCALE.md`, `FRAME-SIZE-SCALE-FIX/`);
`FRAME-SIZE-SCALE-REVIEW/path-end.txt`; the rows `lab/frame-size-scale/rows-1211.jsonl` (`claude/frame-size-scale`).
`loss-bytes.py` re-run over the rows: output identical to `loss-bytes.txt`. `scripts/check_links.py` on the branch: 0 unresolved.

## Findings

* **B1 closed.** Each corrected number checked against `path-end.txt` (*measured*, medians): the release's end cwnd
  112 / 87 KB on LONG (`dbts_b1` / `dbts_b_max`), 3.0 / 2.3 Mbit/s at 302 ms, 11.5 / 15.5 congestion events; 37 / 23 KB
  on DBT LOSS after 52.5 / 75; sent over the visit 2.6-3.0 (P) and 2.5-3.0 (with AA) on LONG, 4.3-4.5 on LOSS: all as
  written. The ADR bullet, Result item 3 and the owner's paragraph each carry a dated correction, the old text kept; no
  new line says the window is held or capped; Cubic's back-off is labelled *theory*, the controller's share *measured*
  on LOSS only, *theory* on LONG. `git grep` finds "whatever the link offers" only in kept old text and the review.
* **M1 closed as asked, but its numbers carry a flaw the fix did not see (new, major, not a blocker).** In 10 of the
  173 kept visits the server's UDP bytes sent read *below* the frame bytes written, with no stream reset and no
  STOP_SENDING (`tx-below-written.txt`, *measured*), which a complete session cannot do: those counters are partial.
  Three are `dbts_b1` LOSS J1 AB (rounds 2-4, 7.5-8.0 MB sent against 11.9 MB written), so that cell's median (8.0 MB
  sent, 0.1 lost) is a partial reading, and the Result's "`dbts_b1` J1 is the exception" is not supported: its two whole
  visits sent 19.5 and 20.3 MB and lost 8.4 and 8.8. The other AB LOSS cells hold 1 or 2 such visits of 5, so their
  medians (1.45-1.97x, 40-48 % lost) stand on whole visits. The cause is unread (the counters' read time is a candidate,
  *theory*); the ADR's "Bytes are each visit's first session's" undercount (8 + 2 visits, by time) is another count. The
  owner's paragraph ("three of its four DBT cells") should read: in every DBT cell with whole readings; one cell's
  readings are partial. Same flaw in `path-end.txt`'s ranges (`dbts_b_max` LOSS P sent/(ask+fill) down to 0.1).
* **m1 closed**: 2 void (P, `usb_cine` LOSS J1 round 3, LONG J1 round 2), recounted from the rows; 5 failed.
* **m2 closed**: "never measurably slower", the `usb_cine` LONG J1 x1.10 tie named.
* **m3 closed**: the arm shown `bbr` by `run.mjs` `ARGS.afbbr`; the check's premise said refuted under LONG's 0.1 % loss.
* **n1, n2 closed** as the review states them (mean-frame divisor; 5 of 6 orders, `AA, P, AB` never).
* **Nothing else changed**: both diffs only add dated lines and the release line's entry; no verdict, timing or row moved.
* **m (new)**: the ADR bullet's kept sentence "one 0.47 MB clip at P's ~8 Mbit/s" (the US fill's gain) leans on the
  corrected figure and its correction does not name it; P on US LOSS ends at 31 KB, 5.8 Mbit/s at 44 ms (`path-end.txt`).
* **n (new)**: "11-15 losses a visit" counts congestion events, not lost packets (one event can cover several).

## Result

1. FRAME-SIZE-SCALE-FIX closes B1, m1-m3, n1 and n2 as the review asked; verdicts and timings unchanged; links resolve.
2. M1 is written as asked, but one of its four cells (`dbts_b1` LOSS J1 AB) rests on 3 of 5 visits whose wire counter
   reads below the frame bytes; its "exception" is an artefact. 10 of 173 visits read so. Not a blocker: the claim the
   owner reads (the candidate sends up to twice and loses near half on the lossy path) holds on the whole visits.
3. Fixtures and limits: those of FRAME-SIZE-SCALE (three `-q8-g8` view series, the userspace relay in one 4-vCPU
   container, headless Chromium, software decode, 5 rounds, 180 visits). This row re-ran only scripts over those rows.
   No phone, no real link, not the lab host.
4. Owner: nothing to decide. A one-line correction of M1's exception and the US sentence can ride any later edit of the ADR.

*For the owner:* the corrected write-up now explains the release's slowness truthfully: its sender slows down at every
random loss on the test paths and recovers slowly over a long round trip; nothing caps it. One new caution: in about one
visit in seventeen the server's count of bytes it put on the wire is lower than the bytes of the frames it delivered,
which cannot be, so those counts are incomplete. One cell the fix called an exception (little data lost) is made of such
visits; in its complete visits the candidate also sent about twice the data and lost almost half. So the price stands
everywhere on the lossy path, and the byte counters need a look before any byte figure is quoted alone.
