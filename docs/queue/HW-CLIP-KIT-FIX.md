state: started
started: 2026-12-06 14:36 UTC
heartbeat: 2026-12-06 14:58 UTC
by: cSDCtqqo
outputs: claude/us-element d6597f2d0 (ingest BT.709 on 4:2:0 grey; probe controls), then the reading's tests (pushed); not merged
## Resume
Pushed on claude/us-element: d6597f2d0 (B2: ingest.py GREY420 = BT.709 primaries/transfer/matrix on the 4:2:0 grey form, lossless and lossy;
lossy_test.py claims both; payload-format.md paragraph; hwclip ?readback=rgba control, limitedRange, missing padding, per-arm plane claim,
fedLate and key-mark claims) and the hwclip_test.py commit (M1, M3; nine reading mutants killed: /tmp script, list in the result).
Running: `BUILD=<abs> DATA=target/data OUT=target/hwclip-dry lab/devices/hwclip.sh dry uscine_crc1 uscine_crc2 uscine_crc3` from a worktree.
Next: dry run green, page mutants (third-rate feed, k % g keys, rgba ignored, expansion check), ingest mutant (GREY420 dropped),
rows committed under lab/devices/rows/hwclip-dry-2026-12-06-fix/, README (meson, Python needs, the control), line doc, result.
