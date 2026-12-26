# QUIET-WIFI-PAGE-KEEPS-ASKS-FIX-REVIEW (blind, 2026-12-26)

Work reviewed: `claude/quiet-wifi-page-keeps-asks` c63ecd139..10d57a15f (PR 979, draft, into `claude/release-v0`).
The reviewer wrote none of it. Verdict: **ready to merge: claude/quiet-wifi-page-keeps-asks, 10d57a15f.** Not merged.

## CI, read by the PR's number (*measured*, GitHub)

`pulls/979` head 10d57a15f6572652ba3d50fe434af6e59aec3b41. Check runs on it: `gate-passed` 160665521166 success,
`gate (product)` 160659322356 success, `gate (lab)` 160659322389, `gate (native)` 160659322340, `parts` 160659147947,
`deploy` 160659147677, all success. The product job's log: "dispatch over ts: 287/287 checks passed through the downloader",
"dispatch over wasm: 82/82 checks passed through the downloader". `claude/release-v0` is still at 2c2fc1849, the PR's merge
base, so CI's tree is the tree a merge makes.

## The clauses (*measured*, this container, headless Chromium, ts client, fake transport only)

The tip's ts dispatch rig: 287/287. Three mutants of `client/transport/downloader.js`, each restored after:

| mutant | checks | the rewritten clauses that fail |
|---|---|---|
| A: the release's `downloader.js` (2c2fc1849), the failure after `tries` and its cross-resume count | 281/287 | all three: `whatAFillOwesOutlastsFailingDials` (2 checks), `aSessionThatNeverDeliversIsRedialledUntilOneDoes` (2), `anOwedAskOutlastsFailingDials` (2) |
| B: the tip with the release's failure put back after `tries` failed dials within one `resume` | 283/287 | `whatAFillOwesOutlastsFailingDials`, `anOwedAskOutlastsFailingDials`; the never-delivers clause passes, as it should: its dials open, so each `resume` starts its count afresh |
| C: the wait between dials taken out | 286/287 | the spacing check ("closest 0 ms, redialMs 60") |

Each rewritten clause fails with the failure path restored (A). The removed clause, `theRedialsAreGivenBackOnceSpent`,
claimed spent re-dials come back; the tip has no count of re-dials while anything is owed, so it has nothing to state:
removal agreed, named in the PR and struck through in `client/README.md`'s table. The wasm rig was not run here
(no `wasm-pack` in this container, not installed); CI ran it, 82/82.

## Scope and docs

The diff touches five files: the rig, `client/README.md`, `docs/adr/stream-shape.md`, `docs/transport/evidence/h3-fetch.md`,
`docs/lines/client.md`. That is the brief's list and the line doc. `downloader.js` is unchanged by the fix. The three docs are
corrected in place and dated. Their links resolve. h3-fetch says its cuts were not rerun. A merge onto `claude/release-v0`
in a scratch tree is clean. The comment budget passes there, and every line doc is within 12 288 bytes.

## Minors (for the gathering row, no fix row)

* m1: `docs/ARCHITECTURE.md` line 1708 still reads "a server that accepts every dial and never sends kept an ask waiting
  through doubling re-dials (now `tries` ends it, §Re-dial and re-issue)". `tries` no longer ends it. The sentence wants
  the same dated correction. That section was rewritten by the work row, not this fix.
* m2: `aFrameBetweenDeathsGivesTheRedialsBack` (unchanged) is named for a count of re-dials that is now gone. Its claim
  (each death followed by a frame is resumed) still holds and passes under every mutant above, so it no longer tells the
  new code from the old. Rename it, or remove it as the given-back clause was.

## For the owner

The fix is right. The browser tests that still expected the page to give up after six failed re-dials now check what the
page does now: it keeps dialling, about a second apart, and gets every frame once a network carries again. I put the old
give-up code back and saw each rewritten test fail. CI is green on the PR's latest commit. Two small leftovers: one
sentence in the architecture page still says the old limit ends a wait, and one older test's name refers to the removed
limit. Neither blocks the merge.
