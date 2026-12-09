# US-ELEMENT-PHONE-CELL-REVIEW

state: done
started: 2026-12-09 03:26 UTC
heartbeat: 2026-12-09 03:47 UTC
by: tscUYXvc
outputs: claude/us-element-play e604e9bfc (B1's fix and four claims in read.test.mjs), c1e383ac8 (docs/lines/codecs.md); findings below. No PR, nothing merged.
## Resume
2026-12-09 03:26 UTC: claimed. Next: read US-ELEMENT-PHONE-CELL's outputs on claude/us-element-play (f1d83caad and its commits), docs/design/us-element-play.md's protocol, docs/agents/reviews.md; re-run read.test.mjs, mutate, re-read the dry rows, check the card commands and the phone-time derivation.
2026-12-09 03:28 UTC: read the six commits (race.mjs, read.mjs, read.test.mjs, README §The phone, the dry rows); read.test.mjs green at f1d83caad; plants checked against client/view/clock.js and element.js (each anchor occurs once; E's series is G 8, so frame 7 is its group's last). Candidate blocker: read.mjs caught() ignores row.hidden, so a hidden planted row can read "caught" for the wrong reason. Next: mutants of the scorer, a failing test for the hidden row, the fix on claude/us-element-play.
2026-12-09 03:28 UTC: B1 fixed on claude/us-element-play e604e9bfc (three failing tests first, then the fix; its two mutants killed, and the seek-arm mutant that survived before). Gate --quick running on e604e9bfc. Next: the gate's result, the findings and the result.
2026-12-09 03:37 UTC: findings drafted (B1 fixed; M1 fixed; M2-M5 minor, left). Gate --quick re-running on e604e9bfc (first try stopped on this container's missing python xxhash, installed). Next: the gate's result, then state done.
2026-12-09 03:47 UTC: done. Gate --quick green on e604e9bfc (exit 0; skips as the build's: the ingests' compare, the viewer's cross-codec arm and Firefox, the web host's check). Nothing left to resume.

## Findings

Read: the six commits of US-ELEMENT-PHONE-CELL on `claude/us-element-play` (`38727f37d` to `f1d83caad`), `client/view/clock.js` and
`element.js` at `f1d83caad`, `docs/queue/US-ELEMENT-BUILD.md`, `docs/queue/PHONE-ROUND-SITTING-2.md`. Re-run: `read.test.mjs`; the
planted reads of the dry rows; eleven mutants of the scorer; the gate `--quick` on the fix.

* **B1, blocker, fixed here** (`e604e9bfc`): `read.mjs`'s `caught()` read hidden rows. A planted row whose page was ever hidden could
  read "caught" for the wrong reason (a hidden page stops its rendering steps and frame callbacks, so ours look late and the
  element's frame 7 looks absent), and a hidden clean row could lower the slow plant's baseline. The README promised the
  opposite ("a hidden row ... is reported as such, not read past"), and a hidden page is exactly how sitting 2 lost a cell
  (`PHONE-ROUND-SITTING-2.md`, cell M's void start: a restored tab in front after a force-stop). Fix: a hidden row is void in
  the planted check (never caught, line "hidden: void") and is left out of the clean baseline. Three tests failed first, pass
  after; the fix's two mutants (no void of the planted row; hidden clean rows in the baseline) killed. The dry rows read as before
  (slow and drop7 caught on every row).
* **M1, minor, fixed with B1**: the slow plant is read on our arms only since `5d37739a2`, but no test held it (the mutant back to
  `r.arm !== "E"`, admitting the seek arm D, survived). One claim added; it now kills that mutant.
* **M2, minor, left**: three mutants of the scorer survive, all test gaps on code that reads right: drop7's loops cut to the
  set's count; the slow baseline filtered by arm; errored clean rows left out of it. None changes a result on the card's commands
  (one arm, one set, per plant).
* **M3, minor, left**: each restart (`am start ... about:blank`) adds a tab beside the ones Chrome restores after a force-stop,
  so about 28 tabs accumulate over the sitting (unloaded, sitting 2 says, so cheap); the hidden flag now voids a run where one comes
  to the front. Closing every other tab at connect would remove the risk; not needed for the cell to count.
* **M4, minor, left**: the decoder column says "none named" when Chrome decodes in its own process (its software AV1 decoder
  logs no `c2.` name): an O-hw row reading "none named" is software in practice, not hardware. The README's "an O-hw row whose
  decoder is not hardware is reported as such" is the column, not a flag: the reader of the sitting checks it by eye.
* **M5, theory**: if our clean loops 2-3 are already below about 15 % on time on the phone, the slow plant cannot cost 15 points and
  reads MISSED: the cell then does not count. Fail-safe (no false pass), named so it is not read as a scorer fault.
* **Checked, right**: each plant's anchor occurs once in its module (`const start = now();` in `Clock.tick`, where `i` is the
  tick's frame index; the fragment push in `ElementPlayer.take`); E's series is G 8 (`series.sh`), so frame 7 is its group's last
  and its absence breaks no later frame; the video is muted (`element-page.js`), so the phone's autoplay rule does not stop arm
  E, which the dry run (launched with the autoplay switch) could not show; the device log's clock and `wallStart`/`wallEnd` are
  both the phone's; 24 runs is 4 default arms x 2 mirrored x 3 rounds; the phone time, about 1 h 50 min, is derived from
  US-ELEMENT-BUILD's 35 min headless for 8 runs (4.4 min a run) times 24, plus four one-fixture plant runs: labelled derived,
  and right as derived.
* **Not checkable here**: Playwright's `connectOverCDP` against the phone's Chrome (new tab, request routing, cache clearing):
  the dry run used a local Chromium. A plant never served voids its row, so a routing failure on the phone shows as an error,
  not a false pass.

Fixtures and limits: one 4-core cloud container, Node 22, the reader's unit tests and the build's dry rows (one synthetic ramp,
160 x 120, 24 frames, headless Chromium); no phone, no real clip run, nothing measured by this review.

**Verdict**: no blocker open after the fix. The cell may go on the run card (that is the card's row, not this one).

**For the owner, in plain words.** The phone test that races the browser's own video player against ours was checked line by
line. One real hole was found and closed: if the phone's screen showed another tab for a moment, the check that our test can
catch a deliberately planted fault would have passed for the wrong reason (a page in the background stops drawing, which looks
like the fault). Now such a run is thrown out, as the instructions already said. The rest reads right: the planted faults hit
the right lines of code, the timing is about two hours with rests, and nothing here needs a decision from you.
