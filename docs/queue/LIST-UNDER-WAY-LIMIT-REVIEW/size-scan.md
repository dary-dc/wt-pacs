# The send window's size, rerun by LIST-UNDER-WAY-LIMIT-REVIEW (model, 2026-12-30)

At `claude/list-under-way-limit` `fd01909a5`, three arms added to `lab/want-message/model/run.mjs` `ARMS` (not committed there):

    "S+w1MB": { list: true, rules: SPEC, window: 1_000_000 },
    "S+w0.5MB": { list: true, rules: SPEC, window: 500_000 },
    "S+w0.75MB": { list: true, rules: SPEC, window: 750_000 },

1. The page's grid (`under-way.jsonl`'s 17 slices, every arm plus S+w1MB): the 2 842 rows of `under-way.jsonl` come back
   byte for byte; S+w1MB, read by `under_way.py` with `LATER = ["S+w4MB", "S+w1MB"]`: behind today in 12 cells, the link idle
   over the cell's least by > 50 ms in 3 (the same cells as S+w2MB), stuck 0. Against S+w2MB: under it by more than 5 % in 17
   cells, over it in 4, a tie in 385.
2. The size scan, ACKDELAY 0 and 25, COND base, rtt and drop, FRAME 2.1 MB (default), 4.8 MB and 250 kB, every link, the
   seven gesture cells (252 cells a delay):

       for cond in base rtt drop; do for ad in 0 25; do for fr in "" 4800000 250000; do
         node run.mjs ARMS=T,S,S+4f,S+1MB,S+w2MB,S+rate,S+w4MB,S+w1MB,S+w0.75MB,S+w0.5MB \
           CELLS=BURST,FLICK,JUMPS,NORMAL,OPEN-SCROLL,RUN,TURN-CLOCK ACKDELAY=$ad ${fr:+FRAME=$fr} COND=$cond
       done; done; done

   Idle = linkIdleMs over the cell's least among these arms by > 50 ms; behind S = stop > 1.05 × S's + 50 ms.

   | window | a = 0: idle / behind S / sum of stops | a = 25 ms: idle / behind S / sum of stops |
   | --- | --- | --- |
   | S (L alone) | 0 / 0 / 455 s | 0 / 0 / 460 s |
   | 0.5 MB | 57 / 21 / 436 s | 101 / 39 / 452 s |
   | 0.75 MB | 32 / 7 / 433 s | 34 / 12 / 440 s |
   | 1 MB | 0 / 0 / 433 s | 16 / 4 / 438 s |
   | 2 MB | 0 / 0 / 435 s | 0 / 0 / 441 s |
   | 4 MB | 0 / 0 / 441 s | 0 / 0 / 447 s |

   1 MB's 16 idle cells at a = 25 ms are all c725 with the round trip × 3 (2.1 MB frames 0.21–0.96 s, 4.8 MB 0.81–1.83 s,
   250 kB 75–99 ms): R × (3m + a) = 12 875 B/ms × 103 ms = 1.33 MB > 1 MB, as the page's §1 theory says.
