# REPLACED-DECODER-GROUP-FIX-REVIEW: findings

Blind review (`queue-measure-2026-12-22.md` §Reviews) of PR 659, `claude/replaced-decoder-group` at `c683e86e6`,
against §REPLACED-DECODER-GROUP-FIX and `docs/queue/REPLACED-DECODER-GROUP-REVIEW/findings.md` (B1, m1-m5); the
fixed range is `574f52385..c683e86e6` (four commits). The reviewer wrote none of the work, the review or the fix. 2026-12-22.

## What was rerun (measured, this container: node stand-in decoders, headless Chromium; no phone, no throttled CPU)

* `node client/transport/downloader.test.mjs` at `c683e86e6`: green.
* The tip's test file with `574f52385`'s `downloader.js`: exit 1, exactly the three checks of `aLostKeyframeSpendsNoReask`
  fail ("2 made", "asked again from its keyframe ()", "frame 2 is not failed (2: undecodable: no frame)"). B1's test fails first.
* Mutants (this review's, `/tmp` only, the suite run on each):
  | mutant | result |
  |---|---|
  | the `isKey` line removed | killed (B1's 3 checks) |
  | the group marked, then the return | killed (B1's 3 checks) |
  | `if (isKey(index) && index > 0) return;` | killed |
  | `if (index === 0) return;` (only the series' first keyframe) | **survives** (n1) |
  | M7: `isReference` without `!isKey(index + 1)` | killed (the group's-last-frame check) |
  | M8: `isReference` without `records.has(index + 1)` | killed (the series'-last-frame check) |
  | `isReference` always false | killed |
* Dispatch rig and downloader rig, ts client, headless Chromium (`page.html?rig=…&client=ts`, the static host of
  `client/contract/browser_env.sh`, bundles from `client/transport/ts/build.sh`), interleaved: 7 of 7 runs each exit 0.
  Two dispatch checks were SKIPPED for want of the openjph vendor (*an undecodable frame*, *wire bytes behind a decoder*;
  not fetched here), so the *undecodable* frame-0-twice pin was not rerun by this review; the fix does not touch it (a
  keyframe loss path only) and CI's gate runs it.
* `scripts/comment_budget.sh` ok; `scripts/check_links.py` 3 unresolved, the same 3 as the base (`docs/cloud-queue.md`), not this PR.
* Not run: `scripts/gate.sh` (stops at the WASM client's prerequisite: no `client/transport/wasm/pkg`, no wasm-pack, nothing
  installed), so not the `-wasm` rigs either. No CI check ran on `c683e86e6` (the branch is not `claude/release-*`).

## Each finding

* **B1 closed.** `fromKeyframe` returns first on a keyframe (`downloader.js:730`), before `regrouped.add`; a lost keyframe
  re-asks nothing and marks nothing. Test first and mutated, above.
* **m1 closed** by the test form: `aLateAckNothingWaitsOnIsNotDecodedAgain`; M7 and M8 now killed.
* **m2 closed**: "once a group a visit" in `adr-unit.md`, `frame-groups.md`, `payload-format.md`, `README.md` (av1),
  `design.md`, `hidden-page-decode.md`.
* **m3 closed**: `docs/client/design.md` §Rules is one line, the invariant and a pointer; no date, no history.
* **m4 closed**: `hidden-page-decode.md` §3 strikes the sentence (`~~…~~`) and marks the correction *Retracted 2026-12-22*;
  "a draft" gone from every doc line the review named.
* **m5 closed**: `consumer.js:62`, where `#exact` is defined: "a frame its group decoded again counts again".
* **Nothing else changed**: the range touches `downloader.js` (one line), its test file (two tests), `consumer.js` (one
  comment), the six doc files above and `docs/lines/client.md` (12 277 bytes, under 12 288). PR 659's body has a
  *Review fixes* section.

## Minor (does not block)

* **n1.** `aLostKeyframeSpendsNoReask` loses group 0's keyframe only, so a fix that exempted only the series' first
  frame (`index === 0`) passes it. The shipped line uses `isKey`, so the product is right; the test would pin it with the
  lost keyframe in a later group (say frame 4 at G = 4). Not a fix row: the line is one token and read here.

ready to merge: `claude/replaced-decoder-group`, `c683e86e6` (PR 659).
