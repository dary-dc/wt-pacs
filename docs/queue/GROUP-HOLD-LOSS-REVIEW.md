state: done
started: 2026-12-06 09:36 UTC
heartbeat: 2026-12-06 10:00 UTC
by: iN6hXktB
outputs: findings in this file; the gate lines and the last-frame case in `docs/queue/GROUP-HOLD-LOSS-REVIEW/`; nothing merged, no PR
## Result (2026-12-06 10:00 UTC)

Reviewed `claude/group-hold-loss` at `59d73c70d` against its base `972b5fe3b`, by a session that wrote none of it. **No blocker.**

1. **Nothing else changed**: four files, the one-line fix in `client/transport/downloader.js` (`holdsAGroup` also counts
   `order.has(d.next)`), the test, `docs/av1/adr-unit.md` §3's line, the line doc.
2. **The cause, as stated** (read in the code, *derived*): `landed` of an asked frame calls `forgetEnded`, which drops an ended run's
   records still on the wire; `holdsAGroup` read only `records`, so the decoder whose `d.next` was that frame looked free, a keyframe
   took it (`dispatch` moves `d.next`), and the frame, asked again, met `orphaned` and failed by name. Confirmed by the new test: with
   the parent's line it fails with "19: frame 18 of its group did not decode" and 20 to 23 the same (*measured*, the stand-in).
3. **The test**: passes 3 of 3 runs on the fix (65 s the file); fails on the parent.
4. **Mutants** of the changed line (copies under the scratchpad): parent's line, `order` alone, `wanted` for `order`, `false`: killed,
   by the new test only; no keyframe check: killed (19 never decoded); **`order.has(d.next + 1)` survives** (m1).
5. **Gate** on `59d73c70d`, full, `PYTHON=.venv/bin/python`: 58 steps green, then the decoders' rebuild refused by Docker Hub (`429 Too
   Many Requests` on the pinned base image), as the author saw; the change touches no decoder. The three absence checks after it,
   by hand: OK. Skipped by name: the cross-codec arm and Firefox, the stacks end to end, the native painter and window, nginx's check.
   Lines: `docs/queue/GROUP-HOLD-LOSS-REVIEW/gate-59d73c70d.txt`.
6. **Timing**, re-summarised from the pushed `rows.jsonl` (117 visits): medians, voids and errors match `summary.txt`; arm orders
   rotate (six orders, 5 to 8 rounds each), so interleaved. Every call is a tie within the noise rule's tolerance; no slowdown.
   The 3 failed visits are all arm AA (LOSS rounds 5, 7, 14), none in P: the parent's page both, so "parent 3 of 30" is right.
   Fixtures and limits as the author's: `dbts_b1` alone (50 frames), its Q 8 views, one 4-core cloud host, a userspace relay, headless
   Chromium, three decoders; LOSS saturated (every reading step passes in all arms), so it cannot show a reading-time change.

**Minor, not blocking.**

* **m1, a test gap.** `order.has(d.next + 1)` is not equivalent: it frees a decoder owed only its group's last frame. A case with the
  run paused at 23 (want 16-23, then 32-39 and 23) passes on the fix and fails on the parent and on that mutant (*measured*, the
  stand-in): `docs/queue/GROUP-HOLD-LOSS-REVIEW/last-frame-case.mjs`, ready to append. RELEASE-V0-GATHER may carry it with the branch.
* **m2, a cost the timed cells cannot see** (*theory*, shown in the stand-in). The hold now covers frames the want holds but has not
  asked yet, so when **every** decoder holds a group, a jump's keyframe waits until those groups' tails arrive and decode: one decoder,
  want 32-39 then 19-23, the decode order is 19-23 then 32-39. Before the fix the head went first and the tail's slice was lost for the
  session. With three decoders the timed cells never had all three held. A device with one or two decoders (`cfg.decoders` is at most
  `navigator.hardwareConcurrency`) on LOSS would show its size; the fix's choice (a bounded wait over a lost slice) is the right one.
* **n1**: `adr-unit.md`'s changed line runs past the paragraph's wrap.

No owner decision is asked. Not merged (the brief).

**For the owner, in plain words.** The fix is one condition and it is right. Slices compressed together in a group of 8 must go,
in order, through the same decoder. When you moved, an unfinished download was cut, and the bookkeeping forgot the slice it had not
yet delivered; the decoder waiting for it then looked free, took another group, and the forgotten slice could never be decoded again.
Now the decoder also counts what you are still looking at, so it waits. I checked it four ways: the new test breaks without the fix;
five deliberately broken versions of the line are caught; the whole gate passes except a step this cloud host could not download for
(Docker Hub refused it; the change does not touch it); and the timings tie with the old code everywhere measured. Two small things to
know: one broken version (the group's last slice) slips past the test, and a ready test closing that gap is in this row's folder;
and on a device with only one or two decoders, a jump may now wait for the slices it was still owed before showing the new place,
a short wait in exchange for never losing a slice.

## Resume
Claimed 2026-12-06 09:36 UTC, GROUP-HOLD-LOSS's last push 09:17:39 (the clock read 09:36:33, so 19 min quiet, not 20: claimed a minute early). Reviewing `claude/group-hold-loss` at `59d73c70d` against its
base `972b5fe3b`: the cause, the test failing on the parent, the mutants, the gate, the timing rows in `docs/queue/GROUP-HOLD-LOSS/`.

2026-12-06 09:40 UTC: done so far, on `59d73c70d`: the diff read (4 files: the one-line fix, the test, `adr-unit.md` §3's line, the line doc);
`client/view/window.test.mjs` passes (65 s); six mutants of `holdsAGroup` run in copies under the scratchpad: the parent's line,
`order` alone, `wanted` for `order` and `false` killed by the new test only; no keyframe check killed (19 never decoded);
`order.has(d.next + 1)` **survives**. Rows re-summarised by hand: medians and the 3 errors (all arm AA, LOSS rounds 5, 7, 14) match.
Next: the gate (setup running: wasm target, wasm-pack 0.15.0, openjph, xxh3, `.venv`, transport WASM), then the findings.

2026-12-06 09:43 UTC: the surviving mutant is **not equivalent**: a variant of the new test with the run paused at 23 (the group's last frame; want
16-23, then 32-39 and 23) passes on the fix and fails on the parent and on `order.has(d.next + 1)` (copies under the scratchpad).
The new test passes 3 of 3 runs. Gate running (`ingest/tools.sh`, then `PYTHON=.venv/bin/python scripts/gate.sh`, full, dockerd up).
If resumed: redo the setup of 09:40 and this gate on `59d73c70d`, then write the findings.

2026-12-06 10:00 UTC: done. Gate, absence checks, findings written.
