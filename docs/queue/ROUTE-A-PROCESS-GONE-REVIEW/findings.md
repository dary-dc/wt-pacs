# ROUTE-A-PROCESS-GONE-REVIEW: findings

Blind review, 2026-12-27, of `claude/route-a-process-gone` at `4003359539` (PR 1077 into `claude/app-docs-gather`), page
`docs/app/evidence/route-a-process-gone.md`. Read: the committed rows of runs 52161237666 and 52166268888, their relay logs
through the branch's own `gone_read.py`, run 52166268888's artifact `gone-android` (`logcat.txt`, `logcat-crash.txt`), the
four screenshots, the shells' diff. Nothing rerun. Merged tree (`claude/app-docs-gather` + the branch, scratch only):
`check_links.py`, `comment_budget.sh`, the line-doc size step.

## What holds (each checked against the rows)

* Page before rows: protocol `7bab70623` (19:07) precedes both counted runs (`67305c2da` 19:40, `af44e0d40` 20:22).
* 27 forced deaths happened, each proved (*measured*, rows): iOS fill and rest by the `WebContent` id gone and a new one
  after, with the shell's "content process terminated"; Android rest by both `sandboxed_process` ids gone and "crashed
  false"; app cause by a new app id on both; Android fill by "render process gone, crashed true" and `life` 0→1 (no id can
  show it: the renderer is born and dies inside the step, and the "before" id is a leftover that survives). Logcat agrees.
* Back: every recovered row's asked slice painted and equal to the kept one (1 after Android's fill, 18 otherwise).
* Memory cause: no id gone on either system, the page answering; iOS's "memory warning" event reached the app.
* Android re-sent 8, 4, 26 of 56 after the fill's death, 0 after rest and app (`gone_read.py` over the relay logs, recomputed).
* Shared arm: `carrier {"link":"close",…}` after each page death, followed by `Native.free` (`Carrier.kt` l. 44, *read*);
  `ringsNeverFreed` 2, 3, then 1 in a new process, 3 rounds.
* Mutants: iOS `WebContent` gone with no new one, `shown` null, the screenshot black; Android the home screen 15 s on, no
  app id after, and in the artifact's `logcat-crash.txt` l. 487: "Render process (7495)'s crash wasn't handled by all
  associated  webviews, triggering application crash." at 20:37:06, four seconds after the mutant row's start.
* Comment budget ok; `docs/lines/app.md` 12 288 bytes, at the limit.

## B1 (blocker): no iOS death happened in a fill

The page counts iOS "fill: ended 3 of 3" and the verdict and the Result rest "crash in the fill" on them. The relay logs
show every iOS fill kill after the wire was done and the cache full:

* Round 1 (`52161237666/ios-host-iOS-26-2-on-relay.log`): session 1 opened 1798401331.915, sent frame 0, "ended: the page
  closed" at 1798401338.426; session 2 (same page life: no termination event until 359.135) opened 339.581 and sent the
  other 55, the last at 356.598; the kill at 1798401358.979; session 3, after, sent 0. The page's words "On iOS round 1
  the relay had sent 1 frame when the page died and the new page took the other 55" are wrong: the page that took the 55
  was the one that died, 2.4 s after its last frame.
* Rounds 2 and 3: all 56 in session 1 before the kill, 0 after (as the page says).

So 0 of 3 iOS kills were in a fill: by the rows they are deaths at rest by `SIGSEGV`. The prediction "some of the fill's
last frames sent again" is untested on iOS, and "nothing sent twice" on iOS rests on full caches only. Cause in the driver:
`ios/gone.sh` waits for `kept` in `slice.json` (up to 120 s), which came 25 to 28 s after the page loaded.
**Fix:** force iOS's fill death while the relay still sends (the kill on the page life's first "to the page: frame" line,
or the shell's first picture, whichever first), §3's iOS cell amended before the run with the old words quoted, iOS rerun,
the table, the round-1 prose, the verdict and the line doc's figures corrected in place.

## M1: the shared ring's leak found, no fix row

The page measures one 16 MiB ring held per page life on the shared link and leaves it in *Open* and "Owed"; the file's
rule (*A problem found gets its action the same day*) asks for the fix row and its review. Appended here:
SHARED-RING-PER-PAGE-LIFE and its review.

## Minors

* m1. §3's fill row ("just after it showed a third of the way in" → "at its first picture … `crash=first`") and the iOS
  memory cell (`memory_pressure -S -l critical` on the Mac → UIKit's private memory warning) were rewritten at `67305c2da`
  after the tools' run was read, yet the page's head still says "its protocol before any row of a run was read". Say
  which cells changed, when, and quote the old words (*The runs* names the memory change, not the fill's).
* m2. The Android mutant's proof (the crash line above) is only in the workflow artifact, which expires; commit that
  excerpt beside the rows. `gone_read.py` prints the mutant's Android row `ended False` (the app id is sampled before the
  start): read the app id after the start, or say so in the reader.
* m3. "*measured* by the count": `ringsNeverFreed` is the shell's counter of rings opened (`MainActivity.kt` l. 181,
  `++rings`); it cannot show a ring freed or held. The leak is *read* (`mappings` held for the process); label it so,
  or measure the process's mappings.
* m4. `check_links.py` on the merged tree: a new unresolved path, `docs/app/evidence/route-a-process-gone.md:128`
  `` `carrier/src/android.rs` `` (it is `lab/viewer-shell/android/carrier/src/android.rs`); the Result says the link
  check passes.
* m5. Observed, not traced: on iOS round 1 the page closed its own socket after one frame and dialled again 1.2 s later,
  within one page life (sessions 1 and 2 above). Say it in the page as seen once, cause unread.

## Verdict

Not ready to merge: B1. Fix rows appended: ROUTE-A-PROCESS-GONE-FIX (B1, m1–m5) and its review; SHARED-RING-PER-PAGE-LIFE
(M1) and its review.
