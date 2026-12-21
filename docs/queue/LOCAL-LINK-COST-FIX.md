state: done
started: 2026-12-21 21:05 UTC
heartbeat: 2026-12-21 21:08 UTC
by: qAZmgPQm
outputs: claude/local-link-cost dab24ea08, PR 593

## Resume

2026-12-21 21:07 UTC: pushed dab24ea08 on claude/local-link-cost (B1, m1-m4, n1-n3 closed; n2's line numbers argued); next: ledger done
2026-12-21 21:06 UTC: claimed; B1 confirmed at source (websocket_basic_stream.cc:137-162, :294-309) and readsize.py reproduces 106/101/62%; next: edit docs/native/evidence/local-link-cost.md + local_link_cost.py on claude/local-link-cost
2026-12-21 21:05 UTC: claimed. Next: the brief.

## Result

Closed on `claude/local-link-cost` `dab24ea08` (PR 593, not merged): `docs/native/evidence/local-link-cost.md`, `local_link_cost.py`, `docs/lines/native.md`.
B1 (agreed, derived from source): re-read `net/websockets/websocket_basic_stream.cc:137-162, 294-309` and `.h:89` at Chromium 153.0.8010.0; `OnRead(now)` precedes each `Read`, so the window is timed from read starts; `readsize.py` reproduces 106 reads, 101 of 1000 B, 62% of bytes in larger reads. No path found that keeps 1000 B through a frame, except a page draining the 64 KiB pipe slower than 1.2 MB/s (theory, stated in §2.1). The script now counts 100 reads of 1000 B after each gap then 32 KiB (105 a frame, 1 135 a fill); the Android WebSocket band is 1.2-6.5 ms a frame, 24-190 ms a fill, binds above 1 440 Mbit/s; output pasted into §3.
"27%" now 12%; W1t one threshold (under 7 ms a frame, 34 MB under 190 ms); W1r predicts about 100 small reads after each gap then 32 KiB, refuted by 1000 B through a whole frame.
m1: about 1.4 Gbit/s (recomputed after B1). m2: the longest task in front of the hop, in §Answer, §2.1, §2.2, §3, M1t (up to the 10 ms task). m3: about 3%, copies 1.5% and calls 1.1%. n1: L9's name restored (verified against Apple's JSON). n3: the coded frame note in §1; "262" gone with B1.
n2 argued in part: at the tag (googlesource, 2026-12-21) `input_stream.cc:121` is the `while` and `:151` is `GetByteArrayRegion`, as the study cites; the path of `android_stream_reader_url_loader.cc:431` now given.
Found in passing: the owner's paragraph said a 34 MB fill takes at most a quarter of a second; §3's slow end is 724 ms (iOS message channel); corrected. A dated correction note heads the file.
Not run: the gate (documents only; the comment budget passes).
Owner, in plain words: the review was right that Android's local socket switches to big reads partway through each picture; the study now says so, so that door is cheaper than first written (under 7 ms a picture) and its check no longer flags a correct phone. No verdict moves. No decision asked.
