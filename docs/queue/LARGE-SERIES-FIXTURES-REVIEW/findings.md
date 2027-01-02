# LARGE-SERIES-FIXTURES-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of LARGE-SERIES-FIXTURES, 2027-01-02, by a session that wrote none of it:
the page `docs/queue/LARGE-SERIES-FIXTURES/page.md` (ledger) and `claude/large-series-fixtures` at `dad878767f` (draft PR 1120 into
`claude/release-v0`, from `c03da8432a`). Labels: **measured** (run here), **derived**, **theory**, **quoted**.

**Fixtures of this review and their limits:** one cloud container (4 CPU, 15 GB, about 58 GB of disk), the branch's generator on small
series (10 to 40 frames, 256×192 to 2560×3328) and one of 2.2 GB of sized bytes; headless Chromium with SwiftShader and the TypeScript
client only (no wasm client: its package is not built here); IDC's index `idc-index-data` 26.0.0 (the same as the page's); 32 of 1 877
objects of one public CT series. Nothing timed is quoted as the product's.

## Verdict

**One blocker (B1), in the real-data survey; the generator and the fix hold.** `LARGE-SERIES-FIXTURES-FIX` and its review are appended;
LARGE-SERIES-RUN waits on the review of the fix as well.

## What was rerun, and holds

| claim (page) | rerun here | result |
| --- | --- | --- |
| deterministic from the seed, across job counts (§3) | htj2k 10 frames 640×480 `--spread 0.3`, jobs 1 and 3; 40 frames 512×512, jobs 1 and 4 (three batches against one); bytes 10 × 5 000 B twice | **measured:** byte-identical bundles (`sha256`) each pair; seed 8 against seed 7 differs |
| no two frames share bytes (§2) | 40 frames, `--noise 0` (the volume alone) | **measured:** 40 distinct digests of 40 |
| the packer accepts both forms | every series above, and RGB 8 bits 256×192 × 20 | **measured:** all packed, `SBND` v1, `frameCount` right |
| the viewer opens it, digests verify (§4) | `check.mjs --client ts` on 12 frames of 1280×1664, default fill and `--preset on-demand` | **measured:** "every frame complete, exact and drawn", 12/12 and 3/12 |
| the default fill's check fails past the 256 MiB window: 14 frames of 2560×3328 pass, 16 fail (§4) | the same two series, seed 1 | **measured:** 14 pass; 16 fail, "frame 15 … never arrived" (derived: 256 MiB ÷ 17.0 MB decoded = 15.7 frames) |
| the viewer check failed over 2 GiB, fixed in `e1f0ebfa00` (§5 item 2) | the old and new `metadataOf` alone, under node 22, on a 2 200 012 324 B bundle and a 1.5 MB one | **measured:** old throws `ERR_FS_FILE_TOO_LARGE` on the large one and reads the small one; new reads both (the mutant is the old code) |
| the check on a decodable series over 2 GiB (§4 `dbt4`, `dbt10`) | 1 000 frames of 2560×3328, seed 31, on demand | see the section *Large decodable* below |
| three links fail the gate on `claude/release-v0` too (§4) | `scripts/check_links.py` on both trees | **measured:** the same three on each |
| IDC figures of §1's table | the page's first query, rerun | **measured:** US 91/18/6 631, MG 29/0/1 445, CT 399/63/9 120, SM 12 716/1 073/150 143: as written; YBR_FULL in 48 of 87 liver series; 14 liver series ≥ 4 570 MB |

Also read, and holding: the generator's frame names match the packer's `{i:03}` order past 999 frames (`tools/pack-series/src/main.rs:36`);
its batches write frame `start + i` for the index `ingest.coded` returns from 0 in each batch; nothing outside the brief changed (the diff is the
generator, the check's `metadataOf`, `docs/FIXTURES.md` §Large series and the line docs); comment budget passes. CI on PR 1120 at `dad878767f`:
`gate (lab)`, `parts`, `deploy` green, `gate (product)` still running when read (13:20 UTC).

## B1 (blocker): §1 misses the largest real series the product can ingest today

§1's table says of CT "351 of them `ldct_and_projection_data`: raw detector projections", and the verdict gives the liver ultrasound (refused by
the ingest) as the one real candidate. The other 48 CT series of 1 GB or more were not read. Among them (**measured**, `idc.py` and `idc.txt`
beside this file):

* `nlm_visible_human_project`, licence **CC BY 4.0** in the index, "Whole-body CT stitched from 3 series, 0.527344 mm, single-frame" (quoted,
  `SeriesDescription`): 1 877 objects, MONOCHROME2, Explicit VR Little Endian, 3 437 MB stored, series
  `1.2.826.0.1.3680043.8.498.10164859018672801577886717887326215870`; three more like it at 3.4 GB, two single-frame and the multi-frame twins.
* 32 of its objects (every 31st key of the bucket's first 1 000, so a spread sample: 984×929, 16 bits stored, signed, `LossyImageCompression`
  00) through the product's own ingest, `ingest/from-dicom/from_dicom.py`, at the branch: **accepted**, "32 frames, 11823787 B htj2k, every one
  exact" (measured); 58 599 648 B stored, **4.96 : 1**. **Derived:** the series is about **0.69 GB coded** (one sample of 32 of 1 877).

So a real, lossless-sourced, CC BY 4.0 series of about 0.7 GB coded, "or close" in the brief's words, is usable through the product **today**,
while the page, `docs/FIXTURES.md` §Large series ("the largest public one found is about 1.4 GB coded, and the ingest refuses it") and the line
doc's *Waits for the owner* say no usable real series exists. It changes what LARGE-SERIES-RUN can run on (a real series at its first size) and
what the owner is asked. Found by rerunning the page's survey one group further; the index is the page's own.

Minors for the fix row to take while it is there:

* **m1** §1's table is captioned "What IDC holds at 1 GB or more as stored, CC BY 3.0 or 4.0" but leaves out MR (22 series, up to 1 367 MB), XC
  (12, up to 1 558 MB), SEG (2 558) and ANN (82); and of US's 91, the 4 outside the liver collection (`cmb_crc` 2 at 5 136 MB, `cptac_ucec`
  3 416 MB, `cmb_mel` 1 573 MB). Each either named with why it is out, or the caption narrowed.
* **m2** `docs/FIXTURES.md` §Large series: "the same arguments give the same bundle on any machine" is measured on one machine. The volume is
  float32 `exp` and a matrix product through numpy (pinned 2.4.6), whose rounding can differ by CPU and BLAS build (theory); say "on one
  machine, across job counts; across machines not checked", or make the claim true by construction.
* **m3** `docs/FIXTURES.md` names a queue row's path (`claude/work-ledger:docs/queue/LARGE-SERIES-FIXTURES/page.md`) against `CLAUDE.md`
  §Names; the evidence belongs under `docs/` by subject or the pointer to a commit link as `docs/design/delivery.md:180` does (there is
  precedent for both ways: the fix row picks one and says which).
* **m4** `--spread` of 1 or more makes a negative length (bytes: `Generator.bytes` raises) or sigma; no argument check. One `ap.error` line.
* **m5** "the DBT series `dbts_b1` is 2.1 MB a frame" (`docs/FIXTURES.md`) has no source beside it.

## Large decodable

**Measured** (`runs.log` beside this file): `gen_large_series.py --form htj2k --frames 1000 --size 2560x3328 --noise 0.5 --seed 31`, 4 jobs,
alone on the container: 2 214 287 728 B coded (2.21 MB a frame, as the page's `dbt1`), 2 214 323 207 B bundle, 457 s; then
`check.mjs --client ts --preset on-demand`: "3/1000 received, 3 exact … readbacks 0:0 500:0 999:0", "every frame complete, exact and drawn".
A decodable bundle past 2 GiB opens through the fixed check. 457 s for 2.2 GB agrees with the page's 156 s a GB (derived: 2.2 × 156 = 345 s,
this one 1.3 × slower, one run, not interleaved; a time of making a fixture, not the product's).

## Plain words for the owner

The new tool that makes large test series does what it says: the same seed gives the same series, the frames differ from one another, the
packer takes them, the viewer opens them and checks every frame, and the fix that lets the viewer check open a file over 2 GiB is right (the
old code fails on such a file, the new one reads it). One thing in the survey of real data is wrong: it says the only big public series is a
liver ultrasound our ingest refuses, but the same index holds a whole-body CT of 3.4 GB, freely licensed, in single images, which our ingest
takes as it is. On 32 of its images it came to about a fifth of its size, so the whole series would be about 0.7 GB as we store it: not
several GB, but a real series we can push through the whole product now. A short fix row corrects the page and the fixtures doc and
ingests that series whole; the run waits for it.
