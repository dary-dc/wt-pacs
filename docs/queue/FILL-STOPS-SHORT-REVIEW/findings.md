# FILL-STOPS-SHORT-REVIEW: findings

Blind review of FILL-STOPS-SHORT (PR 652, `claude/fill-stops-short` at `819aec0d5`), 2026-12-22, by a session that wrote none of it.
Scope: the six commits after the merge of `claude/waste-decode` (`a3f519a4e`); that merge's own content is WASTE-DECODE's, reviewed by WASTE-DECODE-REVIEW.

## Checked

* **Page before rows.** Protocol `8d22d7e72` committed 17:40:57 UTC (dry runs named, `80a6024a0` 17:41:04); the first counted row ends
  17:41:45 (a session lasts about 35 s), the rows' commit `3c77dbb6b` 17:45:13. The fix arm's prediction was written after the dry runs
  had shown the cause; the page says so.
* **Order.** Seed 20261225's draw (`0 parent fix, 1 fix parent, 2 parent fix, 3 fix parent, 4 parent fix, 5 fix parent`) is the order
  of `rows-fill-fix.jsonl`'s labels.
* **Recomputed from the rows** (`windows[].have/total`, the decoders' `got.decode.n`): today's code 9, 10, 11, 9, 11, 9 of 15 at 5 s
  and 30 s; interleaved parent 11, 11, 11, 11, 11, 15; fix 15 × 6 at both reads; decodes parent 58 × 5, 62; fix 62, 62, 61, 62, 62, 62.
  Every figure on the page, in §11.16 and in the Result matches. The strip states agree: in each short round 15 frames are held,
  6 to 4 of them outside the window the reader is in (the forward window not let go), every other frame kept coded.
* **The test.** S1b fails on the parent's `downloader.js` (nothing decoded) and passes on the fix. Mutants redone: `!held(i)` →
  `state !== "queued"` killed by S1b; their `!records.has(i + 1)` killed by another test; `state !== "decoding"` survives and is
  equivalent (a cached frame in hand is decoding).
* **The fix's form.** `serveWant` drops held frames from `order` right after `serveKept`; only a new want puts them back. The fix makes
  the first `serveKept` after a want count what every later one already counts, so it adds no read beyond today's steady state.
  Calling `serveKept` on an ack would also wake it, but leaves the turns spent; the one predicate is the simpler and the right form.
* **Nothing outside the brief.** `downloader.js` (one line), its test, `lab/waste-decode/{count.mjs,counters.js,arms.sh}` and rows,
  `cache-plan.md` §11.16, `docs/lines/client.md` (a few lines reworded to fit its size). `perf_counts`: 9 as in the baseline.
* **Gate**: stops at its prerequisites here (no WASM client build); its 38 node suites, perf_counts and the comment budget run by hand,
  all green (`hand-run.txt`). No CI runs on this branch (gate.yml's triggers); the merge into `claude/release-v0` runs it.

## Minors (none blocks; carried to the merger, no fix row)

* **m1** S1b holds one unacknowledged frame at `decoders: 1, perDecoder: 1`. A mutant excluding only the want's head when held
  (`!(held(i) && i === decodeOrder[0])`) passes the whole file, while the reader's case had six. A second want led by two held frames
  would kill it; the measured run covers the six.
* **m2** The plain-words line says "four or five slices short"; the rows show 4 to 6 short (9–11 of 15).
* **m3** `lab/waste-decode/arms.sh` copies each arm over `client/transport/downloader.js` and leaves the fix's copy there; its seed and
  round count are fixed in the script. The page names `run.sh` as the drawer; the run used a scratch copy of `arms.sh`, as it says later.

Verdict: **ready to merge: `claude/fill-stops-short`, `819aec0d5`** (it brings `claude/waste-decode` with it).
