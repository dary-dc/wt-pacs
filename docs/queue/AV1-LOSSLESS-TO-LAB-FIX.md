state: done
started: 2026-12-22 23:52 UTC
heartbeat: 2026-12-23 00:35 UTC
by: EJ7HiUN4
outputs: claude/av1-lossless-to-lab-fix c03b02bc6, PR 691

## Resume

2026-12-23 00:13 UTC: waiting on run 51203989095 at d9505cb54; then remove .github/workflows/av1-lossless-to-lab-fix-gate.yml, push, ledger.py done
2026-12-23 00:03 UTC: run 51202893656 failed only on codecs.md over 12288 B; fixed d9505cb54, PR 691 open; next: read the new run, then remove the one-off workflow, done
2026-12-22 23:57 UTC: pushed 2192552cd (one-off gate workflow, run 51202893656); next: read run, remove workflow, draft PR, done
2026-12-22 23:56 UTC: pushed 4462e70a8 (fixture payloads/lossy/s10 + test; mutant killed); next: gate log, draft PR into claude/release-v0, CI read
2026-12-22 23:53 UTC: claimed; branch claude/av1-lossless-to-lab-fix from bb2922223 (local); building ingest coders (ingest/tools.sh) to make a lossy signed grey golden via make_golden.py; next: payloads/lossy/s10 + decode.rs test dir
2026-12-22 23:52 UTC: claimed. Next: the brief.

## Result

Done: `claude/av1-lossless-to-lab-fix` `c03b02bc6` (from `bb2922223`), draft PR 691 into `claude/release-v0`; a test, no product change.
* Fixture: `client/contract/av1/payloads/lossy/s10.{av1,sha256,xxh3}`, one signed 10-bit grey frame of the view's form (4:0:0, no split, offset 300, Q 8, G 1), 64×48 synthetic, by `make_golden.py --signed-lossy` through the ingest's `--lossy`; `.xxh3` of dav1d's samples less the offset; byte-identical on a rerun. Limits: one smooth synthetic frame, one size, one Q.
* `every_committed_frame_decodes_to_its_digest` reads `av1/payloads/lossy`: 8 checked, 11 lossless refused.
* Mutants (measured, this container, coders at their pins): `wrapping_sub(p.offset)` → `wrapping_sub(0)` fails it on `lossy/s10` (survives at `bb2922223`); `→ p.offset - 1` fails too. Browser `av1-frame.js` `heap[s] - offset` → `- 0`: 17 FAILs in `av1.test.mjs`.
* CI: one-off workflow run 51203989095 at `d9505cb54`: GATE OK in 1177 s, only the allowed skip, the offset mutant killed; removed at `c03b02bc6`. The first run (51202893656) failed only on `docs/lines/codecs.md` over 12 288 bytes, fixed by trimming two entries.
* Local gate stops at its prerequisites (no wasm-pack here): `docs/queue/AV1-LOSSLESS-TO-LAB-FIX/gate.log`.
* `docs/FIXTURES.md` names the fixture; `docs/lines/codecs.md` points at PR 691.
For the owner: the native viewer subtracts each signed series' offset from what the AV1 decoder returns; nothing checked that step after the lossless samples left. One small signed lossy frame now does, and breaking the subtraction fails the test. Merge after PR 675.
