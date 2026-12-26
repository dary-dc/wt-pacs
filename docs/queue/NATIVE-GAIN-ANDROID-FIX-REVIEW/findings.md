# NATIVE-GAIN-ANDROID-FIX-REVIEW: findings (2026-12-26)

Reviewed blind: `claude/native-gain-android` at `527deebdb` (draft PR 890 into `claude/release-v0`), page
`docs/app/evidence/native-gain-android.md` §7–§8, Verdict and plain words; counted read rerun 51848643402 (rows in
`counted-rerun-51848643402/`). The reviewer wrote none of the work. Not merged (the row's rule). Fixtures as the page's
§6: one GitHub-hosted runner's Android 36 x86_64 emulator, WebView 162, the switch client as the shell user on
rtnetlink, 593 KiB random frames, no loss or shaping; behaviour and order only, no time is a phone's.

## Checked and held

* **Pre-registered.** §7 (protocol and predictions) is at `dd85ef535`, committed 20:59:36 UTC. The counted run
  51848643402 ran at `433f3b12b`, created 21:11:47 UTC (*source*: the Actions API). §7 at `527deebdb` differs from
  `dd85ef535` only by a commit pointer and the dry run's paragraph. Its rule, measures and predictions are unchanged.
* **The cut is one act on one clock in every arm** (read from the code, confirmed by the rows):
  * Every arm runs `lab/native-gain/cut.c` on the device. It stamps `CLOCK_MONOTONIC` and `CLOCK_REALTIME` just before
    the fork of `cmd wifi set-wifi-enabled ...` and just after it exits.
  * A Rust arm runs it as the client's `--switch` command. The client's rows' `clock` row is `CLOCK_MONOTONIC`, read
    next to its `Instant` origin (`lab/switch-client/src/main.rs` at `2448c66c7`; `rows.rs` says `Instant` reads that
    clock on Linux).
  * The page's driver runs the same binary by `adb shell`, aimed at a device realtime target. The binary sleeps
    (`clock_nanosleep`, absolute) until that target, so the adb call's delay now falls before the stamp.
  * The page's stamps are put on its clock by its two `clock` pairs. The two pairs of a try differ by 0.1–0.7 ms.
  * The 64 cuts all exit 0. `cmd wifi` takes 6.7–10.7 ms between the stamps. The return comes 11 999–12 005 ms after
    the loss.
* **Placed alike.** The loss came 899.4–900.9 ms after frame 7's ask in the page's arm, and 908.7–911.3 ms in the
  clients'. The clients' extra 10 ms lengthens their own loss: it works against the Rust arms, so the result is
  conservative (*derived*).
* **The rows are what the page says.** The 32 tries hold 8 rounds by 4 arms. The plan equals
  `random.Random(20261226)` sampling as `orders` does, and the order run equals the plan. No try is void: cellular was
  never up before the drop, every page started on Wi-Fi, every client exited 0.
* **Recomputed.** `native_gain.py read` of the committed rows gives the committed `read.jsonl` byte for byte. Its
  reading of the first run 51806019245 is also unchanged byte for byte.
  * `recompute.py` (here) works apart from `native_gain.py`, straight from the `.tsv`, `.cuts` and `tries.jsonl`. It
    gives every per-try loss and every paired difference, to within 1 ms of rounding: native −68 −64 −25 −209 −40 −28
    −109 −30, reconnect −104 −153 −47 −212 −37 −11 −115 −8, migrate −148 −177 −64 −191 −98 −88 −154 −62.
  * It gives the same medians (−52 / −75.5 / −123), the same counts (2, 4 and 4 of 8 at 100 ms or more) and the same
    §1 verdicts (tie / not decided / not decided).
  * It gives the same `seen` medians (page 310.5; native 289.6, reconnect 295.4, migrate 278.9). The gap across the cut
    equals the windowed longest gap in all 32 tries. *Measured* output: `recompute.out`.
* **The mechanism, from the page's events.** In 8 of 8 page tries the session closed 138–178 ms after the cut, a dial
  was made at once and failed within 5 ms, the web view's `change` went to `none` and then to cellular at 285–330 ms,
  and the dial was ready 11–34 ms later.
* **Tests.** `native_gain_test.py` passes, 15 tests. I added eight mutants of my own:
  * Caught: the page's stamps on `monotonic`, the offset's sign, the client's after-stamp, an early cut not voided, a
    failed cut kept, the placement rule applied to a fill.
  * Survived: the two in m1 and m2, plus one with no effect (the clock pairs' mean replaced by the first pair, which
    differs by under 1 ms).
* **Nothing outside the brief.** Since `1f6ab321c` the non-row changes are `cut.c`, `native_gain.py`, its test, the
  workflow, one line of `lab/session-survival/page.js` (`__wtpacsAsks`), the page and the line doc, plus the merge of
  `claude/release-v0`.
  * The workflow still runs on a push to its own branch only, with `contents: read`, actions pinned, and no secret.
  * The page's arm ran the branch's `client/`. The release tip's `client/transport` differs from it only in telemetry
    (`ended`, `mediaReads`, `boot`), not in when it dials (*read from the diff*, not run).
* **CI.** The gate is green on `527deebdb` (run 51855143590). The merged tree's line docs are within 12 288 bytes.

## Blocker

None.

## Minors (no fix row of their own; for the gathering row)

* **m1. A test gap that decides a quoted number.** Mutant: `longest_gap` without `a < end`. It survives the 15 tests.
  On these rows it moves reconnect's median from −75.5 to −56.5 and migrate's from −122.5 to −97.5, because the
  return's gap enters the loss's window. The verdicts are unchanged. The shipped code is right (the independent
  recompute agrees with it). The condition predates this fix.
* **m2. A void try is still paired, and no test says so.** Mutant: `if m:` in place of `if m and why is None:` in
  `read`. It survives. It has no effect here, since no try is void.
* **m3. A merge conflict with `claude/release-v0`.** `lab/session-survival/page.js` conflicts with `721de13b7` (the
  byte trigger `recycle` removed) at the options' head. To resolve: keep `JUMP` and drop `RECYCLE`, whose only use the
  release already removed.
* **m4. Wording.**
  * The Verdict says "about 0.05 s for the plain reconnect, a tie, and 0.08–0.12 s for reconnect and migrate". The
    first is the `native` arm, so name it by its arm.
  * §8's "the page dialled once" omits the failed dial made at the close, before any network (8 of 8).
  * §8 does not say in words that §7's prediction (a tie on every Rust arm) held for native only and was neither
    confirmed nor refuted for the other two. Also: all 24 differences fall on the Rust side (*derived*, not
    pre-registered).

ready to merge: claude/native-gain-android, 527deebdb (m3's conflict resolved at the merge)
