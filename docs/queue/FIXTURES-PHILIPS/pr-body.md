FIXTURES-PHILIPS (queue 2026-11-30): two public repositories of DICOM test images added as **conformance fixtures for
the ingest**, not for speed or size. Brain MR at 64 to 256 pixels a side is outside the product's scope and enters no
codec, time or delivery verdict.

## What it adds

* `lab/ingest-conformance/fetch.sh`: fetches `neurolabusc/dcm_qa_philips` at `1a851fb2e9cf`, `neurolabusc/dcm_qa_enh` at
  `5b42d0a96c05` (both BSD 2-clause) and `rordenlab/dcm2niix` at `f6d7a0018d9d` (tag v1.0.20250506, BSD-style), each at
  its commit (git's hash is the pin), and builds dcm2niix. Nothing fetched is committed (`data/` is ignored).
* `lab/ingest-conformance/check.py`: each set through `from_dicom.py` and, on the frames it read, both ingests at
  `--jobs` 1, 2, 4 (`same.py`); then against a second reader written here (explicit VR little endian parsed from the
  file's bytes, files ordered by their own InstanceNumber: every frame's samples, rescale and window) and against
  dcm2niix (every slice it writes found among the ingest's frames, its scaling among the ingest's rescales); and no
  patient, study or site value of the files in the bundle, its metadata or the check's output.
* `docs/FIXTURES.md` §Conformance sets: the nine sets, the check, the results; a row in §The sets; the opening line
  names the section. `docs/lines/metadata.md`: the entry.

`dcm_qa_enh` was fetched because it adds what the first lacks (read from its headers): one object whose frames carry
two different rescales (`enh_t1`, `enh_fmap`).

## Results (measured 2026-12-03, one 4-vCPU container, 2 min 13 s for the nine sets)

* Eight sets ingested, every frame exact; six bundles byte-identical per set; 0 of 5 351 frames differ from the second
  reader in samples, window or rescale; every dcm2niix slice is an ingest frame; 0 identifying values carried.
* `enh_xa10` (one series over four multi-frame objects) refused by name, *a multi-frame object in a folder of single
  frames*. Not fixed: a design question, not a small fix.
* Mutants, each in `ingest/from-dicom/dicom_series.py`, each reverted, each failed the check: the per-frame group
  ignored; samples shifted one bit; a StudyDate copied into the metadata; files in name order instead of InstanceNumber.
* Found, nothing changed (outside the product's scope): a two-dimensional series (60 positions x 34 diffusion images)
  scrolls 34 images of one slice before moving; a derived isotropic image marked ORIGINAL is served in place (dcm2niix
  leaves it out of its main volume); the parser's stand-in carries no window or rescale, so only `from_dicom.py`'s
  metadata is checked against the second reader.

## Fixtures and limits

Nine MR series, 27 to 2 040 frames, 64 to 256 pixels a side, all explicit VR little endian, uncompressed, 12 or 16 bits:
no compressed transfer syntax, no colour, no ultrasound or DBT among them. HTJ2K only (`--codec htj2k`); AV1 not run.
The second reader reads explicit VR little endian only. Set names are the sources' folder names; two hold a city that
is also an institution value of the files (the check ignores the set's own name; the review should judge that).

## Gate

`scripts/gate.sh --quick` on f09a13685 (contains the `claude/eval-release` tip bd36b2be1): GATE OK in 809 s. Skipped by name: the decoders' rebuild and the three absence checks (`--quick`); the native painter and window checks (no Mesa lavapipe); the stacks end to end (their sets not fetched); the viewer's cross-codec arm and Firefox (no GL display); the web host's check (no nginx).

## Review

FIXTURES-PHILIPS-REVIEW: the sets fetched again from the pin, three frames a set compared by hand with the file's
bytes, the per-frame windows mutated and the check seen to fail, no identifier in any output. Merges into
`claude/eval-release` by §Standing rules, never into `main`; if RELEASE-REVIEW has claimed (Amendment 8), the verdict is
written and the merge waits for PR 450.
