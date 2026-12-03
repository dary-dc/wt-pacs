state: started
started: 2026-12-03 08:07 UTC
heartbeat: 2026-12-03 08:20 UTC
by: XF2A7AJk
outputs: claude/fixtures-philips ebfa310b6 (lab/ingest-conformance: fetch.sh, check.py)
## Resume
Pushed ebfa310b6: fetch.sh pins dcm_qa_philips 1a851fb2e9cf, dcm_qa_enh 5b42d0a96c05, dcm2niix f6d7a0018d9d (v1.0.20250506,
which names itself v1.0.20250505). check.py run on all nine sets: eight ingested exact and equal to both second readers,
one refused by name (XA10: a multi-frame object in a folder); mutants M1-M4 (per-frame group ignored, samples shifted a
bit, an identifier copied, file order for InstanceNumber) each fail it. Rerun:
  OUT=D lab/ingest-conformance/fetch.sh && .venv/bin/python lab/ingest-conformance/check.py ingest/.build D WORK
Next: docs/FIXTURES.md section, docs/lines/metadata.md, the quick gate, the PR, the result.
