# REPLACED-DECODER-GROUP-REVIEW: findings

Blind review (`queue-measure-2026-12-22.md` §Reviews) of PR 659, `claude/replaced-decoder-group` at `574f52385`
(base `claude/release-v0` `524e57ed0`), against the row's brief (§REPLACED-DECODER-GROUP, its correction included).
Reviewer wrote none of the work. 2026-12-22.

## What was rerun (measured, this container)

* `node client/transport/downloader.test.mjs` at `574f52385`: green. The tip's test file on the base: 9 checks fail,
  covering all three new tests (`aGroupLostWithItsDecoderIsDecodedAgain`, `aLateAckKeepsTheGroupsReference`,
  `aGroupBrokenMidwayIsDecodedAgainOnce`). The PR's "each fails on 524e57ed0" holds.
* Dispatch rig, ts client, headless Chromium (`page.html?rig=dispatch&client=ts`, the static host of
  `client/contract/browser_env.sh`): 7 of 7 runs at the tip 759/759. The tip's `dispatch-rig.ts` built on the base:
  exit 1, the three new frame-0-twice pins fail (webcodecs, dav1d, *undecodable*). Downloader rig (ts): 52/52.
  The late-ack flake the author found (2 of 8) did not appear in 7 runs.
* Not run: the `-wasm` rigs, `client/contract/run.mjs`'s wasm implementation and the rest of `scripts/gate.sh`, which
  stops at its prerequisites (no `client/transport/wasm/pkg`, no wasm-pack, nothing installed: `gate.log`).
  `scripts/comment_budget.sh` ok; `scripts/check_links.py` 3 unresolved, the same 3 on the base (not this PR).
* Mutants, my own set of 12 on the new lines (`/tmp`-only, not committed): 10 killed. Survivors: M7 (`isReference`
  without `!isKey(index + 1)`) and M8 (without `records.has(index + 1)`), see m1.

## Blocker

**B1. A re-ask that re-asked nothing spends the group's once.** `fromKeyframe` adds the group to `regrouped` whatever
`index` is, so `again()` on a *keyframe* (a decoder lost, hung past `decodeMs`, or an unreadable delivery while it held
the keyframe, or a frame of the group's head on its way) marks the group though no earlier frame was asked again.
A later mid-group failure in that group, as the stall bound's flush leaves it, then takes the `fail` branch: the brief's
case (ii) is lost there, and the brief's bound ("more than once a failure") is spent by a failure that re-asked nothing.
Measured with `b1-probe.test.mjs` (the PR's test file plus one probe): G = 4, decoder 0 lost holding frame 0; the new
decoder takes 0..3; frame 2 fails → `failed 2`, no ask, 2 decoders made. With `if (isKey(index)) return;` first in
`fromKeyframe`, the same probe gives 3 decoders made, asks 0,1,2,3, nothing failed, and the whole suite stays green.
Scope: node stand-in decoders only; how often a keyframe loss precedes a stall in its group on a real slow CPU is not measured.
Fix: that line, and a test that fails first (the probe's shape). The PR body's mutant "the group never marked" stays meaningful.

## Minors

* **m1.** `isReference`'s two side conditions are pinned by no test (M7, M8 survive). Dropping them would only keep a
  queued re-decode that nothing waits on (an extra decode, a frame delivered twice): either a test that pins the saving,
  or the simpler `records.get(index)?.decoder === null`.
* **m2.** `regrouped` lives for the session and is shared by both paths: a group decoded again once (crash or failure)
  that fails mid-group on a later visit fails at once. The author names the stall half as a limit (*derived*); the doc
  lines should say "once a group a visit", not "once a group" read as once a failure.
* **m3.** `docs/client/design.md` §Rules gains a long bullet carrying history ("*changed 2026-12-22*, draft …; it read:
  …"). `CLAUDE.md` §Docs: `design.md` holds the current design only, rules one line each: the invariant alone, the
  change and its date belong in the evidence/review pages (they already are in `hidden-page-decode.md` §3).
* **m4.** `docs/reviews/hidden-page-decode.md` §3 keeps "A real loss (a crash, a hang) still ends this way." right
  above its correction; the corrected-in-place model (`docs/adr/disk-access.md` §2) marks the sentence itself.
  Several doc lines say "a draft" of a branch that will merge; they go stale on merge.
* **m5.** The PR body notes the consumer's per-route exact counters count a re-decoded frame twice; no doc line says
  so where the counters are defined. A reader of `?telemetry=1` after a regroup sees more exact frames than the series has.

## Read and found sound

One mechanism covers both paths (`again()` → `fromKeyframe` → `bytesAgain`); the failure path reuses `replace`, so
the attempts bound and the regroup bound together end a frame that never decodes (both node and rig show a second
failure fails 2,3 / 3..7 by name, no third ask). `worker.terminate()` empties the outside port's queue (HTML, "terminate
a worker", dedicated worker), so a flushed group's later `failed` messages from the replaced decoder do not reach the
`fail` branch in a browser. `decoderFor` keeps the re-asked group in order (`d.next === index`). Nothing outside the
brief changed in code; the two `docs/lines/client.md` trims keep it under the gate's 12 288 bytes (12 269).
The rig's changed expectation (frame 0 twice, 3..7 still failing after one retry) is named in the PR for the owner.

Not ready to merge: B1. Fix rows REPLACED-DECODER-GROUP-FIX and its review appended.
