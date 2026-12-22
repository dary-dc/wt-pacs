# WASTE-CLIENT-REVIEW: findings

Blind review (this session wrote none of WASTE-CLIENT), 2026-12-22 15:56–16:30 UTC, by `docs/queue-measure-2026-12-22.md`
§Reviews (a measurement). Read: `docs/queue/WASTE-CLIENT/page.md` and its history on `claude/work-ledger`;
`lab/waste-client/` and `client/` on `claude/waste-client` at `0acec6f46` (from `claude/release-v0` `822bfd511`);
push times from GitHub's activity API. Not rerun: the harness (the rows recompute, and no count is in doubt); no phone,
no lab host.

## The checks of §Reviews

| check | verdict | evidence |
| --- | --- | --- |
| page pushed before the first counted run | **yes** | page `4d3275440` pushed 15:38:57 UTC; harness `94178ce35` pushed 15:40:30, page's note of it `a6800e5f7` 15:40:37; the counted run 15:41–15:45; rows `8a5abc31b` pushed 15:46:42. `git diff 4d3275440 8c5997368` changes only the clock times (written 16:40/16:20, corrected to 15:37/15:35) and adds the harness note: no floor, prediction or bar changed. The aborted start (about 15:38, no row kept) may have begun seconds before the page's push; nothing counted came from it |
| rows are what the page says | **yes** | 10 rows, rounds 0–4 × cold/reopen, all shown and filled; probe counts are cumulative per phase, and R11's 6 cold (5 `poll`, 1 `watch`) are the idle phase's increments over the fill's (round 0: `poll` 10 − 5, `watch` 1 − 0, `Controller.emit` 42 − 42) |
| numbers recompute | **yes** | `python3 lab/waste-client/table.py lab/waste-client/rows/2026-12-22.jsonl` reproduces every figure of the page's table; ratios 2 091/3 655 = 57 %, 740/2 852 = 26 %, 412/1 075 = 38 %, 810 776/1 803 = 450 a pass, 1 792/33 = 54 |
| claims inside the fixtures | **yes** | every figure is a count or a share on this container; "no phone time is claimed" holds; the fixture's limits (one series shape, loopback, 4 cores, no WASM client, no level or exact series) are named |
| an arm below its best | n/a | one build, no arms; the fix rows carry the interleaved runs |
| the functions named do what is said | **yes** | `controller.js:184–192` `#arrived` calls `#have` (→ `want()` → `#parts` → `wantOrder`) and `#fillSize` (→ `#parts`) up to twice; `downloader.js:398–417` `serveKept` filters all of `decodeOrder` and is called from `pump` (186) and `serveWant` (437); `cache.js:72–76` `store` allocates bytes + 8 and `set`s every byte |

No blocker.

## Findings

**M1 (major, on an appended brief, corrected in place).** KEPT-PASS-ON-NEED's option (a), "no pass when no frame of
the decode order is kept and not in hand … (cold: none ever)", would also skip `serveKept`'s re-rank of the queued
frames (`downloader.js:413–416`), the only place the decode queue is re-ordered by a new want: cold, frames the wire
delivered before a jump would then be decoded in the old want's order. *Theory, from the code*; not counted. The
cache-less path already runs without the re-rank (`if (!cache) return;`), so it may cost little, but the brief's checks
(reads' order on a reopen and a jump) do not reach it. Note added to the brief: keep the re-rank on a want change, and
check the decode queue's order after a cold jump.

**M2 (major, on the page's R11 action).** The page leaves the one stall-watch firing ≈3 s after the fill to "the
queue's row on the stall's start"; that row, STALL-FROM-OLDEST-ASK, changes when silence is measured from, not that
`watch` (`downloader.js:594–601`) is left armed after the last owed frame lands. By the page's own bar a wake-up while
still is material and the file's first rule wants its action. Note added to STALL-FROM-OLDEST-ASK's brief: clear the
watch when nothing is owed, counted by `lab/waste-client/count.mjs` (R11 = 0 cold).

**m1.** R4's floor is 2 (one want at the open, one after the jump), counted 1: the open asks through `start` and the
downloader's `kept`, not a `port want` message, so the floor's model is wrong, not the count. The ratio ≤ 1 stands.

**m2.** CACHE-WRITE-NO-COPY's gain is quoted in bytes only. The rows show `cache.js` `store` *self* at 636–735 of the
downloader's ≈2 852 busy samples cold (about a quarter; `digest`, which stays, is separate), so the fix's CPU share is
material by the page's bar too. The fix row's interleaved run should count `store`'s self samples.

**m3.** R9's 26 %/38 % is `serveKept` *inclusive*, which on a reopen includes `fromCache` starting the reads the want
needs; self alone is 94–356 samples (4.6 % in round 0 cold, under the 5 % bar). The switch to inclusive samples was
made after the aborted first start (the page says so). The fix's gain is to be counted, not taken as 26–38 %.

**m4.** R13's writes are inferred from the reopen's listing of 600, not counted (the probe's OPFS-handle wrappers
counted nothing, as the page says). A frame written twice would not show; `write`'s `has(i)` guard (`cache.js:59`)
makes that unlikely (*theory*).

**m5.** The page's head still names the harness at `c17bfbb2e`; the counted run is on `94178ce35` (said under Results).

## Verdict

The measurement is sound inside its fixture: pre-registered, its rows as described, every figure recomputed, every
waste traced to the function named. The three fix rows stand as appended, with M1's and M2's notes. Not merged (the
row says so; WASTE-CLIENT has no PR).
