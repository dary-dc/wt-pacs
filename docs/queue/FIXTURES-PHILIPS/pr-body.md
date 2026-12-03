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

### Review (FIXTURES-PHILIPS-REVIEW, 2026-12-03, a session that did not write it)

**Verdict: no blocker.** Not merged: RELEASE-REVIEW has claimed and PR 450 is not merged (Amendment 8), so the merge into
`claude/eval-release` waits for PR 450 and is the coordinator's; never `main`. This PR was still unopened at the review
(the review's session was refused it too); the review ran on `claude/fixtures-philips` f09a13685, which contains the
`claude/eval-release` tip bd36b2be1 (0 commits behind), so the merged tree is the branch itself. Raw rows, the hand
script and the mutants: `docs/queue/FIXTURES-PHILIPS-REVIEW/` on `claude/work-ledger`.

1. **The pins** (measured). `fetch.sh` run afresh: each of the three repositories' HEAD equals its pin, its tracked
   tree clean; both image repositories carry a BSD 2-clause `LICENSE`, dcm2niix its `license.txt`; dcm2niix reports
   v1.0.20250505 as the script expects.
2. **The check reproduced** (measured, one 4-vCPU container, 1 min 40 s for the nine sets): exactly the author's rows.
   Eight sets ingested, 0 of 5 351 frames differ from the second reader in samples, window or rescale; six bundles
   byte-identical per set; every dcm2niix slice found among the ingest's frames (`Bangalore_2008` 1 980/1 980 and
   2 040/2 040, `Rosetta_2013` 1 650/1 650 and 1 700/1 700, `Vanderbilt_2018` 640/640 and 680/680, the rest whole);
   0 identifying values carried; `enh_xa10` refused by name.
3. **Three frames a set by hand** (measured, `hand.py`): the first, middle and last frame of each of the eight sets,
   the bundle's own HTJ2K codestream (read from its frame table) decoded in-process, against samples cut from the file's
   bytes at the pixel data tag (not through `check.py`'s reader nor `dicom_series`), the file chosen by its own
   InstanceNumber (pydicom only for that and the header values): **24 of 24 bit-exact**, and each frame's rescale and
   window in the metadata equal to the file's, including `enh_t1`'s and `enh_fmap`'s second rescale (frames 32 and 63:
   1.534554/-3142 and 0.2442/-500) and the per-image windows of the classic sets.
4. **The per-frame windows mutated** (measured; each change alone in `dicom_series.py`, reverted; sets
   `Magdeburg_2014`, `Rosetta_2013`, `enh_t1`): every classic file given the first file's window, the `perFrame` list
   shifted by one, the centre rounded to an even number, the per-frame VOI group ignored for the shared one: **each
   fails the check** (frames differing in display: 25; 25/1 685/33; 19/835/17; 1 700/64).
5. **No identifier in any output** (measured): an independent scan of every patient, institution, station, operator,
   date, time, age, sex, weight and UID value of the files (4 911 values) against the eight metadata files and this
   review's committed rows: no hit but the set name `Magdeburg_2014`, whose city is also the files' InstitutionAddress.
   It is the source's own folder name in a public repository, not a person, product or host: acceptable, as the PR
   body asked the review to judge. The vendor names in the fetch paths are the public sources' paths, likewise.
6. **The comment budget**: ok on both new files.
7. **Gate**: `scripts/gate.sh --quick --no-browser` on f09a13685 (the merged tree): GATE OK in 501 s. Skipped by name: every
   browser step (`--no-browser`; the author's quick gate ran them, GATE OK in 809 s); the decoders' rebuild and the absence
   checks (`--quick`); the native painter and window checks (no Mesa lavapipe); the stacks end to end (sets not fetched);
   the web host's check (no nginx).

Non-blockers:

* **N1. A refusal passes the check.** A set refused is printed but not counted: with `display()` made to refuse any
  folder of several files, `Magdeburg_2014` (exact today) is refused and `check.py` exits 0 (`mutants.txt`, R1). A
  regression that turns a good set into a refusal goes unseen by the exit code. A small fix: name the expected refusals
  (`enh_xa10` alone) and fail on any other refusal, or on `enh_xa10` ingesting.
* **N2. The build order in the Resume and §Conformance sets.** `cargo build -p from-parser` before `ingest/tools.sh`
  fails (its build script needs tools.sh's OpenJPH), and `tools.sh` needs `meson`, which `ingest/requirements.txt` does
  not install. §Conformance sets' "cargo build ... first" should read `ingest/tools.sh && cargo build ...`.
* **N3. The identifier list of `check.py`** leaves out PatientAge, PatientSex, PatientWeight and times (TM); none is
  carried today (item 5 scanned them), but a regression copying one would pass.

