# CHOSEN-QUIC-RAW-TRIAL-FIX-REVIEW: findings (2026-12-27)

Blind review of `claude/chosen-quic-raw` at `0743bcf1b0` (PR 1018 into `claude/app-docs-gather` at `863b412e62`) against
the brief, the fix row's plan and the queue's §Reviews. The reviewer wrote none of the work. Verdict: **no blocker**.

## What was checked, and how

1. **The amendment before the run** (*read*): §Amended for NetworkConnection is `0e57a415e1` (00:53:03 UTC); run
   52034328880, the only run after it on the branch, was created 00:53:23 at `72188be6a5`, which holds it. Held.
2. **The rows are the artifact** (*read*): `chosen-quic-raw-ios` and `chosen-quic-raw-android` of run 52034328880
   downloaded; every committed file byte-equal to the artifact's (the `.gz` logs unzipped first); only `build.log`
   left out. Held.
3. **Recomputed against the served series** (*measured*, the first review's `recount.py`, its own frame hashes and leaf
   hashes from the served PEMs): the run's `demo-series` artifact `dbts_a1.sbnd` is SHA-256 `7ef50903a859f644…`, 56
   frames, the earlier runs' series. iOS: connection-fill 3/3 and connection-asks 3/3 at 56/56 exact, leaf the product's;
   connection-wrong-cert 0 of 3 opened, the validator ran once (`checked: 1`) on the product's leaf with the other
   certificate's hash as the pin; group fill and asks 0/56 in all 6, group wrong-cert refused 3/3. Android: fill, asks
   56/56 in 6/6, change 56/56, wrong-cert and product-cert 0 opened in 6/6. As the page says.
4. **The wrong-cert arm failing at the server** (*read*, `host/product.out`): "error 46: TLS alert error" 6 times; laid
   against `order.txt` session by session, one falls at each of 1-, 2-, 3-connection-wrong-cert and one at each group
   wrong-cert. Held.
5. **The control stream's id** (*read*): the server's log names no stream id. The app records "control (openStream):
   stream 0" in all 6 connection visits; the server (`serve_raw`, `accept_bi` once, wtransport over quinn) read the asks
   and sent 56 frames in each of those 6 sessions (`fills=1` or `tile_misses=56`, ~47 500 datagrams), where every group
   visit ended "accept control bidi: timed out" or timed out writing. The server side is *derived*, not printed (m1).
6. **The iOS verdict and server change 1** match the rows: viable from iOS 26 with the server unchanged, the old claim kept
   in a Corrected table as `docs/adr/disk-access.md` §2 does; change 1 scoped to the older API (m2).
7. **m1 and m2 of the first review done**: the group counts name all five runs (26 fill and asks, 13 wrong-cert,
   recounted: 4 x 3 rounds + 1 round); one clause says the earlier iOS mutants failed for missing frames.
8. **Mutants redone** (*measured*, this container): `verdict.py` and `mutants.sh` rerun on the committed rows give the
   committed `verdict.jsonl` line for line; both mutants turn `1-connection-fill` (iOS) and `1-fill` (Android) from ok to
   not ok. Two more of mine: a wrong-pin session marked opened turns 2-connection-wrong-cert not ok; one frame dropped
   turns 2-connection-asks not ok.
9. **Nothing outside the brief**: the diff touches `lab/chosen-quic-raw/` (a new `ios/Connection.swift`, the verify
   block shared as `acceptsLeaf`, the arms added to `run-ios.sh`, `mutants.sh`, one line of `verdict.py`), the page, the
   rows and `docs/lines/app.md`; no server code. Comment budget passes on every changed file.
10. **Merged tree**: a scratch `--no-ff` merge onto `claude/app-docs-gather` `863b412e62` is clean; every line doc within
    12 288 bytes. `scripts/gate.sh --quick` there stops at prerequisites (no WASM client build in this container;
    nothing installed): `gate.log` beside this file. CI's gate does not run on a PR not into `claude/release-v0`.

## Minors (wording only; for the row that gathers minors, no fix row)

* **m1.** The page's "the first `openStream` is stream 0" is the app's record; the server's log prints no stream id. Say
  so, and label the server side *derived*: its one `accept_bi` read the asks in those 6 sessions.
* **m2.** "an iPhone before iOS 26, not viable as the server stands" (Viability only) and server change 1's "iPhones
  before iOS 26" are *derived*: the older API was run on iOS 26.5 only. Label them.

Ready to merge: `claude/chosen-quic-raw`, `0743bcf1b0`.
