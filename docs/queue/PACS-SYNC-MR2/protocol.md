# M-R2 protocol: the bytes of rsync's file list for the metadata call

Pre-registered 2026-12-06 by the PACS-SYNC-MR2 queue worker, before any row. The measurement is `docs/ingest/rsync-updates.md`
§7 M-R2 on `main` (`ab2cc0fb0`); its prediction and its decision bounds are that file's, copied here unchanged.

## What it decides (quoted from `rsync-updates.md` on `main`)

* §7: "**M-R2** | bytes of rsync's file list for ct's series directory and the 2 000-instance one, with and without `-z` |
  40–60 KB and 300–420 KB raw; `-z` ≤ 0.6× | outside | P2's and P4's per-event cost".
* §6.1: "(2) rsync's file list compresses to **≤ 34 KB for ct and ≤ 221 KB at 2 000 instances** (0.5 Mbit/s × the bar −
  the snapshot + the item list: 62.5 − 35.3 + 7 and 312.5 − 116 + 25), which M-R2 measures; on satellite the raw listing passes."

## Fixtures

* **ct**: the median series of `lab/metadata-store` (`repetition/series.json`: ACRIN-NSCLC-FDG-PET, "CT Spiral 5.0 B40s",
  262 instances), fetched by `repetition/fetch.py` (SHA-256 checked), written by the PCS's parser `ESIPFfiled` at the commit
  `parser-output/build.sh` pins; the tree is what the parser writes, frames included.
* **2 000**: `sync/sync.py`'s `synthetic(groups, 2000)` on ct's groups, written at its paths (the frames are not written: the
  metadata call does not carry them).
* Limits: one real series and one synthetic; mtimes are those of one parser run (rsync omits a time equal to the previous
  entry's, so a tree written over hours lists up to a few bytes more per entry: a second variant gives each file its own second).

## Calls (rsync 3.2.8, protocol 31, both ends on one host through a byte-counting pipe as the remote shell)

The metadata call as `docs/ingest/rsync-delivery.md` §6 recommends it: `rsync -t --files-from=UNIT.list --from0` from the
exam directory, UNIT.list every group file of the series (exam, series, instance and private groups; P4 resends them all),
sorted. A second shape, `rsync -t -r` of the series directory with the frame directories excluded, is the one §2's estimate
assumes. Compression variants: none; `-z --zc=zlib`; `-z --zc=zstd --zl=1` (the recommended one); `-z` alone (what 3.2.8
negotiates is reported).

Each call twice: `--dry-run` (the file list and the protocol's own bytes, no data) and to an empty destination (the whole
call). Bytes each way counted at the pipe; rsync's `--stats` "File list size" recorded beside them. Three runs a cell,
variants interleaved run by run (bytes are expected to be deterministic; the runs show it).

## Read

* **The listing** = sender-to-receiver bytes of the dry run. Its prediction holds if no compression gives 40–60 KB (ct) and
  300–420 KB (2 000), and each `-z` variant gives ≤ 0.6× of that; contradicted outside.
* **Condition (2)** of §6.1 holds if the listing under `-z --zc=zstd --zl=1` is ≤ 34 KB (ct) and ≤ 221 KB (2 000).
* Beyond the brief, recorded only: the whole call's bytes under `--zc=zstd --zl=1` against #223's snapshot (35 KB, 116 KB),
  M-R3's prediction (≤ 1.3×); M-R3 is not this row's and is not claimed past these two fixtures.
