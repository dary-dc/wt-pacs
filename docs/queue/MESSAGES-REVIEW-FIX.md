state: done
started: 2026-12-10 18:21 UTC
heartbeat: 2026-12-10 18:24 UTC
by: JJFDX1PH
outputs: claude/messages-review bb86803d9 (docs/design/api-v0.md §9 corrected in place; docs/lines/client.md); no PR, nothing merged
## Resume
2026-12-10 18:21 UTC: claimed (queue-2026-12-09.md: HOST-OUTAGE running, its other due rows wait on needs, H3-/TCP- rows not before 18:30, RANKED-DEEP-CAUSE-FIX 18:45; queue-client-2026-12-09.md: this row first due).
2026-12-10 18:24 UTC: done. B1, B2, m1-m5 corrected in §9 of claude/messages-review, each with a dated line, old text kept or quoted; the review's probe re-run on the tip (same output as jump-out.txt); check_links.py 0 unresolved, check_personal_paths.sh clean. Nothing to resume; next: MESSAGES-REVIEW-FIX-REVIEW.
## Result

**Changed**, `claude/messages-review` `ffe73644c..bb86803d9`, `docs/design/api-v0.md` §9 only (and the line doc), each change a dated
*Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, …)* line, the old text kept or quoted:
- **B1**: the old jump diagram kept, a corrected one beneath it, read from `downloader.js` `serveWant`, `landed`, `ask`, `forgetEnded`:
  only frames no record covers are asked (with the ended run's records standing, the head); the head's release finds `wanted` empty and
  sends nothing; on the head's landing `forgetEnded` drops the ended run, then one `stream_frames` if the unsent want ascends `askDepth`
  or more from its head, else asks `askDepth` owed at a time. **Measured** order: the review's `jump.mjs` re-run here, output equal to
  `jump-out.txt` (asc: `ask 20 | head 20 | land 20 | run 21-39`; alt: asks only). M9 checked: its deletion list stands; the hold-and-release
  re-issues a run only for an ask that comes while a run's remainder stays wanted (`askFor`); which product path reaches that is not traced (**read**).
- **B2**: every `stats()` reader named, found by search: the review's six plus `client/contract/dispatch-rig.ts` (730, 1515, 1651) and
  `downloader-rig.ts:39` into `clauses.ts`'s `inFlight` checks, which the review did not list; the route counts said **moved**, not kept.
- **m1** open diagram (pixel-port at `start`, renderer and reply unordered); **m2** close diagram (reply before `closed`); **m3** in M5 and M6;
  **m5** `?ask=frame:N` sent by no client. **m4** taken with one correction to the review: `fake-transport.ts` and `worker-fake.ts` hold no
  `endStream` stub (their `endStreams` is `serverClose`'s flag); the stubs are in `window.test.mjs`, `r3_arm.test.mjs` (and `r3_arm.sh`),
  `downloader.test.mjs` (ten), plus `wire.ts`'s op and `common/fod`'s round-trip test.

**Fixtures and limits**: a reading of `claude/release-v0` `95c78e0e9`'s code (unchanged under the branch); one probe in Node with a fake
transport (40 frames, G 1, `askDepth` 4, frames 0-2 held, decode off), so the message order is measured and nothing about time; readers
found by searching `client/` and `lab/` only; no gate on any deletion; `check_links.py` 0 unresolved, `check_personal_paths.sh` clean; nothing built.

**For the owner, in plain words**: the page listing the viewer's messages had two drawings and one cost wrong, now fixed where they stand.
After a jump the viewer asks only for the slice you jumped to; once it arrives, it asks for the rest, as one continuous download if the
rest runs upward, otherwise a few slices at a time. And folding three lab-only replies into the metrics answer would touch more lab tools
than the page said (the viewer check, the survival lab, the contract tests among them), and would move, not keep, the per-route counts.
Neither changes the list of candidates or what you are asked to decide.
