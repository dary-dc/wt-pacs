state: started
started: 2026-12-01 23:26 UTC
heartbeat: 2026-12-01 23:32 UTC
by: wpyy2YDg
outputs: claude/simplify-build-one a576d6b44 (C8 546330a35, I2 a576d6b44; from claude/eval-release 014822c5e); PR to come
## Resume
Pushed: C8 546330a35 (clock.js's `now` for decoder, downloader, consumer, paint worker, rig stand-in; view.js history
comment dropped); I2 a576d6b44 (ingest.py: unsigned D>10 always cut, signed >10 bits refused, >16 refused; --depth-cut,
STORED_FORM gone; docs payload-format §Depth cut corrected in place, README, glossary, defaults §Open, coded-frames README).
Test first: pair_contract_test with gap marks removed fails 6 claims on the parent ingest.py, 0 on the branch; lossy_test all hold.
Next: mutants (/tmp script: M1 cut from 12, M2 signed not refused, M3 no 16 ceiling, M4 cut ignores sign); make_golden.py
--depth-cut regenerates the committed fixture unchanged; same_test.py; C8 timed ABBA 10 rounds vs 014822c5e with
SIMPLIFY-BUILD-SETTINGS/{make.sh,run.sh} (trees /home/user/parent, /home/user/sbs); gate; line docs codecs.md, client.md; draft PR; review row.
