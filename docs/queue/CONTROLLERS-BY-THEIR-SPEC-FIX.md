state: done
started: 2026-12-26 01:57 UTC
heartbeat: 2026-12-26 02:23 UTC
by: 7wzGmyPY
outputs: claude/controllers-by-spec, c83313226, PR 941

## Resume

2026-12-26 02:12 UTC: c83313226 pushed, notes+mutants on the ledger (25ea79855); waiting on PR 941's CI (gate lab/native/product), then ledger.py done
2026-12-26 02:06 UTC: c83313226: page and line doc corrected (B1-B3, m1-m8); next: merged-tree size and gate --quick on a scratch merge onto claude/release-v0, mutate.py to the ledger, result
2026-12-26 02:03 UTC: cb71ef7b6: controllers.py fixed (CAP 10 MB, css_exit_window, inflight_too_high per ACK, an assert per function; 33 mutants killed by scratch mutate.py); next: controllers.md corrected in place for B1-B3, m2-m8, then line doc, check_links, merged-tree size
2026-12-26 01:58 UTC: Claimed; reading controllers.md/.py at 4810db5c8 on claude/controllers-by-spec; next B1 (cap = min(15 MiB conn, 10 MB send window)) in controllers.py, then B2, B3, m1-m8
2026-12-26 01:57 UTC: claimed. Next: the brief.

## Result

Done: `docs/transport/controllers.md` and `controllers.py` corrected in place, each dated, on `claude/controllers-by-spec` `c83313226` (PR 941). Theory only. Nothing was timed and the product is unchanged.
B1: the in-flight cap is now 10 MB, the smaller of quinn's send window and Chromium's 15 MiB connection window, because the release sends each frame on its own stream. No buffer here reaches it. With nothing lost, the queue at the cellular median is 350–725 ms under NewReno and 500–725 ms under CUBIC. A 2.1 MB jump waits 914 ms against 189 (was 463 ms and 652 ms). These are derived and match the review's numbers.
B2: HyStart++'s CSS, with K = 0 after it, leaves 66–157 ms of queue at the median (was ~4 ms). CUBIC then needs 23–24 s of window-limited sending to reach the buffer's top. That is one step past the review: during the 2.7 s fill CUBIC's jump waits 255–346 ms, not 914. The derivation is in the row's `notes.md` for the fix review to check.
B3: BBRv3's loss check now runs on every ACK. Its cut uses `max(RS.tx_in_flight, …)`, as the draft writes it. At 1 % random loss a third of probes are cut (33–41 %, simulated, iid loss), and BBRv3 gives up at most 5–6 % of the rate beyond the loss itself (an upper bound).
m1: `check()` now has an assert for each function. All 33 mutants fail it, the review's seven among them (`mutants.txt`). m2 to m8 are done as the findings ask.
Checks: every new quote was checked word for word against the refetched sources, whose hashes match the page's. `check_links.py` shows 3 unresolved links, none from this PR. The comment budget is ok, and the line docs fit on the tree merged onto `claude/release-v0`. The local gate stops at its prerequisites, because there is no built WASM client here. CI on PR 941 is green: gate-passed, gate lab, native and product, and deploy.
For the owner, in plain words: when nothing is lost, a loss-based controller fills the phone's queue at the tower, up to about 0.7 s at the median, and a jump's frame then waits 0.9 s instead of 0.19 s. CUBIC's careful start leaves only about 0.1 s of queue during the opening load; the full queue comes after about twenty seconds of continuous sending. With one packet lost in a hundred by chance, BBRv3 cuts about one probe in three, which costs it at most about 5 % of its speed. The direction of every verdict holds; only the sizes moved.
