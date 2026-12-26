# DISK-READERS-ADMISSION-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/disk-readers-admission-fix` `b3e2e8ab0`, draft PR 980 into
`claude/disk-readers`, against DISK-READERS-ADMISSION-FIX-REVIEW's B1 and B2, the FIX-2 brief and §Reviews. Words only:
nothing was run by the fix, nothing rerun here but recomputation.

Fixtures: the 12-26 forced run's committed rows, `lab/disk-readers/rows/2026-12-26-runners/ubuntu-24.04/rows.tsv`
(x86_64, EPYC 9V74, 4 vCPU) and `.../ubuntu-24.04-arm/rows.tsv` (aarch64, 4 vCPU), 168 rows each (6 rounds × 4 counts
× 7 arms), forced misses, loopback, one server and one client core. Scope: those two runners only.

## Checked, holds

* **Only the 12-26 section changed.** `5d8deb159..b3e2e8ab0` touches `asked-frame-readers.md` lines 329–377 only: the
  *Threads* bullet, the CPU-a-frame paragraph, the verdict's thread clause and the owner's paragraph. The merge
  `5d8deb159` carries `claude/disk-readers-runners` `34d409d0e` unchanged (its diff against `a8cf8c2b8` equals
  `9b56c6ddd..34d409d0e` but for hunk offsets and the one conflict line of the 12-25 owner's paragraph, both sides kept);
  the runners branch has not moved since. ADR §The readers of asked frames and `docs/lines/codecs.md` carry no number that
  changed: rightly untouched.
* **Every figure recomputed** (measured, from `rows.tsv`), by [`recheck.py`](recheck.py) (written by this review) and
  `../DISK-READERS-ADMISSION-FIX-REVIEW/threads.py`, and the `s1` contrasts from each host's `summary.txt`:
  * CPU a frame, arm medians' range: x64 607–621 / 548–557 / 364–380 / 387–405 µs at 1/16/64/256; arm64 438–443 /
    388–390 / 233–239 / 219–226. As written.
  * 16 → 64, pool·1 medians: x64 551 → 379 (−31.2 %), arm64 388 → 237 (−38.9 %). As written.
  * `s1` ring against pool: x64 RESOLVED −1.6 % and −2.1 % (resolution 1.0 %, signs 100 %); arm64 tie −0.7 % and −0.4 %
    (resolution 0.8 %). As written.
  * Threads, ring arms 3–4 in all 72 rows a host. Pool one-slot (`A1`, `A1aa`, `A2`) / `A3`: `s1` 3–4 both, `A3` 3–6
    (4 of 6 above 4) x64, 3–8 (3 of 6) arm64; `s16` 3–18 (8 of 18) / 4–62 x64, 3–19 (9 of 18) / 5–66 arm64; `s64` every
    pool row above 4, 6–66 / 10–80 x64, 5–66 / 16–258 arm64; `s256` 7–122 / 23–151 x64 (`A1` 122, `A1aa` 79, `A2` 109),
    9–233 / 12–270 arm64 (233, 50, 209). As written.
  * `A1aa` ÷ `A1` threads per round: `s16` −83..+350 % x64, −73..+500 % arm64; `s256` −91..+417 %, −89..+163 %. As written.
  * The *was* quotes match the replaced text, and the swapped entries they name (x64 `A1` 4 → 7.5, `A3` 5.5 → 37; arm64
    `A1` 3.5 → 3, `A3` 4 → 10.5) are each host's `summary.txt` medians.
* The verdict's ranges ("18–19 (one slot) and 62–66 (four slots) at 16, 66 and 80–258 at 64, 122–233 and 151–270 at 256")
  are the two hosts' per-group maxima above. The direction stays inside the fixtures; no device claim.
* Scratch merge onto `claude/disk-readers` `ac7319f44` (`--no-ff`, clean, `8ad7a3113`, not pushed): every line doc
  within 12 288 B (`codecs.md` at 12 288 exactly), `comment_budget.sh` ok, `check_links.py` 3 unresolved before and after
  (2 in `docs/cloud-queue.md`, 1 in `docs/av1/queue.md`; the fix's status said all in `cloud-queue.md`: a slip, nothing moved).

## Blockers

None.

## Minors (for the file's gathering row)

* **m1.** The owner's paragraph "as many as 120–270 at 256 readers" spans one-slot and four-slot maxima across hosts;
  each host's peak is 151 (x64) and 270 (arm64). Readable as is; "up to 151 on one machine, 270 on the other" is exact.
* **m2.** The words-only push `b3e2e8ab0` re-triggered the branch's forced-run workflow (both jobs ran on that commit;
  x64 success, arm64 in progress at 11:50 UTC). Its artifacts are not committed and change nothing on the page. The
  trigger names only `claude/disk-readers-admission-fix`, so a merge into `claude/disk-readers` starts no run; only
  further pushes to this branch would spend runner time.

## Verdict

ready to merge: `claude/disk-readers-admission-fix`, `b3e2e8ab0`. Not merged (§Merges).

For the owner, in plain words: the fix put the Intel and ARM machines' 1- and 16-reader numbers back on the right
machines and replaced the thread averages with what each run actually reached. I recomputed every one of those numbers
from the raw rows and each matches. The conclusion stands: the ring never used more than 4 threads; the pool jumped
to as many as 270.
