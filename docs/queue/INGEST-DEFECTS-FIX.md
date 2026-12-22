state: done
started: 2026-12-22 03:21 UTC
heartbeat: 2026-12-22 03:26 UTC
by: PYQghyFd
outputs: claude/ingest-defects-fix, b5f351dd9, PR 620

## Resume

2026-12-22 03:24 UTC: fixes 2bd? + docs at b5f351dd9 pushed; each test fails on the tip and on its fix reverted (done); next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/INGEST-DEFECTS-FIX/gate.log, then draft PR into claude/release-v0, ledger done
2026-12-22 03:23 UTC: fixes at 232133b8f on claude/ingest-defects-fix, tests green; next: mutate each fix alone, docs (pacs-receiver ADR, lines/metadata.md), gate, draft PR
2026-12-22 03:21 UTC: claimed. Next: the brief.

## Result

I4, I2, I1, I3 closed on `claude/ingest-defects-fix` (`b5f351dd9`), draft PR 620 into `claude/release-v0`; nothing merged.
* I4: `study_db::record` refuses an update changing an instance's Number of Frames or Instance Number (a new test for the latter).
* I2: `merged_metadata` compares over both bundles' keys. I1: the no-op resend verifies the rows as stored. I3: `sender::next` builds nothing without a new instance.
Measured, this container: the five tests fail with the product files at `aa8e4958e`; each fails with its fix reverted alone; all pass with the fixes
(`pacs-receiver` 56/56, `sender` 8 + 4, `carrier` and the common crates green, comment budget and fmt green).
`scripts/gate.sh` stops at its prerequisites here (no `wasm-pack`; not installed by rule): CI's run of the full gate is the review's to read.
Docs corrected in place: `docs/adr/pacs-receiver.md` steps 7 and 8, Idempotent, §5; `docs/lines/metadata.md`'s defects entry (cherry-picked from `claude/defect-hunt`).
Fixtures: the receiver's synthetic packages, bundles of 1 to 3 frames; the io_uring read path not touched.

For the owner, in plain words: the four ingest bugs the hunt found are fixed. An edit that would change how many frames an image
has, or its place in the series, is now refused instead of silently making a later addition lose a frame; an addition missing a
label such as its codec is refused instead of mixed in; resending something already stored after a study edit is accepted as it
should be; and the sender no longer sends an empty series the receiver can never accept. Each fix was shown to be what makes its
test pass. Waiting on the blind review; no decision asked.
