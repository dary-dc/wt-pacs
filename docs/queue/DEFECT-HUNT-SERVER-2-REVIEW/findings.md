# DEFECT-HUNT-SERVER-2-REVIEW: findings

Blind review, 2026-12-26, of `claude/defect-hunt-server-2` `98d3f47c7` (draft PR 1025 into `claude/release-gather-13`
`f85ee6319`) against its brief and `docs/queue/DEFECT-HUNT-SERVER-2/page.md`. The reviewer wrote none of it.

## What was rerun (measured, this container)

* The diff against `f85ee6319`: four commits, six files: two ignored Rust test blocks (`server/src/transport/server.rs`,
  `ingest/receiver/src/test/defects.rs` and its `mod`), one Python test skipped unless `DEFECTS=1`, two line docs.
  No product file changed. Nothing outside the brief.
* Every defect test, `-- --ignored` and `DEFECTS=1`: all seven fail with the messages the page quotes (S4 `64 of 64
  exact frames read and held unsent, past 8`; A1 `a 17th reader behind one address refused`; I5 `Stored`, next addition
  `Refused("the merge: 1 digests for 2 frames")`; I6 revision 10 refused after 8; I7, I8, D1 `TypeError`).
* Mutants redone (the fix applied, the test run, the fix reverted):
  * S4, the page's fix (`while self.acks.len() >= ASKS_AHEAD { self.acks.join_next().await; }`): the 10 exact tests pass.
  * S4, the reviewer's form (a `JoinSet` of its own for exact writes, bounded by `ASKS_AHEAD`, drained in `finish`):
    the same 10 pass.
  * I5 (`digests.frames` length checked against `frameCount` when `digests` is present) and I7 (`root/.lock` held
    beside `incoming/.lock`): their tests pass, the receiver suite otherwise green (55 passed, I6 and I8 still failing).
  * I6, I8, D1 and A1's fix were not redone; their failures were.
* Fixtures and limits: loopback and unit tests only, as the page's; no memory, no time measured; no browser, phone or
  lab host. The gate was not run here (no wasm target in this container, as the hunt's); CI did not run.

## Findings

**F1, must, for S4's fix row (derived from the code).** The page's fix counts `acks`, which also holds every fill's
`finish` + `stopped()` task. quinn's `stopped()` (0.11.11, `send_stream.rs:232-237`) "Yields `None` if the local side
finish()es the stream and then the peer acknowledges receipt of all stream data". So with fills in flight, an exact ask
would wait until fewer than `ASKS_AHEAD` fill streams remain unacknowledged: an ask held behind fills, which the exact
band exists to avoid. No test covers it (the ten exact tests pass either way). The fix row bounds exact writes alone
and adds a test with fills unacknowledged when the exact ask comes.

**F2, must, for A1's fix row (derived from the code).** `crowded()` (`server.rs:167`) is the only trigger of a Retry.
If it counted only established places, Initials from forged sources would never be retried and could take all 256
places: every reader refused. A1's fix moves only `admit`'s per-address trigger to established places; `crowded()`
and the bound in all keep counting every place. The fix row states this and adds the test: forged silent dials past
half the bound still get a Retry (or are refused) and do not take the last place.

**F3, for D1's fix (read).** The third odd line of the test (`device.system` a list) fails in `counts`, outside
`last_of_each_visit`'s `try`: the fix checks the device's fields too, not only `visit` and `sent`.

**m1, minor (line docs).** `docs/lines/transport.md` was trimmed to its size: `TCP_USER_TIMEOUT 30 s`, "keep-alive on
443" and the `lab/fill-cut/` pointer went. A doc wording only: for the gathering row, no fix row.

**Severity.** Agreed as the page gives it. S4 is a memory growth any one session can cause beside an exact file; A1
returns the per-address cap with forged traffic of about 5 KB/s (derived). Suspicions: none read here as a defect
that needs a test now; the carrier verdict mismatch (`handoff.rs` against the receiver) is a doc claim
(`carrier/README.md:38`) and goes with the ingest fix row.

## Verdict

ready to merge: `claude/defect-hunt-server-2`, `98d3f47c7` (tests and line docs only, the gate green as it was).
Fix rows appended: EXACT-WRITES-BOUNDED (S4, with F1), ADMISSION-CROWDED-BY-SESSIONS (A1, with F2),
INGEST-DEFECTS-2-FIX (I5, I7, D1 with F3, I6, I8, the carrier README line), each with its review.

## For the owner, in plain words

The hunt's seven defects are real: each of its tests fails today, and the fixes I tried make them pass. Two of its
proposed fixes needed a correction before anyone builds them. The memory fix, as written, would make an exact image
wait behind the background download's acknowledgements, so it should limit only the exact images' writes. The
admission fix must still challenge unproven addresses once the server is half full; otherwise forged traffic could
fill every place. Three fix rows now carry these, the memory one first. A deploy that strangers can reach should wait until
that one has landed.
