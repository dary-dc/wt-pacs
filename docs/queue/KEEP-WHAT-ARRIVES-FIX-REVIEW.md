state: done
started: 2026-12-10 23:11 UTC
heartbeat: 2026-12-10 23:11 UTC
by: xqigSodA
outputs: findings here (no blocker; one new minor, m2); docs/lines/client.md one entry; nothing built, no product code, no branch, no PR, nothing run against the host
## Resume
2026-12-10 23:11 UTC: claimed (docs/queue-2026-12-09.md: nothing takeable, H3-ASK-FILL-RUN-REVIEW's need is blocked not done, TCP-WAYS-RUN waits on HOST-LOCK; this file's first due row, its input settled at 22:51). Next: read the fix's diff against the review, re-run stray.ts and the mutant, write findings here.
2026-12-10 23:11 UTC: done. Nothing to resume.

## Result

Blind review of KEEP-WHAT-ARRIVES-FIX (`0cf6c9cf1`) against `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`. Fixtures and limits:
the page's diff `ed51cff91~1..0cf6c9cf1` read whole; code read at `claude/release-v0` `62a084283` (its `client/` identical to
`95c78e0e9`, `git diff --stat` empty); node 22.23.5 in this container, no browser, no link, no phone, no timing. Labels:
**read**, **measured** (here), **derived**.

* **Nothing else changed**: the page gains 41 lines and loses none; every addition is a dated "Corrected ... (KEEP-WHAT-ARRIVES-FIX,
  <finding>)" line under the text it narrows, the old text kept (**read**, the diff). The commit's other files are the fix's
  status file, `docs/lines/client.md` (one entry) and `DONE.log`.
* **B1 closed.** The mechanism re-checked: `FrameSession.deliver` settles a waiter or the current fill's `pending` by index,
  never by stream (**read**, `frame-session.ts` l. 148-155); the review's `stray.ts` re-run on `62a084283` prints
  `new run:1 | ask:5` (**measured**, the review's output reproduced). Every place B1 named carries its narrowing: §1 rows 3 and 4
  (one correction after the table), §3 "never asked again", §3 "lands once instead of twice", and the plain words. No added line
  says a re-requested frame is dropped or that keeping strays saves a crossing already re-requested; the unmeasured share is said
  **not measured** in §1, §3 and the plain words.
* **m1 closed**: §1's "Checked" and §3's test sentence corrected. The mutant re-applied to `landed` (`mutant.diff`'s line, at
  l. 297 of `62a084283`): `downloader.test.mjs` passes whole, `# pass 1 # fail 0`, as unmutated (**measured**).
* **n1 closed**: 268.4 / 7.38 = 36.4, 268.4 / 6.45 = 41.6 (**derived**, re-computed). **n2, n3, n4 closed**, each the review's words.
* **m2 (new, minor)**: two lines of §1 carry B1's unnarrowed claim and no correction: the **Fill mode** bullet ("what lands after
  it is dropped"; l. 53) and table row 5, the keep part ("after: dropped the same way"; l. 29). Both are the claim the
  correction after the table narrows, and row 5 points at rows 3 and 4, so a reader of §1 meets the narrowing within a screen;
  the RANKED-DEEP-CAUSE frames the bullet calls "dropped" are of the old run at a far jump, which the new want need not name, so
  that clause may stand. Not a blocker; a dated line under each would make the page whole.

No blocker open: KEEP-WHAT-ARRIVES's fix loop ends here.

**For the owner**: the correction is right and complete where it matters. Today, when you jump, a frame the server had already
sent is thrown away only if it arrives before the browser has asked for it again; after that, the late copy is the one used
and the second copy is the waste. Either way the frame crosses the link twice. So the earlier idea, keeping late frames in the
cache, would only save a download for frames that land in that short gap, and nobody has counted how many do. Two sentences in
the page's first section still state the old, broader rule without a correction beneath them, but the correction sits just
above them. Nothing to decide.
