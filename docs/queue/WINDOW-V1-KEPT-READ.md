state: done
started: 2026-12-03 00:06 UTC
heartbeat: 2026-12-03 00:49 UTC
by: Qhb6Aw6J
outputs: docs/queue/WINDOW-V1-KEPT-READ/ on claude/work-ledger: answer.md; rows-c1-lte-1203.jsonl, rows-b1-lte-1203.jsonl,
  rows-b1-held-1203.jsonl (measured); summary-*-1203.txt (stages.py); kept-read.mjs, stamps.patch (lab only, on
  claude/eval-release 8233112a7); docs/lines/client.md §Open 2. No product change, no PR.
## Resume
Done. Nothing left. WINDOW-V1-DESIGN (held) reads answer.md §4.
## Result
* **dbts_c1-q8-g8-cut, J2 on LTE** (measured, 9 rounds, 5 arms interleaved): P 254 ms, V (cache) 376 x1.48 [1.33-1.81],
  M (cache in memory) 336 x1.32, H (jumped group decoded alone first, lab lever) 170 **x0.67 [0.64-0.80]**; AA x0.89.
* The read is not the cost: keyframe in hand at 9 ms (OPFS open ~4, bytes ~3, XXH3 0.06 ms) against P's wire 57 ms.
* The order is: the cache readies all 21 wanted frames within 12 ms, so three decoders start three groups at once
  and the jumped group decodes at 103 ms a frame against P's 51 (the link paces P's arrivals). H: 41 ms a frame,
  the whole window decoded 66 ms later than V's, still before P's.
* **dbts_b1-q8-g8**: the frame was never read from the cache (0 of 9 V visits): the keep part held frames 0-39 only,
  its G·T bound (G ~11 Mbit/s, derived, decoder-paced, on a 50 Mbit/s link) about 30 frames. §12.14's b1 x1.06
  compared two wire paths; here V x1.06, H x0.98, ties.
* LOSS x1.41 (b1, §12.14's rows, derived): the keep part still sending at 15 s (11 567 of 16 275 packets): J1's mechanism.
* Design (answer.md §4): a decode order for a held window (reader's group alone first); G measured off the decoders'
  pace undercounts the keep part; §12.14's "no faster on both series" holds for dbts_c1 only, to correct in place.
* Fixtures/limits: the two q8 g8 DBT views and their exact series; J2, LTE only; one 4-vCPU container, headless
  Chromium, SwiftShader, software decode, the relay on its own core; no phone, Firefox, real link, ultrasound.
* Owner: nothing to decide; H is a lab lever, a product change would be its own timed row.

*For the owner:* reading a slice back from local storage is fast, about a hundredth of a second, but it hands over
every nearby slice at once, so three groups decode together and the slice you asked for decodes at half speed. Over
the network the slices trickle in, so yours decodes alone. Decoding your group first made the jump a third faster
than today's viewer (170 against 254 ms here). On the larger study, the download-ahead never had the slice: its
speed estimate is taken while the decoders set the pace, so it stops about 30 slices ahead. Both are inputs for
the window's next version; nothing in the product changed. Full reasoning: docs/queue/WINDOW-V1-KEPT-READ/answer.md.
