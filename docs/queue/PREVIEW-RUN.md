state: started
started: 2026-12-03 08:46 UTC
heartbeat: 2026-12-03 10:41 UTC
by: HuiCjsAP
outputs: claude/preview-vs-preview (rows, verdict)
## Resume
Done (claude/preview-vs-preview): the tip merged in (c782a79b9); the harness, observer, pinned set, predict.mjs and
quality.py, tests, ten mutants (preview-run/mutants.log); §10 amendments 1-7; calibration and frozen predictions
(c8f9b8a34, docs/client/evidence/preview-run/).
Running since 09:20: the counted run, 16 cells x 8 rounds, rows in /home/user/runs/out/rows.jsonl, about 2 h 40 min;
raw rows pushed to preview-run/rows.jsonl as they land. A resume: fixtures by /home/user/runs/setup.sh (BUVFM zip via
`curl -C -`), then `node lab/resolution-preview/time.mjs SERIES rows.jsonl --cells all --rounds 8` resumes at no
round: re-run only the rounds missing (rows carry `round`), as amendment.
Next: quality.py on the four sets after the run (not during it), the summary and the verdict as §12, the client line.
