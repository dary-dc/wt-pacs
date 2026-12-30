# LIST-ONLY-MESSAGE-FIX-REVIEW: findings

Blind review, 2026-12-30, by a session that wrote none of the page, its review or its fix. Reading only: the page's
diff from `a0ee8ac1b2` (reviewed) to `7a1eb1b351` (fixed, the two fix commits `8098d4be9f`, `7a1eb1b351`) on
`claude/work-ledger`, against `LIST-ONLY-MESSAGE-REVIEW/findings.md` and the code at `claude/ordered-list`
`36a13101a6`. Fixtures: the code at that one commit; nothing built or run, no claim measured.

## Each finding against the code (read)

* **B1, closed.** Row C, §3's page row and §4 now say `landedHere` is kept and is the page's only state for `forget`:
  named once when in it and wanted back, leaving it then, entering again on landing. The struck set is gone from all
  three. Code: `arrived` adds to `landedHere` per session (`downloader.js` l. 255–256); `sendList` deletes a frame from
  it as it asks it by name (l. 614). The page's rule is today's mechanism with `forget` in place of `request_frame`.
* **m1, closed.** §1 gains the row "the exact decoder lost": `replace` on `exact.decoder` fails each held frame with
  `lost` true (l. 790–793); the controller's ask catches `err.lost === true` into `#wait` (`controller.js` l. 451),
  which emits "lossless: …; asked again" (l. 470) and re-runs `#askExactAhead` (l. 424) after `#retryMs` (l. 473).
  The count after the inserted row moves to "rows 2 to 5; row 5 is the common one", and the new row's "like rows 2, 4
  and 5" — both right for the table as it now stands. The page's other row numbers name LEANER's rows and are unaffected.
* **m2, closed.** §2 *Others found* and §4 name `client/contract/` (`clauses.ts`, `refusals.html`, `ask-during-fill.html`)
  and `client/telemetry/wrap-session.ts`; *For the owner* too. All exist at the commit and speak `requestFrame`
  (27, 2, 2 and 3 uses); the wrapper and `ask-during-fill.html` also `fillFrames`. The gate step is at `scripts/gate.sh`
  l. 217, as cited.
* **m3, closed.** Row C and *For the owner* say `forget` restores `want`'s `again` field (`docs/WIRE.md` l. 269:
  "**Removed 2026-12-30:** `again`, a field of `want` naming frames to write once more") under the once-after-landing
  rule, and that the double came from naming a frame still on its way.

## Nothing else changed (read)

The diff is +22 −8 and holds only the dated note at the head and the lines B1 and m1–m3 name. The answer and C′ are
unchanged.

## Minor (wording, no fix row)

* n1: row C cites "`sendList` l. 614–615"; the delete is l. 614 alone (l. 615 is the list's filter). The citation still
  finds the line.

## Verdict

**Holds.** B1 and m1–m3 closed against the code they cite; nothing else on the page changed; no blocker.

## For the owner

The corrected page says what the review asked and nothing more. To know when to tell the server "forget this frame",
the page keeps the record of frames it received on this connection that it keeps today; that is enough, and the code
already does exactly this for the old message. The lossless decoder dying is now listed as one more case, the test
contract and telemetry wrapper are named among what must change, and "forget" is said plainly to be the field removed
today, back with the rule that stops double sends. The proposal is ready for your decision; nothing was built or run.
