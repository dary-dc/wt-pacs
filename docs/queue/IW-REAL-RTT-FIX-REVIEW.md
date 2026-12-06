state: done
started: 2026-12-06 14:14 UTC
heartbeat: 2026-12-06 14:22 UTC
by: myvvnpXr
outputs: findings here; checks in docs/queue/IW-REAL-RTT-FIX-REVIEW/ (recompute.py, the timed phase rows, the mutant's rows, the before/after forms rows); claude/cell-profiles 5004e821a (docs/lines/codecs.md, one entry); nothing merged, no PR, no fix row (no blocker)
## Resume
Done. Nothing to resume.

## Result

Verdict: **no blocker**; three minor wordings and two nits, for whoever next touches the page. Reviewed blind (this session wrote none of
IW-REAL-RTT, its review or its fix): `claude/cell-profiles` `f47b55ef7..758b1873b`.

1. **The correction against B1 and M1: holds.** "+22 %, it does not pay" is withdrawn in the page, `design.md` and the codecs line; the
   phase explanation matches the review's numbers (ask ~745 against ~881 ms; 81 ms [79, 86] and 95 ms [70, 101]); the trace reads 10.0,
   5.3, 10.9 Mbit/s a 100 ms at 700-1 000 ms (*derived* here from `Verizon-LTE-short.down`, sha256 `c918436fbd6246af`, 1 500 B a slot).
   M1 (one loss draw, `--seed 1`) and N1 (11:28) are stated in place.
2. **Protocol before rows: holds.** Protocol `ce18bf850` 13:44:26, rows `ebae210f6` 13:53:27 UTC. The rows carry no clock, so I timed
   the cell here: 16 runs of `phase 4` in 76 s (*measured*), so 96 runs take about 7.6 min, which fits the 9 min between the commits.
   Offsets (2i+1) x 140 000 / 48, seeds 2000+i and AB/BA order match the protocol in all 96 rows.
3. **Summary recomputed from the rows** (own code, numpy bootstrap, `recompute.py`): every median, paired difference, win count and loss
   mean matches; intervals within bootstrap noise (250 kB ask [-5.9, +2.9] against the page's [-5.5, +2.9]; session [-27.1, -2.0]
   against [-27.1, -1.5]). The 8 loss-free pairs at 250 kB do read +0.1 / -11.6.
4. **Lab changes leave the other cells as before** (*measured*, interleaved base/fix/base/fix, `forms` on `lte-trace` and `lte` at 50 kB,
   2 rounds a block, `f47b55ef7` against `758b1873b`): the same row fields and arm order; every arm's median within 5 ms of the other build's
   (e.g. `lte` push 12 000: 56.0 against 55.5 ms). The `READY` line's new `offset_ms=` field breaks no parser (`check_forms.py`,
   `tun_check.sh`, `link_impair_check.sh` read `epoch=` and `mean_kbit=` only). `--trace-offset-ms` is right: a relay's first slot
   after offsets 2 916, 70 000, 137 083 ms is the trace's 2 921, 70 001, 137 084 ms (past slots skipped, not burst).
   **Mutant**: the offset ignored, `phase 4` at 250 kB brings the artefact back, 38 400 B's ask +48 to +69 ms in every round; with the
   offset, 38 400 - 12 000 reads -5 to +13 ms. So the rerun's answer rests on the offset working, and it does. No test covers it (N2).
5. **Minor M1**: "met a congestion event in every session (0.55 with 12 000)" is not in the rows: at 250 kB 38 400 B had one in 13 of 23
   sessions (mean 1.22), 12 000 B in 10 of 23 (mean 0.61).
6. **Minor M2**: "the whole session is 1 to 3 % shorter" (verdict; `design.md` "-1 to -3 %") over-reads 250 kB: -11.6 of 2 970.9 ms is
   -0.4 %, as the page's own bullet says ("under 1 %"). It should read 0 to -3 %. The codecs line is corrected here (`5004e821a`).
7. **Minor M3**: the page names queue rows in `docs/` ("IW-REAL-RTT-REVIEW B1, M1, N1"; CLAUDE.md §Names, §Docs: row names stay in the
   ledger) and quotes the review's measured numbers without a link to their raw rows (`claude/work-ledger:docs/queue/IW-REAL-RTT-REVIEW/`).
8. Nits: N1 the ask's spread "153 to 2 276 ms in both arms" is 12 000's; 38 400's is 145-2 278. N2 no check of `--trace-offset-ms`
   in `link_impair_check.sh`; item 4's mutant shows one would be cheap.
9. **Scope** of the verdict as the page states it holds: `lte-trace` only, 24 phases and seeds a size, random 50/250 kB frames, one 4-core
   cloud container, the quinn `first_ask` client. This review's own runs: the same kind of container, 2-4 rounds a block (few; they test
   sameness and the mechanism, not the effect size), 9 of 96 runs VOID across them. No browser, no phone, no real link.

Gate: not run whole (the fix's report: no `wasm-pack` here); `scripts/comment_budget.sh` ok on `758b1873b`; both builds compile.

For the owner, in plain words. The fix row corrected the page where the review showed the "bigger first burst costs 22 %" was a
coincidence of replaying the LTE recording from its start every time, and reran the comparison starting the recording at 24 different
moments. I checked that the page now says what the review measured, recomputed its table from the raw rows (it matches), timed the
cell to confirm it could only have run after its plan was written, and ran the old and new lab code side by side to see that the
other measurements are unchanged (they are). I also broke the new "start the recording later" option on purpose: the false 50-ms
cost comes straight back, so the rerun's answer really depends on that option, which works. The conclusion stands: the bigger first
burst neither costs nor clearly helps the first request after opening, and saves a little on the whole session (under 1 % for large
frames, about 3 % for small ones; the page says 1 to 3 %, slightly too generous). Nothing in the product changes; a real link decides.
