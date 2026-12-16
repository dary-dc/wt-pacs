state: started
started: 2026-12-16 15:02 UTC
heartbeat: 2026-12-16 15:05 UTC
by: a9Et8TY9
outputs: (none yet)

## Plan

*Decided:* a merging review of PR 542 (`claude/demo-licences`, 52e5020a1) into `claude/release-v0`, merged when done
without waiting for the row before it (the row's "as ARM-IMAGE-REVIEW is"); no blocker, `--no-ff`, never forced.
*Check, simplest first:* (1) the diff against DEMO-LICENCES' and DEMO-LICENCES-FIX's briefs and CLAUDE.md;
(2) the licences read again independently (idc-index for the nine IDC sets, DataCite for the Zenodo record), and the
twelve set names against `scripts/demo-series.sh`; (3) the link target exists on the merged tree and the anchor
`#the-demos-series` matches the heading; (4) the client unit tests and gate `--brief` on the merged tree (steps the
container cannot run named); (5) merge, push, read CI's run on `claude/release-v0`. *Rules out:* a red CI run or a
wrong licence is a blocker for the fix loop; style alone is minor.

## Findings

Read: PR 542, `claude/demo-licences` 52e5020a1 (base 458c6c1c3) against `claude/release-v0` 214b2ce3a, the DEMO-LICENCES
and DEMO-LICENCES-FIX briefs and results, CLAUDE.md.

* **B1 (blocker).** `git merge --no-ff origin/claude/demo-licences` at 214b2ce3a conflicts in `client/viewer/index.html`:
  the bar's line (the release's bar now ends `#usage`, `#report`, `#sending` with the telemetry box; the branch's adds
  `#credit` to the older bar) and the `#ask` text, both changed on the release by PR 544 (TELEMETRY-V0-3, 4fd57d4a0).
  A conflict in code is a blocker (this queue file, §How these rows land). The tap-mode CSS rule auto-merged with
  `#credit` in it. The resolution looks mechanical, but the FIX's phone bar check was measured on the old bar, so it is
  owed again on the merged one. Fix loop: DEMO-LICENCES-FIX-2 and its review, appended.
* **m1 (minor, doc).** `docs/studies.md` §The demo's series: "the licence from its `collections_index`". In `idc-index`
  0.13.7 `collections_index` has no licence column (its columns read 12-16: collection_name, collection_id, cancer_types,
  tumor_locations, subjects, species, sources, supporting_data, program_id, status, updated, description); the licence is
  the series index's `license_short_name`. The value is right, the source named is not.
* **Licences, re-read (measured, 12-16 15:04 UTC).** `idc-index` 0.13.7, IDC v25, per SeriesInstanceUID from
  `lab/av1/data.json`: the five `dbts_*` sets `ea1141`, 10.7937/2bas-hr33; `uscine_crc1..3` `cmb_crc`, 10.7937/djg7-gz87;
  `ustrus_1` `prostate_mri_us_biopsy`, 10.7937/tcia.2020.a61ioc1a; each `CC BY 4.0`. DataCite for 10.5281/zenodo.20901197:
  "Creative Commons Attribution 4.0 International", `cc-by-4.0`, 29 creators, 2026, Zenodo, as the doc's citation has
  them. `citations_from_selection` APA for the three collections returns the doc's dataset citations and IDC's paper
  (a 429 from doi.org on one fetch); by collection it also returns Zenodo derivative datasets (microscopy, annotations)
  the demo does not use, correctly left out. The twelve set names match `scripts/demo-series.sh`'s default list.
* **Link.** The heading `### The demo's series` gives GitHub's anchor `#the-demos-series`, the one both pages use. The
  links point at `claude/release-v0` and must move to `main` with the release: said in the doc; whoever writes the
  release's summary should carry it (not a blocker).
* Not run: gate and client tests on the merged tree (no merged tree: B1); CI on a merge (not pushed).

## Resume

2026-12-16 15:05 UTC: Licences re-read: idc-index 0.13.7 (IDC v25) per series, 9 sets CC BY 4.0 with the doc's DOIs; DataCite: Zenodo 20901197 CC BY 4.0, 29 creators as the doc. Next: merge 52e5020a1 into claude/release-v0 214b2ce3a locally, gate --brief, push, read CI.
2026-12-16 15:02 UTC: claimed. Next: the brief.

## Result
