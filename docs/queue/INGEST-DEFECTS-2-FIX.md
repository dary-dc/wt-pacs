state: done
started: 2026-12-26 20:57 UTC
heartbeat: 2026-12-26 21:02 UTC
by: 8J6rJtVn
outputs: claude/ingest-defects-2-fix ae7a0090e, PR 1030

## Resume

2026-12-26 21:01 UTC: 730d8a654: D1+F3, carrier README, ADR, line doc pushed. Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/INGEST-DEFECTS-2-FIX/gate.log, scratch merge onto claude/release-gather-13 for line-doc size, draft PR.
2026-12-26 20:59 UTC: d6ca9bd7c on claude/ingest-defects-2-fix: I5, I7, I6, I8 (store and read-back) fixed, tests moved to test/receive.rs un-ignored, each mutant fails. Next: D1 with F3 in deploy/visit_devices.py (fold the DEFECTS test into visit_devices_test.py), carrier/README.md:38, line doc metadata.md, gate, draft PR into claude/release-gather-13.
2026-12-26 20:57 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `claude/ingest-defects-2-fix` (from `98d3f47c7`), draft PR 1030 into `claude/release-gather-13`.
I5 `check_frames` refuses a `digests.frames` count unlike `frameCount`; I7 `root/.lock` held beside `incoming/.lock`;
I6 `pending` by (unit, revision) from the name; I8 the cause kept, the undo's error as context, store and read-back
paths (a new test for the latter); D1 with F3 `visit_devices.py` checks `visit`, `sent` and `device.system` inside its
`try`. `carrier/README.md` says the carrier's and the receiver's status words are not wired. ADR §3 rows 2, 6b and
§Crash corrected in place.
Measured (unit tests, this container): receiver 58 passed, none ignored; `visit_devices_test.py` 5 OK; each of the six
mutants (each fix reverted, F3's device check alone dropped) fails its test. Removes `test/defects.rs` and the
`DEFECTS=1` skip. Fixtures: synthetic packages and lines only; no carrier-to-receiver run (not wired).
Gate: `scripts/gate.sh` stops at its prerequisites (no WASM build here); its comment-budget, line-doc (also on a scratch
merge onto the target), receiver, carrier and visit_devices steps run by hand, green: `INGEST-DEFECTS-2-FIX/gate.log`.
CI did not run. Not tested: the read-back path when the study DB's restore itself fails.
For the owner: the receiver no longer stores a series it would later refuse to grow, no longer lets two copies of
itself write one store, takes revision 10 after 9, and says why it refused even when cleaning up fails; the visit
count survives an odd report. The review row is next.
