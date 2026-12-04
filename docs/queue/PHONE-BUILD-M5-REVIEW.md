state: started
started: 2026-12-04 18:26 UTC
heartbeat: 2026-12-04 18:43 UTC
by: SbzevHzA
outputs: (pending) findings here and in the PR's body; PR from claude/phone-build-m5 into main (the release is there, per the brief)
## Resume
Opening the draft PR into main was refused to this session (the tool's permission check, 18:3x UTC); not retried another way.
The PR still waits to be opened from claude/phone-build-m5 into main with docs/queue/PHONE-BUILD-M5/pr-body.md (its only
conflict with main: docs/lines/client.md). Findings go here. Running: ingest/tools.sh (BUILD ingest/.build) and
lab/av1/fetch_data.sh dbts_b1, in a worktree of claude/phone-build-m5 at 52853819c. Next: make_hw_units.py BUILD
lab/av1/data/dbts_b1 OUT; hwdecode.test.mjs with and without FORMS_DIR; the two mutants; the decoders' rebuild.
