
## Fix re-review (SIMPLIFY-BUILD-SETTINGS-FIX-REVIEW, 2026-12-03, a session that wrote neither this PR nor its fix)

**Read:** the resolution alone (the PR was reviewed on 12-02): the diff from `claude/eval-release` `ca3383225` (unchanged since the fix) to this branch's head `ef564612b`, 33 files, +220 −401; a local `--no-ff` merge has exactly this tree.

* **The tip's features kept.** The one view (no `view=page` path, `dialled`, the cine on the worker's timer), window v0 (`keepAhead`, `decodeFirst`, `#parts`, `windowOrder`), the three deliveries (`?delivery=view|exact|level`, the level series' digests in `htj2k.js`), the metrics panel (`?metrics=1`), the WebSocket client (`ws`, chosen in `head.js`, untouched), `?fill=0`, `?overlay=1`, the lab's `refuseWebCodecs`: each still read where it was, none touched by the diff but for a signature that lost `preview`/`ascending`.
* **The removals are behaviour-preserving at their defaults (derived, read line by line):** `serveWant`'s wait becomes `head === min(wanted)`, the old test at `waitAhead` 1; `runEnd` without `span` is the old loop at `span` 0; `ask()` is the old `refill: "head"`; the ring size is the old default; the opening run is the old `openingAsk` default, and `adopt()` now arms `watch()` for it (a mutant of the fix kills its absence).
* **No setting the README, the demo or the tip's switches use is lost:** every URL setting in `README.md` and `client/README.md` (`autorun`, `transport`, `fill`, `metrics`, `overlay`, `delivery`, `window`, `opts` with `refuseWebCodecs` or `cache`) is read by code the diff leaves as it was (`client/viewer/head.js`, the page's `q.get` lines, `delivered`), and none is in `levers.js`'s `REMOVED`. A `git grep` of the merged tree finds the removed names only in `levers.js`'s refusal list and its test, the transport's own `wireBuffers` ring option (a different layer, kept), and the docs that record the removal.
* **The one change of behaviour, intended (PR §What goes):** an AV1 payload over 10 bits goes to dav1d alone, WebCodecs not tried; the release's optimal-quality series are ≤ 10 bits by the owner's rule.

**Blockers: none.**

**Nits, fixed in a follow-up commit on `claude/eval-release` after the merge (both were on the PR before the fix, not from the resolution):** n1, `client/README.md` §The AV1 decode item 4 still said a deeper payload *tries WebCodecs* first, and cited "the `optimal:` cases"; now says dav1d alone, its depth named. n2, `consumer.js` kept the comment of the removed `#onPreview` above `#onError`; removed. **Left:** `decoder.test.mjs`'s AV1 case still passes `optimal: true`, a key nothing reads now (harmless); the lab pages the fix's §Noted lists.

**Gate on the merged tree `0255f610c` (measured): GATE OK in 835 s**, the decoders rebuilt in Docker and equal to their pins. Skipped by name, as in the fix's run: the ingest builds and what needs them, lavapipe and Xvfb, the stacks end to end (fixtures not fetched), the cross-codec arm and Firefox, nginx. After the nits' commit `a091d5244` (two doc lines, one comment): the comment budget, the link check and `consumer.test.mjs` re-run, green. Log: `gate.txt` beside this file.

**Merged** into `claude/eval-release` at `0255f610c` by this row, `--no-ff`, under the week's rule (reviewed by a session that wrote none of it, no blocker open, gate green on the merged tree, PR 450 not yet merged into `main`).

**Fixtures and limits:** the gate's own (the contract's synthetic frames, the smoke bundle, headless Chromium on SwiftShader, one cloud container); no DBT, ultrasound clip, phone, link or Firefox here. Not timed again: the fix's 20 interleaved rounds against the same tip (a tie) stand, the merged tree being byte-identical to the one it timed.

**In plain words.** This PR deletes old experiment switches that the release no longer needs. Someone else had already combined it with the current release; I re-read only that combination, checked that every switch the demo and the instructions use still works, ran the whole test gate on the result, and merged it. Two leftover sentences describing the deleted code were corrected. Nothing for the owner to decide.
