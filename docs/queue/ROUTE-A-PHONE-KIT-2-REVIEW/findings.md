# ROUTE-A-PHONE-KIT-2-REVIEW: findings

Blind review, 2026-12-28, of `claude/route-a-phone-kit-2` at `a3b295fe9` (draft PR 1083 into `claude/app-docs-gather`):
`docs/app/evidence/links-on-a-phone.md`, `lab/page-whole/phone/`, `.github/workflows/route-a-phone-kit-2.yml`, the app's
`Lab.kt`/`MainActivity.kt`, and the dry runs' committed rows. The reviewer wrote none of it. Nothing was run on a phone or
an emulator here; every check is a read of the code and of the committed rows, or a test rerun in this container.

**Verdict: not ready to merge.** Two blockers, two majors, three minors. Fix rows ROUTE-A-PHONE-KIT-2-FIX and its review are
appended to the queue.

## What holds

* **The protocol before any run.** `c2fb9f9f4` (21:45 UTC 12-27) holds the protocol; the first dry run is after it, and no
  counted (phone) run has happened yet.
* **The brief's third check, by name.** No file of the kit or its workflow names `com.android.chrome`
  (`grep -rln com.android.chrome lab/page-whole/ .github/workflows/route-a-phone-kit-2.yml`: none). `run.sh` line 17
  refuses any `BROWSER` but `com.chrome.{beta,dev,canary}` or `org.chromium.chrome`. B1 below is how it can still be reached.
* **The arms' proofs.** `read.py` `proved` and `on_the_wire` tell each app link from the others on the app's side and the
  wire's side. `read_test.py`: 10 tests, OK. Three mutants redone: dropping the browser's package check and dropping the
  wt arm's wire check each fail a test, as claimed.
* **Release builds, no `pm clear`, the same canvas, thermal waits** are in `run.sh` and `build.sh` as the protocol says.
* **Outside the brief.** `lab/viewer/hooks.js` and `levers.js` add `trace=sawtooth-filled`, a scroll started after the fill.
  `links.sh` and `run.sh` under `lab/page-whole/android/` now read the app's files from external storage, which a
  non-debuggable build needs. Both are needed by the kit and change nothing else.

## Blockers

**B1. The browser's DevTools socket is the one every Chrome channel opens, so the kit can drive the owner's own Chrome.**
`run.sh` `socket_of browser` is `chrome_devtools_remote`. Chromium's source (main, read 2026-12-28), verbatim:
`const char kDevToolsChannelNameFormat[] = "%s_devtools_remote";` (`chrome/browser/android/devtools_server.cc`),
`private static final String DEV_TOOLS_SERVER_SOCKET_PREFIX = "chrome";` with
`mDevToolsServer.setRemoteDebuggingEnabled(true, DevToolsServer.Security.ALLOW_DEBUG_PERMISSION);` at start-up
(`chrome/android/java/src/org/chromium/chrome/browser/init/ProcessInitializationHandler.java`). Stable, Beta, Dev and
Canary are built from that source, so each one opens the same abstract name. *Derived*: an abstract name has one owner.
When the phone's stable Chrome is running, which a used phone's often is, it can hold the name. Then
`cdp.py … clear http://ADDR:8765` calls `Network.clearBrowserCache` and `/json/close/<its first page tab>` on **that** browser:
the owner's own cache is emptied and one of their tabs is closed. `cdp.py read` polls that tab for `__linkCost`, and
`view` reads it. None of these calls checks which package answered. The package is read once, after the visit, as a
proof. `read.py` then has `answered = (…).get("package") or browser`, so a missing or empty answer **passes** the
browser's proof. Not seen on the emulator, which has no stable Chrome. The fix, simplest first:
1. The flags file `run.sh` already writes (read by the debug app, `BROWSER`) gets
   `--remote-debugging-socket-name=<a name of the kit's>`. The source above honours that switch:
   `if (command_line.HasSwitch(switches::kRemoteDebuggingSocketName))`. `socket_of browser` uses that name.
2. `cdp.py` reads `/json/version` first on every call and refuses to act unless its `Android-Package` is the package it
   was given.
3. `read.py`'s browser proof is false when no package answered.

Checked by a mutant (the expected package changed): every `cdp.py` call refuses, and the visit is a miss.

**B2. The fill, the part the decision turns on, has no δ, and the outcome table can pick "the port alone is enough" from
a run that cannot tell the port from the journal.**
1. `read.py` `table` skips the sensitivity line for `fill s a GiB` (`if key == "per_gib": continue`). The fill's
   difference is a decision input for outcome rows 2 and 3. From the dry run's own rows
   (`dry-run-52194751341/rows.jsonl`, *derived*): burn's known cost in the cost visit is 1.36 s over 0.253 GiB, so
   5.38 s a GiB. Seen, `burn − journal` was 2.22 s a GiB. The error is 3.16 s a GiB. This is the largest error of any
   part, and neither the table nor the page's dry-run section says so (§The dry run names start, idle and memory as
   resolved, and scroll and cine as not).
2. The protocol's δ_max is "at most a tenth of the part's `journal` figure": about 3.1 s a GiB in the fill by its own
   prediction (28–36, 30.9). The predicted gap between `port` and `journal` is 2.8 s a GiB (33.7 − 30.9, §Predicted).
   So a run whose δ passes can be blind to that gap. Outcome row 1 ("below the sensitivity's δ … the port alone is
   enough … a row to drop shared memory is proposed") then follows from a run that resolves nothing at that size.
   The fix: give δ for the fill in s a GiB (the burn thread's ticks ÷ the cost visit's GiB, paired by round). Outcome
   row 1 needs δ under the smallest predicted gap it rules on, which is port against journal. Otherwise the row reads
   "not resolved at this size", and nothing is proposed.

## Majors

**M1. δ's pairs are matched by list position, not by round.** In `read.py` `table`, `seen` gets a value only for rounds
where `journal`'s visit is counted, while `known` lists every counted burn visit. `zip(seen, known)` then pairs the
wrong rounds once a journal visit is a miss, and drops the last. Shown here on `a3b295fe9`: journal missed in round 1, burn 0.5 and 1.0 s known
in rounds 1 and 2, each seen 1.0 s above journal. Round 2 alone has error 0, but `read.py` prints "largest error 0.500".
The fix is to key both by round, with that case as a test.

**M2. The app arms' renderer counts any WebView renderer on the phone** (*theory*; not seen on the emulator). `sample.sh`
takes every process matching the WebView package. `grouping` counts any `:sandboxed_process` among them as the app's
renderer, so another app's live web view on the owner's phone is counted into every app arm and into none of the
browser's. In the dry run's samples (run 52188828695) each renderer's name ends `:<host pid>_<n>`, for example
`…SandboxedProcessService1:27919_0` beside the app's pid 27919. The fix, simplest first: count a renderer only when that
suffix is the app's pid in the same sample. Failing that, leave out renderers alive before the launch. A test with a
foreign renderer fails on `a3b295fe9`.

## Minors (for the gathering row)

* m1. Two mutants survive `read_test.py`: `ticks` without `stime` (the made-up stat lines have stime 0), and the
  sensitivity's error without `abs` (the one case has a positive error).
* m2. §Predicted's second column ("start to the opening fill's end, s") comes from the earlier run's **processor**
  seconds (7.63–8.18, `PHONE-ROUTE-A-COST-2026-12-27.md` "processor, s"). It is not labelled processor, and `read.py` prints
  no line for it: the sum of `start` and the whole visit's `fill` processor has to be added up by hand from the rows.
* m3. `/data/local/tmp/chrome-command-line` stays on the phone after the run. `cleanup` clears the debug app, which makes
  the file inert, but does not remove it.

## Fixtures and limits of this review

No run. The dry runs' rows read are those committed for runs 52188828695 and 52194751341: one API 36 emulator, one round,
256 MiB. No figure here is a phone's. B1's mechanism is from Chromium's source; whether the owner's stable Chrome holds the
name during a sitting is not observed. M2 is theory.

In plain words: the phone test is well built, and its proofs that each arm used the link it claims hold up. Two things
must change before it runs on your phone. First, the step that clears the test browser between visits talks to whichever
Chrome answers on a shared channel. If your everyday Chrome is open, the test could empty its cache and close one of your
tabs. Second, the test never checks how small a difference it can see in the main download part. As written, it could
tell you "the simpler link is just as good" when it simply could not see the difference. Both are small code changes, and
a fix row is queued.
