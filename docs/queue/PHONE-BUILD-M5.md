state: started
started: 2026-12-03 11:06 UTC
heartbeat: 2026-12-03 11:09 UTC
by: EVKakv8N
outputs: claude/phone-build-m5 (planned)
## Resume
Branch claude/phone-build-m5 from claude/eval-release c5b811b9b (nothing pushed yet). M5 at a volume's size: round-2.md
section 5 found make_hw_units.py stops at 2048 squared in ingest.decode (its 1 << 20 sample cap, -2). Plan: make_hw_units.py
BUILD SET_DIR OUT writes OUT/SET-forms.sbnd (forms g10f, g8f, g10 from the set's middle frame, each unit and its luma
as frames); hwdecode.js reads it with ?units=SET-forms (run hw-forms, button "M5 hardware forms"); the worker's source
takes the bundle's luma; webgl2 read back in strips. Build: BUILD=/tmp/claude-0/build ingest/tools.sh; fixture:
lab/av1/fetch_data.sh dbts_b1. Then hwdecode.test.mjs on both, mutants, gate, draft PR, append PHONE-BUILD-M5-REVIEW.
