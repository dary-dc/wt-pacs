# M-R2: rsync's file list for the metadata call, measured 2026-12-06

Protocol: [`protocol.md`](protocol.md), pre-registered at `392ca45a5` before any row. Raw rows:
[`rows/calls-2026-12-06.jsonl`](rows/calls-2026-12-06.jsonl) (192 calls); table: [`rows/summary-2026-12-06.txt`](rows/summary-2026-12-06.txt);
scripts `count.py` (the byte-counting remote shell), `mr2.py`, `summary.py`.

**Fixtures and limits.** ct, the median series of `lab/metadata-store` (262 instances, 526 group files, 618 387 B of
metadata), written by the PCS's parser at the commit `build.sh` pins; the synthetic 2 000 (4 002 group files) from
`sync.py`'s `synthetic`. One real series. rsync 3.2.8, protocol 31, both ends in one cloud container joined by a pipe:
bytes, not time, so the host does not saturate anything measured here. Three runs a cell, interleaved; runs agree within
20 B (the multiplexed stream's framing). The pipe's count matches rsync's own "Total bytes sent" within 9 B; rsync's
"File list size" reads 0 or 65 535 for these calls and is not used.

## Measured (bytes from the sender, the PCS's uplink)

| | ct, `--files-from` | ct, `-r` the series | 2 000, `--files-from` | 2 000, `-r` the series |
| --- | ---: | ---: | ---: | ---: |
| listing (dry run), no `-z` | 55 892 | 60 655 | 383 601 | 386 763 |
| the same, `-z --zc=zstd --zl=1` · `--zc=zlib` · `-z` (zstd level 3 negotiated) | 1.000× · 1.000× · 1.000× | 1.000× each | 1.000× each | 1.000× each |
| the same, each file its own mtime | 54 572 | 59 075 | 376 699 | 373 927 |
| the whole call, `-z --zc=zstd --zl=1` | 100 461 | 104 857 | 591 419 | 594 164 |
| the whole call, no `-z` | 695 359 | 699 498 | 5 292 414 | 5 294 964 |

**`-z` does not compress the file list**, under any of the three choices: the dry run's bytes differ by at most 20 B
with and without it. That agrees with rsync(1) (fetched 2026-12-06 from download.samba.org, sha256 `5e2f38b36952`):
`--compress`: "With this option, rsync compresses the file data as it is sent to the destination machine", and in its
first example, "compression will be used to reduce the size of data portions of the transfer". rsync's code was not read.

## Against the prediction (`rsync-updates.md` §7, §6.1)

* **Raw listing, 40–60 KB and 300–420 KB: holds** for `--files-from` (55.9 KB, 383.6 KB); the recursive shape of ct is
  60.7 KB, 1 % above the top.
* **`-z` ≤ 0.6×: contradicted.** 1.000× in every cell.
* **§6.1's condition (2), the listing ≤ 34 KB for ct and ≤ 221 KB at 2 000: fails**, at 55.9 KB and 383.6 KB.
* *Recorded only, not this row's (M-R3):* the whole call beyond its listing is 44.6 KB for ct (1.26× #223's 35.3 KB
  snapshot) and 207.8 KB at 2 000 (1.79× its 116.2 KB); the latter includes rsync's per-file framing and checksums for
  4 002 files, which no part of this row separates.

## What it decides (*derived*: measured bytes at the link's rate; #223's rule, its item list 7 KB and 25 KB)

P4 − P3 for an event = (P4's whole metadata call − P3's item list) / the uplink's rate, both paying K and the same round trips
(§6.1):

| uplink | ct (bar 1 s) | 2 000 (bar 5 s) | #223's rule says |
| --- | ---: | ---: | --- |
| rural ADSL, 0.5 Mbit/s | 1.50 s | 9.06 s | **P3** |
| rural ADSL or satellite, 1 Mbit/s | 0.75 s | 4.53 s | E (P4) |
| satellite, 2 Mbit/s | 0.37 s | 2.27 s | E (P4) |

**Verdict, scoped to these two fixtures and rsync 3.2.8:** P4 (E) over rsync fails #223's rule on the 0.5 Mbit/s rural
ADSL uplink, by 0.5 s for ct and 4.1 s at 2 000, so P3 wins there; at 1 Mbit/s and above P4 passes, the 2 000 by 0.47 s.
The item list for P3 is #223's groups-only list, understated (`rsync-updates.md` §6.1, m3), which narrows these gaps in
P4's favour by an amount not computed. Ways P4 could pass at 0.5 Mbit/s, none measured: the metadata sent as one packed
file (one list entry, compressed as data), or fewer group files per instance.
