state: done
started: 2026-12-16 15:02 UTC
heartbeat: 2026-12-16 15:06 UTC
by: a9Et8TY9
outputs: no branch; PR 542 not merged (B1); DEMO-LICENCES-FIX-2 and its review appended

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

Done with one blocker; PR 542 not merged. Findings in this file, §Findings.
B1: PR 542 (claude/demo-licences 52e5020a1) conflicts with claude/release-v0 214b2ce3a in client/viewer/index.html (the bar and the #ask text, changed there by PR 544); a code conflict is a blocker by the queue file's rule, and the phone bar check must be redone on the merged bar.
m1: docs/studies.md names collections_index as the licence's source; in idc-index 0.13.7 it is the series index's license_short_name.
Measured 12-16: idc-index 0.13.7 (IDC v25) per series: all nine IDC sets CC BY 4.0 with the doc's DOIs; DataCite: Zenodo 10.5281/zenodo.20901197 CC BY 4.0, 29 creators as cited. The twelve sets match scripts/demo-series.sh. The anchor #the-demos-series matches the heading.
Fixtures and limits: licences read from IDC v25 and DataCite today, not from the archive pages; no gate or CI on a merged tree (none exists until B1 is fixed).
Fix loop appended: DEMO-LICENCES-FIX-2 (merge the release's tip into the branch, keep its bar, add the credit link, redo the bar check, fix m1) and DEMO-LICENCES-FIX-2-REVIEW (merges, out of order for the day's deploy).
In plain words: every demo image may be shown publicly as long as it is credited, and the credits the branch writes are right; but the release changed the viewer's bottom bar since the branch began, so the two cannot be joined without hand-editing the page, and the queue's rule sends that edit back to a fix row before it merges.
