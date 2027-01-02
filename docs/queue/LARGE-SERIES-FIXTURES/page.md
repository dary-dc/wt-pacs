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

**What IDC holds at 1 GB or more as stored, CC BY 3.0 or 4.0 (measured, the index's `series_size_MB`):**

| modality | series ≥ 1 GB | ≥ 4 GB | largest | what it is |
| --- | --- | --- | --- | --- |
| US | 91 | 18 | 6 631 MB | 87 of them `b_mode_and_ceus_liver`: every series 4 to 55 multi-frame objects, RGB or YBR_FULL, Explicit VR Little Endian (uncompressed) |
| MG | 29 | 0 | 1 445 MB | EA1141 tomosynthesis, one or two objects, uncompressed; the lab already holds this collection's volumes (`dbts_*`) |
| CT | 399 | 63 | 9 120 MB | 351 of them `ldct_and_projection_data`: raw detector projections, not images a reader scrolls |
| SM | 12 716 | 1 073 | 150 143 MB | slide microscopy: tiled pyramids of one picture, not a series of frames; not the product's shape |

Every one is stored uncompressed, so its coded size is smaller by the lossless ratio. **Measured** on one object of the largest US series
(`1.3.6.1.4.1.14519.5.2.1.1188.2803.168820641347849389019394883204`, object of 100 234 204 B, 44 frames of 1170×649, 3 × 8 bits, YBR_FULL read as RGB by
pydicom, `LossyImageCompression` 01): 22 frames coded with the product's HTJ2K settings (OpenJPH 0.31.0, reversible, 5 decompositions, 64² blocks, RPCL)
give **4.57 : 1**. **Derived:** the 6 631 MB series is about 1.45 GB coded, and 14 of the collection's series pass 1 GB coded at that ratio
(one object sampled of 37; the ratio of the others is not measured).

**Verdict (scope: IDC at `idc-index-data` 26.0.0 and the two searches):** a real public series of about **1.4 GB coded** exists under CC BY 4.0:
the liver ultrasound collection's largest, captured from a scanner's screen and flagged lossy-sourced (`docs/FIXTURES.md` §AV1 data, `us_liver`).
Nothing near 4 or 10 GB coded was found. **The product's ingest refuses it today**, twice by its own rules (`docs/FIXTURES.md` §From DICOM, *Refused*):
a series of several multi-frame objects ("a multi-frame object in a folder"), and YBR_FULL on 48 of the 87 series. Each object alone is accepted only if RGB.
That is a break for the map, not a fixture question: see §5.

## 2. Synthetic forms, compared before one was built

Theory unless marked. "Fooled" means a cache, a digest or a compressor treats two frames as one, or shrinks what a real series would not.

| form | what it can show | what it cannot | time and disk to make | frames sharing bytes |
| --- | --- | --- | --- | --- |
| **sizes only**: seeded random bytes of the right lengths in a valid bundle | the index and the list at any frame count; disk, page cache and reads; messages; the transport's fill; the device's store filling | decode, decoded memory, paint; the viewer shows an error per frame; no `digests` (frames arrive unchecked) | disk-bound; **measured** 10 GB in 34 s here, 2× the coded size on disk at the peak (loose frames, then the bundle) | none: every frame random, nothing compresses |
| **decodable**: generated pictures coded as real HTJ2K codestreams | all of the above, plus decode time, decoded memory, the memory window, paint, digests checked by the client | how a *real* picture codes, decodes and looks; the order and motion of a real series | encode-bound; **measured** about 1 GB in 150 s with 4 processes here; 2× disk at the peak | none if each frame's content is its own (seeded noise per frame): **measured** 450 distinct codestreams and 450 distinct digests of 450 |
| **a real public series repeated or varied** | as decodable, with a real picture's coding ratio | more than the one series' content; repeated verbatim it **fools** a cache keyed by content, the digest (same digest, same bytes) and any compressor or deduplicating store; varied, it must be re-coded, so it costs what decodable costs plus the fetch | fetch (**measured** 100 MB in 2.1 s from IDC's bucket here) + re-code; its licence's attribution travels with it; today's ingest refuses the one big candidate (§1) | verbatim: all repeats share; varied: none |
| **generated on the fly by the server** | any size at no disk cost; the messages and the transport | the disk, the page cache and the reads, which are what the server's part of the map asks; it is a second path in the server that the product would carry or the lab would fork | none | as its generator chooses |

**Chosen:** sizes only *and* decodable, as one generator's two forms. Sizes only reaches 10 GB in seconds for every question that never decodes;
decodable is needed for decode, memory and paint, and it passes through the product's own ingest core, so its frames are checked exactly as a real
series' are. Repeated real data is left out (it fools or it costs as much as decodable, and the candidate is refused by the ingest); on the fly is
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
