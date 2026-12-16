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

## Resume

2026-12-16 15:05 UTC: Licences re-read: idc-index 0.13.7 (IDC v25) per series, 9 sets CC BY 4.0 with the doc's DOIs; DataCite: Zenodo 20901197 CC BY 4.0, 29 creators as the doc. Next: merge 52e5020a1 into claude/release-v0 214b2ce3a locally, gate --brief, push, read CI.
2026-12-16 15:02 UTC: claimed. Next: the brief.

## Result
