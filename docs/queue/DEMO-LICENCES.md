state: done
started: 2026-12-16 03:37 UTC
heartbeat: 2026-12-16 03:40 UTC
by: 7xG12kd6
outputs: claude/demo-licences 401fa782a; draft PR 542 into claude/release-v0

## Resume

2026-12-16 03:40 UTC: 2026-12-16 03:40 UTC: 6ec40dd50 pushed (docs/studies.md §The demo's series; list.html credit line). Next: gate, draft PR into claude/release-v0, line doc, done.
2026-12-16 03:37 UTC: 2026-12-16 03:37 UTC: claimed (WORKER-PROMPT-FIX was taken by w1Rmp3zd first). Branch claude/demo-licences from claude/release-v0 458c6c1c3. Sets: lab/av1/data.json (9 IDC ea1141/cmb_crc/prostate_mri_us_biopsy, 3 Zenodo BUVFM). Next: idc-index licences, Zenodo record, deploy series, docs/studies.md.
2026-12-16 03:37 UTC: claimed. Next: the brief.

## Result

Done: claude/demo-licences 401fa782a, draft PR 542 into claude/release-v0, not merged. Review: DEMO-LICENCES-REVIEW.
docs/studies.md §The demo's series: the twelve sets of scripts/demo-series.sh, collection, licence, citation, what we changed.
Measured (read 12-16): 9 IDC sets (ea1141, cmb_crc, prostate_mri_us_biopsy) via idc-index 0.13.7, IDC v25: CC BY 4.0 each, APA citation quoted.
3 sets (usb_cine, usb_cine_rgb, usb_cine_long) are Zenodo 10.5281/zenodo.20901197, not IDC as the brief assumed: CC BY 4.0 per DataCite.
No series has a licence that forbids a public demo; none named for removal.
client/viewer/list.html: one credit line linking to that section (CC BY 4.0 §3(a)(2), a link to the credits suffices).
Limits: Zenodo API refused (403), its citation built from DataCite fields; archive pages' extra citation asks not verified.
The viewer page opened directly (?series=, single-series deploy) shows no credit; the link targets main, live once released.
Gate: --quick --no-browser stops at prerequisites (no WASM build here); comment budget, links, paths, dev-server test green.
Owner: is a link from the list page enough, or should the viewer page carry the credit too?
In plain words: every image the demo shows may be shown publicly, as long as we say where it came from; the docs now say it for each, and the list page points there.
