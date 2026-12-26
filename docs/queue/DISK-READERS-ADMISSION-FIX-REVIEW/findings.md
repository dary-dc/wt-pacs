# DISK-READERS-ADMISSION-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/disk-readers-admission-fix` `a8cf8c2b8`, draft PR 980 into
`claude/disk-readers`, against its brief and plan (`docs/queue-measure-2026-12-22.md` §DISK-READERS-ADMISSION-FIX) and
§Reviews. Base `claude/disk-readers-runners` `9b56c6ddd` (an ancestor). Rows read from run 51923870451's two artifacts
(downloaded) and from `lab/disk-readers/rows/2026-12-26-runners/<runner>/`; recomputed with
`../DISK-READERS-FORCED-ON-RUNNERS-REVIEW/recompute.py` (written by neither this row nor the fix) and [`threads.py`](threads.py)
(per-row thread range).

## Checked, holds

* **The code is the brief's (a) and (b), nothing else.** `run.sh`: one `trap 'kill $(jobs -p) ...' EXIT` and
  `--max-sessions $((2 * sessions)) --max-sessions-per-address $((2 * sessions))` on the cell's server; no new flag, no
  server change. `cell` runs in the main shell (`cell ... >>"$TSV"`), so `jobs -p` sees the server and the sampler. No
  simpler form found.
* **The claims rerun** (4-vCPU cloud container, behaviour only, no time quoted): `SESSIONS="1 64" run.sh --quick` ran to
  its summary, exit 0; every `s64` row 512 misses, 64 rings on ring arms, 0 on pool arms. Admission arguments removed,
  `SESSIONS=64 --quick`: "the server refused to accept a new connection", exit 1 at 6 s, no `series-server` or sampler
  left (`pgrep`). Trap removed as well, piped through `cat`: still hanging at 150 s with the server running; killed
  by this review. The brief's wrong-`--series` check was replaced by the refused cell, with the reason said on the page
  (the server dies before its sampler starts): accepted.
* **The run is what the page says.** Run 51923870451, push to `claude/disk-readers-admission-fix` at `0fa0becdc`, both jobs
  `success`. Committed `rows.tsv`, `summary.txt`, `timing.txt` byte-identical to the artifacts; `host.txt` differs only in
  the runner name removed. 168 rows a host (6 rounds × 4 counts × 7 arms), none left out by the protocol's rule. Timing
  (x64 build 98 s, cells 278 s; arm64 69 s, 190 s), the hosts' table, the use ranges, `SATURATED` at 16, 64 and 256, every
  CPU-a-frame contrast at 16, 64 and 256 as quoted (x64 `s256` ring −3.7 % and −4.8 %, resolution 3.0 %; the nearest
  other, pool 4 against 1 +2.4 %, a tie by signs 67 %).
* **The workflow**: only its trigger moved to this branch and its `SESSIONS` line went, as the brief asks; `contents: read`,
  no secret, actions pinned.
* Scratch merge onto `claude/disk-readers` `ac7319f44` (`--no-ff`, clean): every line doc within 12 288 B (`codecs.md` at
  12 288 exactly), `comment_budget.sh` ok, `check_links.py` 3 unresolved before and after (all in `docs/cloud-queue.md`).

## Blockers

**B1. The 1- and 16-session numbers are swapped between the hosts.** On the rows (and in each host's own `summary.txt`):
server CPU a frame is x64 **607–621** µs at `s1`, **548–557** at `s16`; arm64 **438–443**, **388–390**. The page gives
x64 438–443 and 388–390, arm64 607–621 and 548–557. The same swap in the other `s1` and `s16` figures: "at 1 session
arm64 resolves the ring lower by 1.6 % and 2.1 % (resolution 1.0 %); x64 ties" is x64's result (arm64 ties, −0.7 % and
−0.4 %, resolution 0.8 %); the thread medians' first two entries (x64 `A1` is 4 → 7.5, `A3` 5.5 → 37; arm64 `A1` 3.5 → 3,
`A3` 4 → 10.5). And from it a false sentence: "Why arm64's falls by half from 16 to 64 sessions is not measured": arm64
falls 388 → 237 (−39 %), x64 551 → 379 (−31 %); neither halves. The 64 and 256 figures are right.

**B2. The threads bullet and the verdict read medians where the rows spread far wider**, the flaw
DISK-READERS-FORCED-ON-RUNNERS-REVIEW's B1 found in the 12-25 section. Per-row `threads_peak` (`threads.py`): the ring
arms hold 3–4 in every one of their 144 rows (both hosts); the pool arms reach, at 256 sessions, x64 `A1` 122, `A1aa` 79, `A2` 109, `A3` 151
and arm64 `A1` 233, `A1aa` 50, `A2` 209, `A3` 270; at 64, arm64 `A3` reaches 258. "Holds 3–4 threads where the pool's
rise to 63–92 at 256 sessions" and the owner's "grows to 60–90" are medians no reader of the rows would recover. The
verdict's direction holds and is stronger than written.

## Minors (for the file's gathering row)

* **m1.** The §Protocol admission line landed at `4d3a86966`, after the counted run (`0fa0becdc`); it is dated
  "added 2026-12-26" and describes what the run's script did, and no prediction moved. Say "(added 2026-12-26, before
  run 51923870451 as `run.sh`, after it on the page)" or leave as is.

## Verdict

Not ready to merge: B1 and B2 are Results claims the rows contradict. Fix row DISK-READERS-ADMISSION-FIX-2 and its review
appended. The code and the run are right; only words change.
