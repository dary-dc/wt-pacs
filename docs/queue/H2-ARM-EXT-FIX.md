state: done
started: 2026-12-12 02:08 UTC
heartbeat: 2026-12-12 02:15 UTC
by: B2UVMKoj
outputs: claude/h2-arm-build 0c167e440 (the corrections' date), 623ed69c6 (h2_read.py: the 90 s void, the void share; three tests), 5f935eb24 (read-policer-10.json, read-policer-10-w.txt), 991d3dfbd (evidence/h3-fetch.md §The extension, docs/lines/transport.md, corrected in place); claude/work-ledger docs/queue/H2-ARM-RUN/w_ratios.py (the void share on W ÷ S, W ÷ H), docs/queue/H2-ARM-EXT.md (Result corrected in place); nothing run against the host, nothing merged, no PR (none named)
## Resume
2026-12-12 02:15 UTC: **done.** Nothing to resume. Next: H2-ARM-EXT-FIX-REVIEW.
2026-12-12 02:14 UTC: evidence and line doc corrected (991d3dfbd; dated at 02:14 by 0c167e440). Next: H2-ARM-EXT.md's Result, done.
2026-12-12 02:13 UTC: B1 code 623ed69c6; policer-10 read again 5f935eb24; w_ratios.py with the void share. Next: the docs.
2026-12-12 02:08 UTC: claimed (two minutes before the row's not-before of 02:10; its inputs were done at 02:07).
## Result
**Done: B1 closed, M1, m1, m2 written** (`claude/h2-arm-build` `991d3dfbd`).
1. **B1, code**: `h2_read.py` voids a check past 90 s (`VOID_MS`, §8.1.1) and gives `no verdict (void share)` to any reading an arm enters with more than an eighth of its rounds void in a kind of block (`VOID_SHARE`, §8.1), for H ÷ S, every bbr ÷ cubic and S-stock ÷ S; `w_ratios.py` the same for W ÷ S and W ÷ H. A round without the reading (W's K0) is not a void. Three tests (90 000 ms read, 90 001 void; 2 of 16 kept, 3 of 16 none; one slow S check takes every K1 verdict S enters and no K2 one); 8 mutants, each fails a test. `h2_read_test.py` 20 pass, `h3_read_test.py`, `scrub_test.py`, `assign_test.py`, `h3.test.mjs` pass; comment budget ok; `check_links.py` 0 unresolved.
2. **B1, the read**: held changes under `policer-10`: K2 last W ÷ S and W ÷ H worse -> **not decided** (D1 no W reading under 90 s, D2 1 of 5 void -> no verdict); K1 W bbr ÷ cubic not decided -> **no verdict (void share)** in both runs. Every other job (A1, A1d, A2c, B1, B2, C1, C2, E2) read with the old and new reader: no held verdict moves (one per-run change, B2 `loss3-40` K2 last W bbr ÷ cubic and W ÷ S/H, run 2 only, already not decided when held).
3. **Against the review's `rederived-void90.txt`**: the held verdicts equal; per run, D2's K2 W ÷ S and W ÷ H read "worse" there, "no verdict" here, because that file applies the 90 s void and not the void share, which B1 asks for too (1 of 5 > 1/8).
4. **M1, m1, m2**: written in `h3-fetch.md` §The extension, each a dated correction with the old text kept: the censored bbr medians and the two clusters (2.3-10.3 s, 20.9-66.9 s), SC1-SC4 and SC6, the policer's n and D1's margins 0.007 and 0.010.
5. **Not done here, for the coordinator**: the harness (`h3.mjs`) still waits 120 s, not 90 (the brief names the reader only), and `9ce84d690` is still not on `claude/net-check`.
6. **Fixtures and limits**: no new measurement; the reads are H2-ARM-EXT's rows (`usb_cine`, 64 frames, lossy-sourced: a function check; `usb_cine-q8-g8`, 467 kB; one ~53 Mbit/s lab host, 2 CPUs; runners AWS us-west-2, Azure centralus, AWS us-east-1, 4 vCPU, headless Chromium 141, software decode; netem and a tbf policer, not a carrier; 4-8 rounds a kind under the policer). The whole gate not run (lab Python and docs only; its lab steps run by hand).
7. Owner: nothing to decide.

*For the owner, in plain words*: the reading program now enforces two rules the plan had written down but nothing applied: a test that takes over 90 seconds does not count, and a side that loses more than one test in eight gets no verdict. Read again with them, two claims about the policed link fall: our WebTransport's "four to twenty-five times slower" on the sixteen-frame fetch (it never finished within 90 seconds in the first run, so it was slower, but the plan does not let us say by how much), and BBR's effect on our single-file fetch (three of twelve tries stalled, the rest anywhere from 2 to 67 seconds). The single-file result, eight to twenty times slower than HTTP/2 and HTTP/3, still stands. Nothing else measured so far changes.
