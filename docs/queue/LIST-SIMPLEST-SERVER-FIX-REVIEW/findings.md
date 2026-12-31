# LIST-SIMPLEST-SERVER-FIX-REVIEW: findings

Blind review, 2026-12-31, of `docs/queue/LIST-SIMPLEST-SERVER/page.md` as corrected by LIST-SIMPLEST-SERVER-FIX (ledger
`d38a9b7c19`) against the page before it (`2f1f24df4f`) and the eight findings of
[`LIST-SIMPLEST-SERVER-REVIEW/findings.md`](../LIST-SIMPLEST-SERVER-REVIEW/findings.md), by a session that wrote none of
the page, its review or its fix. Fixtures: the code at `claude/ordered-list` `2b7c5af0da` (**read**); the page's model rows
`model/rows.jsonl` (4 608 rows, unchanged by the fix), queried again in a cloud container for counts only, never a time;
RFC 9000 as published (**sourced**). Nothing built or run on a link; no phone, browser or lab host.

## Nothing else changed

`git diff 2f1f24df4f d38a9b7c19 -- docs/queue/LIST-SIMPLEST-SERVER/` touches `page.md` only (`model/` untouched), in
eleven hunks: the dated correction note, and each of the others maps to one of B1, m1–m7 below. No other sentence moved.

## Each finding

* **B1 · closed.** §2.1 has a lines column for ways 0, 1, 2, 3a, 3b, 7 (4–6 marked theory, not counted); §5 and *For the
  owner* restate the choice: 3a ≈ 7 server / ≈ 3 page with `landedHere` gone, way 7 ≈ 14 / ≈ 11 keeping it, so 7 is about
  15 lines and one field more (derived: (14 + 11) − (7 + 3) = 15). The **read** counts redone by function at `2b7c5af0da`:
  `planner.rs` `written` with its doc line 2 (l. 61–62), its init 1 (l. 73), the mark in `next` 3 (l. 114–116), the filter
  in `list_step` 1 (l. 171): 7; `decide`'s `Command::Frame` arm l. 148–164: 17; `frame_in_range` l. 193–199: 7;
  `list_frames` l. 202–222: 21. `downloader.js` `landedHere` 2 (l. 610–611), in `arrived` 2 (l. 255–256), in `sendList`
  2 (l. 615–616): 6; `askFor` 11 without its comment (l. 551–562); `requestOnce` with `onWire` 10 (l. 540–549). All match.
  The theory counts (ways 0, 2, 3a, 3b, 7) are consistent with these and with each other; they are estimates, labelled so.
* **m1 · closed.** "1 to 5" in §2.1, §5, *For the owner* and the row's Result (`docs/queue/LIST-SIMPLEST-SERVER.md`); no
  "1 to 4" left. Rows: 3a (`leftout`) without loss writes 5 frames twice at c725 AWAY-BACK-100, sight lag 10 and 50,
  ack delay 0, 1.336 bytes per byte needed; AWAY-BACK's range is 1.067 to 1.336.
* **m2 · closed.** c725's cell is "≤ 2 frames": ⌈4.2 ÷ 2.14⌉ = 2 (derived), the same rule as r40's ⌈2.3 ÷ 2.14⌉ = 2.
* **m3 · closed.** The pseudocode's page: "as today, when the want changes but by landing", as spec §3.2 and
  `downloader.js` `sendList`'s doc line say.
* **m4 · closed.** The proposed spec lines name §2 rule 1 (*Order*), whose draft-7 text is quoted as written in
  `LIST-DESIGN/page.md` l. 22, and §4's `asks.rs` as 86 lines before its tests (**read**: `#[cfg(test)]` at l. 87).
* **m5 · closed.** The no-fix sentence cites the build with `request_frame` (`sendList` → `askFor`, l. 615, **read**) and
  says §2.2's column 1 is way 1 without it.
* **m6 · closed** (theory, argued): a frame seen past a missing one and then lost has a number over the count, so it waits
  for the missing one; a wait, not twice. Sound under way 6's own rule.
* **m7 · closed.** The quote is verbatim, RFC 9000 §13.2 (body, before §13.2.1): "When sending a packet for any reason, an
  endpoint SHOULD attempt to include an ACK frame if one has not been sent recently." Way 2's 11 and 3b's 6 to 8 are
  labelled the model's ack order; rows: way 2 (`acked`) 11 never-come visits at sight lag 0 and 11 at 10, 3b
  (`leftout-acked`) 8 and 6, all with loss and ack delay 25 ms only.

## Minor (does not block; for the gathering row)

* **n1 · pre-existing, wording.** §2.1's 3a cell says twice "None in the other 9 cells (model)". Without loss, 3a also
  writes 5 frames twice in TURN-CLOCK at c725 and c725q (1.179 bytes per byte needed), but way 7 (`forget`) and today's
  build (`T`) write the same 5 at the same cost there: the evicted frames' returns, not a cost of 3a. Say "none beyond way
  7's". Not in the fix's brief; no count or choice moves.

## Verdict

**Holds.** B1 and m1–m7 are closed against the code, rows and source they cite; the line counts redone by function agree;
nothing else on the page changed. No blocker, nothing for the owner beyond the choice the page already leaves them.

## For the owner

The earlier review asked the page to say, for each way of remembering frames, how much code it costs, because the choice
between the two good ways was said to rest on that. It now does, and the counts I could check against today's code are
right. The short form: "ticks that a newer list clears" (3a) is about ten lines and removes six lines the page uses today to
remember what landed; "forget" (way 7) is about twenty-five lines, keeps those six, and adds a field to the list. What 3a
gives up is unchanged: if you jump away and back while a big frame is still travelling, up to five such frames may be sent
twice. The other seven corrections are small (a count, a rounding, a quotation) and none changes the answer.
