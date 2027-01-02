# LARGE-SERIES-FIXTURES: series of several GB to test with

Row LARGE-SERIES-FIXTURES of `docs/queue-large-series-2027-01-02.md`, 2027-01-02, one session. Code at `claude/release-v0` `c03da8432a`.
Labels: **measured** (run here, named fixture), **derived** (arithmetic on measured or quoted figures), **theory** (predicted, not run), **quoted**.

## 1. Real data first

**Question:** is there a public series of 1 GB or more *coded* (as the product stores and sends it, lossless HTJ2K), or close, under a licence we can use?

**What was searched, 2027-01-02:**

* The NCI Imaging Data Commons index, every series it holds, by SQL on `idc-index` 0.14.0 with `idc-index-data` 26.0.0 (1 116 808 series): grouped by
  modality and `license_short_name`, every group with a series of 1 000 MB or more as stored; then the largest US and MG series, their transfer syntax,
  photometric interpretation and object count. The queries are in the Appendix.
* Web search, two queries: "public DICOM dataset large multi-frame series ultrasound cine download licence CC BY gigabytes" and "digital breast
  tomosynthesis public dataset CC BY 4.0 DICOM". They returned the same liver ultrasound collection (TCIA, CC BY 4.0), MIMIC-IV-Echo (credentialed
  access), a gastric ultrasound set published as MP4, the Duke DBT set (TCIA's Breast-Cancer-Screening-DBT, CC BY-NC 4.0, already in
  `docs/FIXTURES.md` §Provenance) and a 558-patient DBT set behind a registration whose licence the results did not state. None is new or larger.

**What IDC holds at 1 GB or more as stored, CC BY 3.0 or 4.0 (measured, the index's `series_size_MB`; corrected 2027-01-02 by
LARGE-SERIES-FIXTURES-FIX, which added the CT series outside the projection data and the modalities first left out, from its `m1.py`):**

| modality | series ≥ 1 GB | ≥ 4 GB | largest | what it is |
| --- | --- | --- | --- | --- |
| US | 91 | 18 | 6 631 MB | 87 of them `b_mode_and_ceus_liver`: every series 4 to 55 multi-frame objects, RGB or YBR_FULL, Explicit VR Little Endian (uncompressed); the other 4 are 21 to 59 multi-frame objects, RGB or YBR_FULL among them (`cmb_crc` 2 at 5 136 MB, `cptac_ucec` 3 416 MB, `cmb_mel` 1 573 MB): refused by the same two rules |
| MG | 29 | 0 | 1 445 MB | EA1141 tomosynthesis, one or two objects, uncompressed; the lab already holds this collection's volumes (`dbts_*`) |
| CT | 399 | 63 | 9 120 MB | 351 `ldct_and_projection_data`: raw detector projections, not images a reader scrolls. The other 48 are MONOCHROME2, uncompressed, single-frame but for two multi-frame twins of the Visible Human series; the largest, `nlm_visible_human_project`, 1 877 objects and 3 437 MB, is ingested whole below; the rest are 1.0 to 1.6 GB stored |
| SM | 12 716 | 1 073 | 150 143 MB | slide microscopy: tiled pyramids of one picture, not a series of frames; not the product's shape |
| MR | 22 | 0 | 1 367 MB | `ispy2`, `tcga_brca`, `cptac_ccrcc`, `ea1141`, 200 to 2 000 objects: under 1.4 GB stored, so well under 1 GB coded at a ratio like the CT's below (derived) |
| XC | 12 | 0 | 1 558 MB | `nlm_visible_human_project`'s cryosection photographs, up to 1 878 objects; under the CT below in size |
| SEG | 2 558 | 0 | 2 285 MB | segmentations of slide microscopy (TCGA collections), at most 5 objects: masks, not a series a reader scrolls |
| ANN | 82 | 0 | 1 656 MB | annotations of slide microscopy, one object each: not images |

Every one is stored uncompressed, so its coded size is smaller by the lossless ratio. **Measured** on one object of the largest US series
(`1.3.6.1.4.1.14519.5.2.1.1188.2803.168820641347849389019394883204`, object of 100 234 204 B, 44 frames of 1170×649, 3 × 8 bits, YBR_FULL read as RGB by
pydicom, `LossyImageCompression` 01): 22 frames coded with the product's HTJ2K settings (OpenJPH 0.31.0, reversible, 5 decompositions, 64² blocks, RPCL)
give **4.57 : 1**. **Derived:** the 6 631 MB series is about 1.45 GB coded, and 14 of the collection's series pass 1 GB coded at that ratio
(one object sampled of 37; the ratio of the others is not measured).

**The largest real series the ingest takes (measured, 2027-01-02, LARGE-SERIES-FIXTURES-FIX):** `nlm_visible_human_project`'s whole-body CT,
"Whole-body CT stitched from 3 series, 0.527344 mm, single-frame" (quoted, `SeriesDescription`), series
`1.2.826.0.1.3680043.8.498.10164859018672801577886717887326215870`: 1 877 objects of 984×929, 16 bits stored, signed, MONOCHROME2, Explicit VR
Little Endian, `LossyImageCompression` 00, `ImageType` `DERIVED\SECONDARY\AXIAL`; 3 437 284 480 B stored, fetched whole from IDC's bucket in 17 s.
`ingest/from-dicom/from_dicom.py --jobs 4` at `dad878767f`, whole, twice: "vhp: 1877 frames, 712989532 B htj2k, every one exact" (quoted, its
line); 26.3 and 27.9 s; the largest process 5 100 MB resident, the host's used memory at most 8 862 MB above its start; the two bundles
byte-identical, 713 055 738 B. So **0.713 GB coded** (3.43 GB decoded; 4.82 : 1 against the stored bytes). The viewer check on demand
(`client/viewer/check.mjs --series vhp.sbnd --decoder htj2k --preset on-demand`, headless Chromium, SwiftShader, the TypeScript client): "3/1877
received, 3 exact … viewer check: every frame complete, exact and drawn" (quoted). Raw: `../LARGE-SERIES-FIXTURES-FIX/ingest.log`,
`viewer-check.log`. **Licence:** the index says CC BY 4.0; the collection's own page says "As of 2019, a license is no longer required to access the
VHP datasets. Courtesy of the U.S. National Library of Medicine." and that "the VHP provides a public-domain library of cross-sectional
cryosection, CT, and MRI images" (quoted, `portal.imaging.datacommons.cancer.gov/collections/nlm_visible_human_project`, read 2027-01-02,
`licence.txt`); this series is the collection's analysis result VHP-WholeBody-Volumes (doi 10.5281/zenodo.24544425, named on that page), whose
own record's licence was not read (the record answered 429). Its limits: a cadaver CT of one body, not a tomosynthesis or an ultrasound series;
0.7 GB, under the target's several GB; one frame shape.

**Verdict (scope: IDC at `idc-index-data` 26.0.0 and the two searches):** a real, lossless-sourced series the product ingests today exists at
**0.71 GB coded** (measured), the whole-body CT above: the real series for the run's first size. Larger real series exist but the ingest
refuses them: the liver ultrasound collection's largest, about **1.4 GB coded** (derived), CC BY 4.0, captured from a scanner's screen and
flagged lossy-sourced (`docs/FIXTURES.md` §AV1 data, `us_liver`), refused twice by the ingest's own rules (`docs/FIXTURES.md` §From DICOM,
*Refused*): a series of several multi-frame objects ("a multi-frame object in a folder"), and YBR_FULL on 48 of the 87 series; each object alone
is accepted only if RGB. That is a break for the map, not a fixture question: see §5. Nothing near 4 or 10 GB coded was found.

## 2. Synthetic forms, compared before one was built

Theory unless marked. "Fooled" means a cache, a digest or a compressor treats two frames as one, or shrinks what a real series would not.

| form | what it can show | what it cannot | time and disk to make | frames sharing bytes |
| --- | --- | --- | --- | --- |
| **sizes only**: seeded random bytes of the right lengths in a valid bundle | the index and the list at any frame count; disk, page cache and reads; messages; the transport's fill; the device's store filling | decode, decoded memory, paint; the viewer shows an error per frame; no `digests` (frames arrive unchecked) | disk-bound; **measured** 10 GB in 34 s here, 2× the coded size on disk at the peak (loose frames, then the bundle) | none: every frame random, nothing compresses |
| **decodable**: generated pictures coded as real HTJ2K codestreams | all of the above, plus decode time, decoded memory, the memory window, paint, digests checked by the client | how a *real* picture codes, decodes and looks; the order and motion of a real series | encode-bound; **measured** about 1 GB in 150 s with 4 processes here; 2× disk at the peak | none if each frame's content is its own (seeded noise per frame): **measured** 450 distinct codestreams and 450 distinct digests of 450 |
| **a real public series repeated or varied** | as decodable, with a real picture's coding ratio | more than the one series' content; repeated verbatim it **fools** a cache keyed by content, the digest (same digest, same bytes) and any compressor or deduplicating store; varied, it must be re-coded, so it costs what decodable costs plus the fetch | fetch (**measured** 100 MB in 2.1 s from IDC's bucket here) + re-code; its licence's attribution travels with it; today's ingest takes a 0.71 GB CT and refuses the larger ultrasound (§1) | verbatim: all repeats share; varied: none |
| **generated on the fly by the server** | any size at no disk cost; the messages and the transport | the disk, the page cache and the reads, which are what the server's part of the map asks; it is a second path in the server that the product would carry or the lab would fork | none | as its generator chooses |

**Chosen:** sizes only *and* decodable, as one generator's two forms. Sizes only reaches 10 GB in seconds for every question that never decodes;
decodable is needed for decode, memory and paint, and it passes through the product's own ingest core, so its frames are checked exactly as a real
series' are. Repeated real data is left out (it fools or it costs as much as decodable, and the real series the ingest takes is 0.71 GB, under every size but the first); on the fly is
ruled out by "the real thing" rule (the product's server must serve from its disk).

## 3. What was built

`lab/scripts/gen_large_series.py` on `claude/large-series-fixtures`, documented in `docs/FIXTURES.md` §Large series. Arguments: `--seed`,
`--frames`, `--form bytes|htj2k`, `--frame-bytes` and `--spread` (bytes: length within ±spread), `--size WxH`, `--channels`, `--bits`, `--noise`
and `--spread` (htj2k: the noise's sigma within ±spread a frame, which spreads the coded sizes). The decodable form is a series object handed to
`ingest/coded-frames/ingest.py`'s `coded()` and `metadata()`: OpenJPH 0.31.0 at the product's settings, every frame decoded back in-process and
matched to its samples, `digests` and `sourceFingerprint` as the ingest writes them; frames coded in batches of 4 × jobs, so memory does not grow with
the series. Both forms are packed by `pack-series`. No generated byte is committed.

**Deterministic (measured):** the same arguments with 1 and 3 processes gave byte-identical bundles; another seed gave another bundle; the bytes form
twice gave identical bundles (10 frames each, 640×480 and 5 000 B).

## 4. Checked in a cloud container

**The container (measured):** 4 CPUs, 16 087 MB of memory, 58 108 MB of disk free at the start (the session's allowance, not the volume's size).
**Largest series it holds (derived):** the generator needs twice the coded size at its peak, so about 29 GB coded with the disk empty; measured: `dbt10` (9.85 GB coded) with 16 GB of other series on the disk, free space
at its lowest 23 935 MB. Times are one run each on this container, some beside other work (named), and are not the product's: quoted only as what making
a fixture costs here.

| series | form, shape | frames | coded | make | max RSS, one process | packer | server + every frame byte-checked | viewer opens it, digests verify |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `dbt1` | htj2k, 2560×3328 grey, 10 bits, noise 0.5 ± 20 %, seed 1 | 450 | 997 514 130 B (1.96–2.37 MB a frame) | 156 s, alone | 422 MB | accepted; `pacs-verify` layout passes | `cold_fill`: 450 of 450 identical | on demand: 3 of 3 asked frames exact (first, middle, last) |
| `us1` | htj2k, 1024×768 RGB, 8 bits, noise 2 ± 50 %, seed 2 | 920 | 982 753 921 B | 146 s, alone | 178 MB | accepted; layout passes | `cold_fill`: 920 of 920 identical | on demand: 3 exact |
| `bytes10` | bytes, 2 222 222 B ± 20 %, seed 3 | 4 500 | 9 984 453 630 B | 34 s, beside the above's checks | 51 MB | accepted; layout passes | the server opens it; `cold_fill` killed for memory at 12.9 GB (it holds the whole fill) | not decodable, by design |
| `dbt4` | htj2k, as `dbt1`, seed 4 | 1 800 | 3 785 776 435 B | 684 s, beside the 1 GB checks | 418 MB | accepted; layout passes | not run (`cold_fill` would hold about 7.6 GB) | on demand: 3 exact, after the fix below |
| `dbt10` | htj2k, as `dbt1`, seed 5 | 4 500 | 9 854 444 711 B | 1 685 s, beside the gate and the viewer checks | 420 MB | accepted; layout passes | not run (`cold_fill` would hold about 19 GB) | on demand: 3 exact; 4 500 distinct digests |

The viewer check is `client/viewer/check.mjs --series X --decoder htj2k --preset on-demand` (headless Chromium, SwiftShader, the TypeScript client):
it opens the page, asks the first, middle and last frames, checks each against its digest and reads it back. Under the default fill the check
passes only while the whole series fits the page's memory window (256 MiB decoded, `client/view/controller.js` `memoryWindow`): **measured**
16 frames of 2560×3328 fail (15 held), 14 pass; 40 of 1280×1664 pass. That is the check reading back from the window, not the product losing a frame.
`pacs-verify` checks the file's layout only; a version-1 bundle carries no hash of its bytes (its README).
Every decodable frame was also decoded back in-process by the ingest core and matched to its samples before it was written.

**The gate** (`scripts/gate.sh --brief`, at `e1f0ebfa00`): it stops at the link check on three links that fail on `claude/release-v0` too
(`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`), after the comment budget and the line-doc size passed; the steps past it did not run here.
The viewer's gate step, `client/viewer/run_check.sh`, was run by hand on the branch: no failure (`viewer-run-check.log`). CI runs on draft PR 1120.

## 5. What this row found

1. **The ingest refuses the largest real series** (§1): several multi-frame objects in one series, and YBR_FULL. Structural: a line for the plan.
2. **The viewer check could not open a bundle over 2 GiB**: it read the whole file to get the metadata (`ERR_FS_FILE_TOO_LARGE` on `dbt4`).
   Fixed on this branch (`e1f0ebfa00`: the header and metadata read alone); measured failing before, passing after, on `dbt4`; reviewed by the
   fixtures review.
3. **No whole-series check of a series past the memory window:** the viewer check reads back from the window (§4) and `cold_fill` holds the fill in
   memory (about twice the series: 1.97 GB for `dbt1`). The run row's rig needs a check that streams; a line for LARGE-SERIES-RUN.
4. **The product's ingest holds the whole series in memory twice over** (*theory*, read, not run at size): `dicom_series.series` keeps every decoded
   frame (`ingest/from-dicom/dicom_series.py:92`), and `ingest.coded()` returns every coded frame before any is written
   (`ingest/coded-frames/ingest.py:234`, `ingest/from-dicom/from_dicom.py:35`). Predicted: a DBT-like series of 4 GB coded, about 31 GB decoded
   at this content's ratio, cannot be ingested in this 16 GB container. The generator codes in batches through the same core and stays near
   420 MB. A line for the plan (the map's ingest item); the run should measure it on a DICOM source.
5. **The digests are a second, serial pass over every frame** (`ingest.metadata`): it regenerates or rereads each frame after coding. Not a break;
   its share of the ingest's time at several GB is for the map.

## Result, in plain words

There is no public series near the product's target. The biggest one our ingest takes is a whole-body CT of 3.4 GB as stored, free to use:
we fetched it, ingested it whole in under half a minute, and it came to 0.71 GB as we store it, with every frame checked exact and the viewer
opening it; it is the real series for the first size of the run. A bigger one, a liver ultrasound of about 1.4 GB once coded (worked out from one of
its 37 parts), is refused by our ingest, because it is split into several multi-frame files and partly stored in a colour form we do not take.
So, past 0.7 GB, we make our own. The new tool makes a
series of any size from a seed: either plain bytes of the right sizes, which is quick (10 GB in about half a minute) and good for anything that
never decodes, or real HTJ2K pictures made by our own ingest code, which is slower (about 1 GB every two and a half minutes here) but can be
decoded, checked and drawn. In this cloud container we made and checked series of 1, 4 and 10 GB: the packer took all of them, the server sent
every frame of the 1 GB ones intact, and the viewer opened every decodable one with its frames exact. Along the way we fixed the viewer check,
which could not open anything over 2 GiB, and found that two of our own checking tools and the product's ingest hold a whole series in memory,
which a series of several GB will not fit; those go to the run and the plan. The pictures are smooth blobs and noise: they tell us about sizes,
memory and time, not about how real images compress or look.

## Appendix: the IDC queries

```sql
select Modality, license_short_name lic, count(*) n, round(max(series_size_MB)) max_mb,
  sum(case when series_size_MB>=1000 then 1 else 0 end) ge1g, sum(case when series_size_MB>=4000 then 1 else 0 end) ge4g
  from index group by 1,2 having max(series_size_MB)>=1000 order by ge1g desc;
select collection_id, Modality, transfer_syntax_name, PhotometricInterpretation, instanceCount, series_size_MB, SeriesInstanceUID
  from index where license_short_name='CC BY 4.0' and Modality in ('US','MG') and series_size_MB>=1000 order by series_size_MB desc limit 8;
select PhotometricInterpretation, count(*), sum(case when series_size_MB>=4570 then 1 else 0 end), max(instanceCount), min(instanceCount)
  from index where collection_id='b_mode_and_ceus_liver' and series_size_MB>=1000 group by 1;
```

Raw logs of this row: `gate.log` and `viewer-run-check.log` beside this page; the generator's own lines are quoted in §4.
