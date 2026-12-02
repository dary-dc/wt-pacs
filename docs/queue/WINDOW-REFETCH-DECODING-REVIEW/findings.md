# PR 471's review (WINDOW-REFETCH-DECODING-REVIEW, 2026-12-02)

These are meant for PR 471's body. Editing the PR from this session was refused (the session's permission check), so
they live here until someone copies them over.

A session that did not write the PR reviewed it, against its brief (`docs/queue-2026-11-30.md` §WINDOW-REFETCH-DECODING)
and `CLAUDE.md`. **No blocker.** The gate is green on the merged tree.

## Checked

* **The change.** `takenOn` gains `held(index)`, and `serveWant` uses the same `held`. The diff touches the downloader,
  one test, `ARCHITECTURE.md` and the line doc, and nothing else.
* **Can the new clause leave a frame orphaned?** Not while the wanted frame `i` is queued: whenever `i` is in the
  records and the decoder took `i - 1`, that decoder's `next` is `i`, because `holdsAGroup` keeps it there. So the
  first clause already holds. The clause changes the outcome only while `i` is decoding or being read from the cache
  (theory).
* **The cache-read case, probed** (measured, on stand-ins). A store holds frame 9 and not 8, with G = 8. The read of 9
  is held open while the want moves, in three variants. Frame 8 goes out as an ask, and a want move does not end an
  ask, so 8 stays owed and arrives. Nothing fails in any variant. The probe was not committed: it was a copy of
  `downloader.test.mjs` with a probe appended.
* **The test fails without the change.** With the `held(index)` clause removed (the tip's rule), 16 and 17 cross the
  wire twice at 45 ms (reproduced).
* **The test is stable.** Three copies ran at once while four busy loops held all four cores: 6/6 tests passed in each.
* **Other tests on the PR head:** window, downloader, controller, consumer, cache, view-worker and view all pass, and
  the comment budget is OK.
* **The author's rows.** The 56 rows in `../WINDOW-REFETCH-DECODING/cells.jsonl` agree with the PR's table. At a
  150 ms decode, the forward pass sends 43 frames on the tip and 34 on the branch. No row failed.
* **The gate.** `scripts/gate.sh --quick` ran on the local merge `0d50cafd5`. Its tree is identical to the PR head
  `c8309c3c7`, which already contains the tip `5d0d454cc`. Result: **GATE OK in 673 s**, with 26 checks skipped by
  name. The skipped checks need the ingest build, numpy and pydicom, Lavapipe, nginx, Firefox or the fetched stacks;
  `--quick` also skips the decoders' rebuild and the absence checks.

## Nits (not blockers)

* n1: `ask()` declares `const held = onWire.get(index)`, meaning an ask already on the wire. That shadows the new
  module-level `held`, which means *in hand, not on the wire*. One file now uses one name for two opposite things
  (`CLAUDE.md` §Names). Rename the local, e.g. to `pending`.
* n2: the predecessor clause (M6) still has no observer. Keeping it is agreed. Without it, its case costs only
  re-asked bytes, not a failure, because the group widens back to its keyframe (theory). A world in which `i - 1`
  waits behind a full decoder would observe it.
* n3: the rows in `cells.jsonl` do not record the decode time. The 60 ms and 150 ms cells at a 50 ms dwell can be
  told apart only by their values.

## Fixtures and limits

Synthetic 1×1 frames in node, with stand-in transport, decoders and OPFS. The gate's browser rigs ran in headless
Chromium. The host is one 4-core cloud container running node 22.23.5. There was no coded series, no real link and no
phone.

## For the owner

I checked that the fix does what it says and nothing more. The new test catches the old behaviour and holds up on a
busy machine. One case looked like it could leave a frame undecodable: a frame being read back from the device's own
store. A small test shows the missing frame is still fetched in that case. The full check passes on the combined code.
Three small tidy-ups are noted for later, and none of them changes what the viewer does.
