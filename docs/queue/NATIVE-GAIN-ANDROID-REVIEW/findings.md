# NATIVE-GAIN-ANDROID-REVIEW: findings (2026-12-25)

Reviewed blind: `claude/native-gain-android` at `1f6ab321c` (draft PR 890 into `claude/release-v0`), page
`docs/app/evidence/native-gain-android.md`, counted run 51806019245 (rows in `counted-51806019245/`). The reviewer
wrote none of the work. Not merged (the row's rule). Fixtures as the page's §6: one GitHub-hosted runner's
Android 36 x86_64 emulator, WebView 162, the switch client as the shell user on rtnetlink; behaviour only.

## Checked and held

* **Pre-registered.** §1–§5 at `0af154c22` (committed 15:01:41 UTC) are unchanged at `1f6ab321c` (the only hunk
  after them replaces "Results: not yet run"). The dry run 51803807421 ran at `0af154c22`; the counted run at
  `bc98044c4`, created 15:19:13 UTC, after it.
* **The rows are what the page says.** `tries.jsonl` holds the plan and 64 tries (8 rounds x 4 arms x 2 cycles), none
  void; `rows/` holds the 48 Rust tries' files.
* **Recomputed.** `native_gain.py read` on the committed rows gives `read.jsonl` byte for byte. Written apart from
  it, `recompute.py` (here) gives the same loss per try, and so every paired difference and range in §Results.
  Under §1's rule (6 of 8, 100 ms), every verdict in the table follows from those differences. *Measured* output is
  in `recompute.out`.
* **The page's arm is the release's tip.** The branch starts at `851d5130c`. No `client/` or `server/` file differs
  between `851d5130c` and `bc98044c4`; only `lab/session-survival/page.js` gains `jump=`. `claude/release-v0` moved to
  `9c7399ff8` at 17:11 UTC (PR 854), after the run ended at 16:16. That move changes the client's telemetry (an
  `ended` message, `breaks`, `mediaReads`), not when it dials (*read from the diff*, not run).
* **At its best.** `variant=built` takes the shipped deadlines (`stallMs: 3000`). `change=redial` is a lab option the
  product does not ship; it is the fix PAGE-DIALS-AT-CHANGE now owns. The page's "at its best" rests on the wake's
  rerun, which had no kept-session case. That holds for the 13 prompt closes only (minor m3).
* **The mechanism of the 3 kept sessions.** The page's own events show it in fill rounds 0 and 1 and read round 3.
  Cellular was seen at 310–358 ms, no dial followed, and the close came at 3101, 3129 and 1059 ms.
* **The workflow.** It runs on a push to its own branch only, with `permissions: contents: read`, actions pinned by
  commit, and no secret.
* **Tests.** `native_gain_test.py` passes (11 tests).

## Blocker

**B1. The residual "about 0.1 s" and its cause are not shown; the read's loss favours the Rust arms by where the cut
fell.** This is the row's own question once PAGE-DIALS-AT-CHANGE lands.

* The cut is not the same act in every arm. The Rust client stamps `switch` on its own clock and runs `cmd wifi`
  itself on the device; that command exits 14–49 ms later. The page's driver stamps the page's clock over DevTools, and
  only then runs `adb shell cmd wifi ...` from the runner (`native_gain.py` `page_try`). The page's stamp therefore
  comes before a host-to-device adb call that the Rust arms do not pay.
* Measured from each arm's own stamp: the web view's `change` to `none` came 195–267 ms after it (median 224). The
  kernel's `del_route` came 126–232 ms after the client's (median 160).
* The page's "~35 ms later" for cellular (331 against 294, medians) lies inside that unknown offset. The rows cannot
  separate the web view's lateness from the adb call.
* *Theory:* an app's Rust client would hear the change from `ConnectivityManager`, as the web view does, not from
  rtnetlink. So the "kernel's word first" half of the gain may not exist for an app. Yet the Verdict states it and the
  plain words say it ("Android tells it about the new network a little sooner").
* In a read, the measure (the longest arrival gap less the pace) counts the time from frame 7's arrival to the cut.
  The page's cut came 5–74 ms later after its last ask than the clients' did, by its own stamps. That is the pace drift
  §Results names, before any adb delay. The bias favours the Rust arms.
* *Derived* (`recompute.out`): with the cut's place equalised, the not-pre-registered "loss plus jump" count goes from
  6/6/7 of 8 to 4/5/6. The pre-registered read-loss verdicts stay "not decided". The fill's loss is not biased this way:
  arrivals are continuous up to the cut.
* **Fix:** NATIVE-GAIN-ANDROID-FIX (appended). Make the cut the same act on one clock in every arm, placed at the same
  point of each arm's own pace. Rerun the read cycle, interleaved, before any rerun is counted. Correct the Verdict,
  the Result and the plain words in place, as `docs/adr/disk-access.md` §2 does.

## Minors (no fix row of their own; for the gathering row)

* **m1. A test gap that decides a result.** Mutant: `longest_gap` without `b > start`. It survives the 11 tests. On
  the counted rows it turns every "back" verdict to "not decided" and moves the Rust "back" range to 136–246. That one
  test is folded into B1's fix. A second survivor: the 100 ms band's edge (`<= -TIE_MS` made `< -TIE_MS - 1`) is
  untested. No counted difference sits on the edge.
* **m2. The return tested a no-op for the page.** The emulator keeps cellular up, so the page never re-dialled and the
  "page shorter" at the return compares nothing with a move. The emulator pilot of 12-22 and this dry run had both shown
  it before the counted run. "Refuted at the return" in the Result overstates it. §Results says so.
* **m3. Numbers that disagree within the page.** The Verdict has "a 2 ms handshake against 15–20" and §Results has
  "13–28". The rows give the page's dial-ready 13–27 ms after its `change`, and the Rust ready 0–3 ms after its
  (§Results says 1–3). "In 13 the session closed 0.2 s after the drop": the rows give 214–372 ms. "At its best"
  covers the prompt closes only (above).

## Ready to merge

Not merged (the row's rule). Not ready to merge until B1's fix row and its review end. Fix rows:
NATIVE-GAIN-ANDROID-FIX and NATIVE-GAIN-ANDROID-FIX-REVIEW.

## For the owner, in plain words

The numbers on this page are what its raw rows give: I recomputed every one of them, and the page was written down before the
run. It is also true that in 3 of 16 Wi-Fi cuts the page waited 1 to 3 seconds on a dead connection, which its fix
row will remove. What is not yet shown is the other tenth of a second. The test cut Wi-Fi for the page from the runner
through one more command than for our Rust client, and a reader stepping through frames had the cut land a little
later for the page. Both favour our client by tens of milliseconds, about the size of the difference claimed. The fix
row cuts Wi-Fi the same way for every arm and reruns that part. Until then, read "Android tells our client sooner"
as unproven.
