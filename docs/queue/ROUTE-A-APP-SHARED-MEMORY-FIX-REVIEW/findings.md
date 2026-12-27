# ROUTE-A-APP-SHARED-MEMORY-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/route-a-app-shared-memory` at `a11f87362` (draft PR 1076,
the fix of `docs/queue/ROUTE-A-APP-SHARED-MEMORY-REVIEW/findings.md` B1 to B3, M1, m1 to m5), against the brief and
§Reviews of `docs/queue-measure-2026-12-22.md`.

## The review's rerun, registered before it runs (2026-12-27 22:25 UTC)

Workflow `.github/workflows/app-links-whole-app-fix-review.yml` on `claude/route-a-app-shared-memory-fix-review`
(the fix's tip plus that file only): the fix run's emulator, image and snapshot WebView steps unchanged, then

1. **With the check** (the fix's `Carrier.kt`): `journal:rubbish port:rubbish journal:probe-session port:probe-session`.
2. **Without the check** (`Carrier.kt`'s `onMessage` as at `bdd11dd8e`, `val text = message?.data ?: return`; the
   APK rebuilt, all else the same): `port:probe-session journal:probe-session`.
3. **Interleaved**: the two APKs installed in turn, with, without, with, without, each `journal:probe-session
   port:probe-session`.

**Predicted** (*theory*, from `WebMessageCompat.getData()`'s `checkType(TYPE_STRING)`, quoted in the earlier findings):
with the check, every probe-session visit alive, 12 `port:` notes, the fill 56 of 56 exact; without it, every
probe-session visit dies, `IllegalStateException: Wrong data accessor type detected` from `Carrier$1.onMessage` in its
crash buffer. Rubbish: 12 `port:` notes in each arm, the app alive. **Refuted** by any unchecked visit alive (then the
probe does not reach a session's carrier, and the fix's "alive with it" shows nothing), or any checked visit dead.

## The rerun (*measured*, run 52179395187 at `b6c16bba0`, 2026-12-27)

Fixtures: GitHub's `ubuntu-24.04` runner, API 36 x86_64 emulator (`google_apis`, `BE2A.250530.026.F3`), the snapshot's
WebView 162.0.8232.0, series `dbts_a1` (56 frames, 67 815 143 bytes). The two APKs differ by `Carrier.kt` alone
(`unguarded.txt`, `apks.sha256`). Rows: `docs/app/evidence/app-links-in-the-whole-app/fix-review-52179395187/` on
`claude/route-a-app-shared-memory-fix-review` (`4bef0216c`). Behaviour only; no time quoted.

* **Without the check: the app died in 6 of 6 probe-session visits**, 3 `journal`, 3 `port`, each with
  `java.lang.IllegalStateException: Wrong data accessor type detected. ArrayBuffer expected, but got String` at
  `net.wtpacs.viewershell.Carrier$1.onMessage(Carrier.kt:23)` on the main thread (`crash.txt`), 12 `port:` notes before.
* **With the check: alive in 6 of 6**, same pid at start and end, no crash line, 12 `port:` notes each. In round 1 both
  fills 56 of 56 exact, proved `journal` and `port`. In round 2's four, no frame was carried: the carrier's handshake
  refused the server's certificate (`invalid peer certificate`, 7 closes a visit). *Cause* (read from `links.sh`): the
  cert is made only when the APK is built and baked into it; rebuilding the unguarded APK made a new one, so the
  reinstalled guarded APK held the old. The review's harness, not the fix; those four show the app alive with a buffer
  on a session's port whose session failed, nothing about a live one. With the fix's own run 52176005281: 4 of 4 live
  probe-session visits alive and exact, 6 of 6 without the check dead (plus the earlier review's 2 of 2).
* **Rubbish, with the check**: 12 `port:` notes in each arm (`not a JSON object` ×4, `unknown`, five give-backs
  refused, two dials with no port), the app alive; `port` 56 of 56 exact; `journal` the page broke itself on its own
  journal (`frame 9`/`frame 4` errors), as the page says. The fix's rows give the same 12 in both rubbish visits.

## Read against the code and the rows

* **B2** closed. `Carrier.onMessage` returns on `message?.type != TYPE_STRING` before `data`: one line where the defect
  is; the callback stays registered after `close()`, so the probe does reach it (the deaths show it). `MainActivity`
  (the whole app's) already read `data` inside `runCatching`; the lab shell's dial now reads `url` with `optString` (m5).
* **B1** closed. `rubbish` posts the junk as `viewerApp` resolves; 12 notes read from the rows in every rubbish and
  probe visit of both runs.
* **B3** closed. `page-kept-whole.md` §1 and the evidence page's gap line corrected in place, quoting the review's
  mutant's exception as measured; the Results' rubbish row, the verdict and the plain words match the rows.
* **M1**'s cause checked against the held visit's rows (run 52176005281): four `wt-pacs/1` handshakes; server bursts
  start at seconds 0–1, 4, 9–10 and 20–21 of the visit, 4, 5 and 11 s apart in one-second bins, near `watch`'s 3, 6 and 12 s of quiet (3 s doubled)
  (`downloader.js` `deadlines.stallMs`, `quietMs *= 2`); the first three bursts 15.8, 16.1 and 16.1 MB of UDP, each
  about one 15 MiB window and overhead; 119 114 688 / 67 815 143 = 1.756 recomputed. *Derived*, consistent with the
  rows. Its action is the appended PAGE-REDIALS-ON-A-FULL-MEMORY and its review: an action, per §Rules.
* **m1** rechecked: a `journal` fill row given `postedArrays` 5 is not proved; with the clause removed it is (mutant).
* Nothing outside the brief changed (workflow step, `Lab.kt`, `carried.py`, `links.sh`, two Kotlin lines, the docs).
  Merged onto `claude/app-docs-gather` in a scratch tree: no conflict, line docs within 12 288 bytes, comment budget
  ok. `scripts/gate.sh --quick` stops at its prerequisites here (`client/transport/wasm/pkg` absent; nothing
  installed): CI's gate does not run on a PR into this base.

## Minors (none blocks)

* m1. The verdict (evidence page, *Verdict*) says rubbish "on a session's port is noted and dropped": `Carrier` drops
  a non-text message without a note, and a session's port saw one buffer only, no malformed text; README's A row's
  "on its ports" reads the same way. Wording: "a buffer on a session's port is dropped".
* m2. `links.sh` bakes the server's cert into the APK when it builds it: an APK reused across calls fails every
  handshake (seen above). No visit of the protocol reuses one; a trap for the next rerun that does.

Ready to merge: claude/route-a-app-shared-memory, a11f87362.

In plain words: the fix does what it says. A page that sends the app one piece of binary data on a session's channel
killed the app every time without the fix (six of six on the emulator) and never with it; the bad-input test now
reaches the app and the app ignores what it should. The wasted bytes in the stalled visit come from the page's own
three-second "is the link dead?" timer, as the fix explained, and a row is queued to see whether real use triggers it.
