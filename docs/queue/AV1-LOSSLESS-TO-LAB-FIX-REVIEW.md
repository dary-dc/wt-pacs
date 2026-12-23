state: done
started: 2026-12-23 00:37 UTC
heartbeat: 2026-12-23 00:43 UTC
by: HtF4enzg
outputs: docs/queue/AV1-LOSSLESS-TO-LAB-FIX-REVIEW/findings.md (9b8389600); ready to merge claude/av1-lossless-to-lab-fix c03b02bc6, PR 691

## Resume

2026-12-23 00:39 UTC: 2026-12-23 00:39 UTC: diff read (7 files, test + fixture + make_golden flag + docs); s10.av1 parsed: profile 0, mono, 10-bit, 64x48, base_q_idx 32, header signed offset 300 no split; next: ingest/tools.sh build, then the mutant in decode.rs:76
2026-12-23 00:37 UTC: 2026-12-23 00:37 UTC: claimed; reviewing claude/av1-lossless-to-lab-fix c03b02bc6 against bb2922223 (diff, fixture form, mutant redo, CI run 51203989095)
2026-12-23 00:37 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/av1-lossless-to-lab-fix` `c03b02bc6` (PR 691); no blocker, not merged. Findings: `docs/queue/AV1-LOSSLESS-TO-LAB-FIX-REVIEW/findings.md`.
* Nothing else changed: 7 files, the product untouched; `decode.rs` changes only its test (adds `av1/payloads/lossy`, count 7 → 8); the one-off workflow added and removed.
* Fixture's form (measured, parsed from the bytes): header signed, offset 300, 10 bits, no split, no rct; AV1 profile 0, 10-bit, monochrome (4:0:0), 64×48, `base_q_idx` 32 (lossy, not lossless). Regenerated with `make_golden.py --signed-lossy`: byte-identical.
* Mutant redone (measured, this container, dav1d 1.5.4 and OpenJPH 0.31.0 from `ingest/tools.sh`): `wrapping_sub(p.offset)` → `wrapping_sub(0)` survives at `bb2922223`, killed at `c03b02bc6` on `lossy/s10`; `p.offset - 1` and `wrapping_add` killed too. Browser `heap[s] - offset` → `- 0`: 17 FAIL in `av1.test.mjs`.
* CI run 51203989095 at `d9505cb54` (tip minus the workflow): success, the gate and the mutant step green.
* Limits: one synthetic 64×48 frame, one Q; nits n1 (codecs.md entries trimmed), n2 (browser test does not read s10) need no row.
ready to merge: `claude/av1-lossless-to-lab-fix`, `c03b02bc6` (after PR 675).
For the owner: the native viewer's subtraction of a signed series' offset is now tested by a small lossy frame of the view's own kind; breaking it fails the test, and before the fix it did not. Nothing in the product changed. Merge it after PR 675.
