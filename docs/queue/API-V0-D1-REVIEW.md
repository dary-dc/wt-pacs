state: done
started: 2026-12-09 09:36 UTC
heartbeat: 2026-12-09 10:01 UTC
by: Q7fwWB7y
outputs: findings in this file; API-V0-D1-REVIEW/mutants.txt, gate-88d9dcf9d.txt; claude/api-v0-d1 read at 88d9dcf9d, not changed; nothing merged, no PR, HOST-LOCK not held
## Resume
2026-12-09 09:36 UTC: claimed (HOST-ASK-QUEUE, the first row with needs met, waits on HOST-LOCK held by HOST-IW-REAL). Next: read API-V0-D1's status file, the two probes' reviews, and the merge resolutions on claude/api-v0-d1 at 88d9dcf9d hunk by hunk; the gate on the tip; two mutants.
2026-12-09 09:37 UTC: merges fe1ab42f8 and 00a1eb625 read hunk by hunk (git show --remerge-diff): five conflicted files in the first, one in the second; the three kept properties found at the tip (consumer.js:89-90 index -1, av1-payload.js:178 continues on the index, consumer.js connect's catch ending the client and dispatch-rig.ts:113). Next: the gate on 88d9dcf9d in /tmp/claude-0/d1 (wasm client, vendor, .venv, ingest/tools.sh; PYTHON=.venv/bin/python scripts/gate.sh), then two mutants on what the merge resolved (av1.test.mjs's held-picture release; downloader.test.mjs's port plus askDepth).
2026-12-09 09:38 UTC: two mutants on view.js (the merge's resolved conflict) run, API-V0-D1-REVIEW/mutants.txt: A (View.dial without the first want) killed by view.test.mjs 12/13; B (View.dial's refuseUnstartable dropped) survives the node tests (the line was the release's at 5ae01d87e, not the merge's). Prerequisites building (/tmp/claude-0/prep.sh), then PYTHON=.venv/bin/python scripts/gate.sh on 88d9dcf9d.
2026-12-09 09:42 UTC: prerequisites built (wasm-pack, cargo-audit, playwright, OpenJPH, xxh3, .venv, meson, dockerd, ingest/tools.sh); the whole gate running on 88d9dcf9d: cd <clone at 88d9dcf9d> && PYTHON=.venv/bin/python scripts/gate.sh (log lost with the container). If stalled: rebuild these and re-run it; the reading and mutants above stand.
2026-12-09 10:01 UTC: done. Nothing to resume.

## Result

Blind review of `claude/api-v0-d1` at `88d9dcf9d` (from `claude/release-v0` `5ae01d87e`) against DELETE-FILL-CANCEL-FIX-REVIEW and
DELETE-OWN-WORKER-REVIEW. **No blocker**; the branch is ready for API-V0-GATHER-EARLY.
* **Merge resolutions** (*read*, `git show --remerge-diff`): fe1ab42f8's five conflicted files and 00a1eb625's one, hunk by hunk.
  `av1.test.mjs`: the release's held-picture test kept, `gen` dropped from its six calls, the release's `release()` of each picture kept.
  `downloader.test.mjs`: the summary line is the union (the release's two dial lines plus the probe's cache lines, "an ask again after a
  cancel" dropped with its test); `aDeliveredFrameIsNotFailed` takes the probe's `port` and the release's `askDepth: 1`. `view.js`: the
  probe's start inside `#join` dropped for the release's `View.dial`, which already refuses, starts with the first want and dials.
  `ARCHITECTURE.md`: the release's diagrams with `gen` dropped, the probe's "a frame's identity is its index". No test lost.
* **What each probe kept on purpose, present at the tip** (*read*): the start's index -1 failure dropped by name (`consumer.js` 89-90);
  the AV1 decoders' chain check keyed on the index (`av1-payload.js` 178, `av1-webcodecs.js` 142/155, `av1-dav1d.js` 40); a refused
  `connect` ends the client it made and the rig ends the port Worker (`consumer.js` `connect`'s catch, `dispatch-rig.ts` 113); `View.dial`
  refuses before it makes its Worker. No `gen`, `fill`/`cancel` command or `worker:` option in `client/` product code; every
  `DownloaderClient.connect` caller passes `port` (grep).
* **Mutants** (*measured*, node, `mutants.txt`): A, `View.dial` starting without `want: firstWant`: killed (view 12/13). B, `View.dial`'s
  `refuseUnstartable` dropped: **survives** the node tests and the gate's refusal step (those are the server's wire refusals).
* **Gate** on 88d9dcf9d (*measured*): `PYTHON=.venv/bin/python scripts/gate.sh`, **GATE OK in 952 s**, the decoders' rebuild included
  (rebuilt to the committed bytes, which API-V0-D1's run could not do); contract 244/244, dispatch over TS 755/755 and WASM 85/85,
  contract over each 52/52, viewer check both clients, refusals 64/64 x3, ask-during-fill 3/3 x6, view 13/13, perf counts 9 as the
  baseline, the three absence checks OK. Skipped by name: the link profile's namespace test, the native painter and window, the stacks
  end to end, the viewer's cross-codec arm and Firefox, the web host's check (no nginx).
* **Minor M1** (pre-existing on `claude/release-v0`, not opened by the merge): mutant B. With it, an unstartable config still makes a
  Worker and dials before the view worker's `connect` refuses it. A `view.test.mjs` case "an unstartable config makes no Worker" closes
  it; for API-V0-D3-CONFIG, whose `configOf` grows from `refuseUnstartable`. **Nit**: `lab/av1/delivery/*/decoder.js` and two benches still
  carry `gen` (their own decoders; `undefined === undefined` keeps them working), as at the probe's tip.
* Fixtures and limits: the gate's own (3-frame viewer series, SwiftShader, the contract's fake sessions, 24-frame synthetic perf
  series); one cloud container, headless Chromium only; nothing timed (no product path sent what is deleted).

**For the owner, in plain words.** The branch that removes the viewer's unused "fill"/"cancel" commands and the consumer's own
background thread was put together by hand where the two older branches and today's release touched the same lines. I re-read every one
of those hand merges and found nothing lost: the safety checks each removal had kept on purpose are still there, and the full check suite
passes, this time including the decoder rebuild that failed for the author. I broke the code twice on purpose: one break was caught by a
test; the other (skipping the early "this setting can't work" refusal) was not, but that hole was already in the release before this
branch, and the next row on the typed configuration is the natural place to add the test. Nothing here needs a decision from you.
