# LARGE-SERIES-FIND: public series larger than `dbts_b1`

Queue row LARGE-SERIES-FIND (`docs/queue-2026-11-30.md`), 2026-12-02 05:30-06:20 UTC, a cloud container. Metadata
only: IDC's index, S3 object listings, DICOM headers read from each object's first 256 KiB (pydicom 3.0.2,
`stop_before_pixels`), one zip's central directory and four AVI headers read by HTTP range. No pixel data kept.
Tools: `idc-index` 0.13.5 with `idc-index-data` 25.0.5 (IDC data release **v25**). Every number below is
**measured** (read from an index or a header) unless labelled **derived**.

Device makers are named by the letters `docs/FIXTURES.md` already uses: system **A** is `dbts_a*`'s, **B**
`dbts_b*`'s, **C** `dbts_c*`'s, matched on IDC's `Manufacturer` and `ManufacturerModelName` of those series.

## What earlier searches already found or dropped (not searched again)

From `docs/FIXTURES.md` §Provenance (rows NETPROBE and NATIVECINE, 2026-10-11; POCGAP, 2026-10-07), `lab/av1/data.json`
and `docs/queue/DATASET-HUB.md`:

* **Fixtures in use.** 15 `dbts_*` volumes of EA1141 (43-87 frames, up to 2560×3328), the largest `dbts_b1`: 50 ×
  3328×2560, 10 of 16 bits, **852 MB as DICOM** (IDC `series_size_MB` 851.99), 812.5 MiB decoded, **107 MB coded
  exact** (HTJ2K). `usb_cine`: the BUVFM demo's first 64 frames.
* **Dropped, licence:** TCIA Breast-Cancer-Screening-DBT (CC BY-NC 4.0); the UPMC DBT set on a public archive (no
  licence stated); a large coronary set on a model hub (no licence).
* **Dropped, content or source:** every breast ultrasound clip set found is a lossy video (BUVFM, CVA-Net's BUV);
  no breast ultrasound in DICOM cine exists at any host searched; ABUS only as challenge-only NRRD; IDC's multi-frame
  ultrasound is lossy-flagged (`b_mode_and_ceus_liver`, `cmb_crc`, `cmb_mel`); IDC's XA are single frames.
* Hosts already swept by NATIVECINE (not repeated): TCIA's API and catalogue, Zenodo, Figshare, Mendeley, OSF,
  Dataverse, Dryad, Hugging Face, Kaggle, grand-challenge, RSNA, AAPM, MIDRC, PhysioNet, Synapse, the toolkits'
  sample files.

New here: IDC's index queried **by size and frame count**, which no earlier row did (they queried by content), and
the BUVFM demo's full-length videos sized.

## The candidates

| rank | candidate | modality, scope | frames × matrix, bits | bytes as published | lossless source? | licence (verbatim, IDC's `license_short_name` or Zenodo's `license.id`) | what it lets us test |
| --: | --- | --- | --- | --- | --- | --- | --- |
| 1 | **EA1141 DBT volume, system B, the largest** (IDC series `…1620.1225.258984388516220480956876017918`) | breast DBT, in scope | **53 × 4096×3328**, 10 of 16 bits | **1 444 961 324 B**, one object, explicit VR LE | yes: Lossy `00`, `DERIVED\PRIMARY\TOMOSYNTHESIS\NONE` | `CC BY 4.0` | **1.70× `dbts_b1`'s bytes** (the largest DBT anywhere open); the window and the level preview on a 13.6 Mpixel frame, 6.6× a 1080p screen's pixels |
| 2 | **EA1141 DBT volume, system C, the most frames** (`…1620.1225.316054544396812902988856863826`) | breast DBT, in scope | **97 × 2971×2016**, 12 of 16 bits, plus a 20-frame derived volume in the same series | 1 162 009 014 + 239 597 572 B | yes: Lossy `00`, `ORIGINAL\PRIMARY\VOLUME\NONE` | `CC BY 4.0` | **1.94× `dbts_b1`'s frames** at a 12-bit depth; the window's behaviour on a long scroll; the second object is a two-volume series |
| 3 | **An EA1141 study of 8.45 GB** (study `…1620.1225.225101467502399017049058180079`, 39 series) | breast, in scope | 8 DBT volumes (716-873 MB each) + 16 projection images (102 MB each) + 15 mammograms (27 MB each), system B | **8 450 MB** in all; the 8 DBT volumes 6 406 MB | yes (system B's volumes as row 1) | `CC BY 4.0` | **a multi-gigabyte study** (Amendment 3), every series in scope; a study of several series, which the server does not serve today (`FIXTURES.md` §Several series of one study: proposed, not built) |
| 4 | BUVFM demo, full-length videos (Zenodo `20904906`, the newer version of `20901197`'s record, concept `20901196`) | breast ultrasound clips, in scope | up to **1 109 × 512×512**, MJPEG (colour not read), 30 or 68 frames/s as the AVI header states | 240 `.avi` entries under `videos_full/` (120 videos plus macOS `._` stubs), 956 217 474 B; the zip 1 438 851 131 B | **no**: MJPEG, `lossy-sourced` like `usb_cine` | `cc-by-4.0` | **the longest breast clips open**: 17× `usb_cine`'s 64 frames; frame count, not bytes (512² 8-bit) |
| 5 | IDC `b_mode_and_ceus_liver`, the largest series | liver ultrasound cine, a stand-in | 37 objects, the largest 574 × 649×1170, RGB (YBR_FULL), 8 bits, 9.5 frames/s (FrameTime 105.67 ms) | **6 631 326 768 B** in the series; the largest object 1 307 568 910 B | **no**: Lossy `01`, ratio 20.2 | `CC BY 4.0` | a multi-gigabyte cine *series* (many clips in one), off scope and lossy-sourced: bytes and frame count only |
| 6 | IDC `breast_cancer_screening_dbt`, the largest | breast DBT, in scope | **104 × 2457×1996**, 10 of 16 bits | 294 531 754 B, JPEG 2000 lossless | yes: Lossy `00` | `CC BY-NC 4.0` | the most DBT frames found; **non-commercial**, as POCGAP found, so not usable for the product without the owner's word |

Also read, not ranked: IDC `cmb_crc`'s largest US series (44 clips, 5.1 GB, the largest 271 × 600×800 RGB, Lossy `01`
ratio 100) and `cptac_ucec`'s (59 objects, 3.4 GB, 302 × 768×1024 RGB, Lossy `01` ratio 21) and `cmb_mel`'s (21
clips, 1.6 GB, 115 × 802×1054, Lossy `01` ratio 25.9): lossy and off scope, as NATIVECINE found for two of them.

**Scale of the set.** EA1141 in IDC v25: 500 patients, 1 976 studies, 14 343 series, 2 755 GB; 4 262 DBT volumes, of
which **200 are larger than `dbts_b1`** (852 MB) and 30 series over 1 000 MB; **47 studies over 4 096 MB**. System B's
volumes: median 608 MB, maximum 1 445 MB; system C's: median 15 MB (most are small slab series), maximum 1 402 MB;
system A's: median 314 MB, maximum 909 MB (82 × 2761×1663, 12 bits).

**Derived, not measured:** at `dbts_b1`'s exact ratio (852 MB DICOM to 107 MB HTJ2K, ×0.126) row 1 would code to
about **181 MB** exact, row 2's 97-frame object to about 146 MB (its 12 bits compress worse, so likely more), row 3's eight volumes to
about 0.8 GB. The ratio is one series' and the bits stored differ: a measurement decides it.

## The top three, with their fetch commands

Anonymous HTTPS from IDC's public bucket; checksums are not published per object, so record the SHA-256 on fetch
as `lab/av1/data.json` does. `idc-index` resolves the same objects (`IDCClient().download_from_selection(seriesInstanceUID=[...])`).

```bash
# 1: the largest DBT volume (1 444 961 324 B)
curl -fLo dbt_large_b.dcm https://idc-open-data.s3.amazonaws.com/8b19a915-d06e-4c1d-ab19-43072e96d149/8f235a2f-95b8-4f71-b202-983ad72e5bfa.dcm
# 2: the DBT volume with the most frames (1 162 009 014 B; the 20-frame derived object is 8bf3d27b-…dcm beside it)
curl -fLo dbt_long_c.dcm https://idc-open-data.s3.amazonaws.com/0265ea11-b8a0-40ae-928c-fa4c860ff793/5a39d534-5f14-4764-9fbc-678fb7e6c8c9.dcm
# 3: the 8.45 GB study, every series (39 series, about 8.5 GB on disk)
python3 -m venv v && v/bin/pip install idc-index==0.13.5 idc-index-data==25.0.5
v/bin/python -I -c "from idc_index import IDCClient; IDCClient().download_from_selection(studyInstanceUID='1.3.6.1.4.1.14519.5.2.1.1620.1225.225101467502399017049058180079', downloadDir='study_b', dirTemplate='%SeriesInstanceUID')"
# then each series: python3 ingest/from-dicom/from_dicom.py ingest/.build <series dir or .dcm> <out>.sbnd
```

`from_dicom.py` takes all three as they are: explicit VR little endian, native pixels, MONOCHROME2, 16 bits allocated
(`docs/FIXTURES.md` §From DICOM). Row 3 is 39 bundles, one per series, until the server serves a study.

## Limits

* IDC's index gives bytes and instances, not frames: frames were read from the headers of the 13 objects named
  here only. "The most frames" is among the largest series by bytes; a smaller-matrix volume with more frames could
  exist among the 4 262 unread (BCS-DBT's 104 frames at 2457×1996 shows the range).
* Licences are IDC's `license_short_name` field and Zenodo's `license.id`, not re-read from each collection's page;
  EA1141's DOI is `10.7937/2bas-hr33`, BCS-DBT's `10.7937/e4wt-cd02`.
* The breast ultrasound search was a check for records newer than NATIVECINE's (2026-10-11) on Zenodo (phrase
  queries) and Hugging Face (`breast ultrasound`, by last modified): nothing new but stills sets and BUVFM's newer
  version. Not re-swept: the other hosts NATIVECINE listed.
