# KEPT-RELAY-AT-LAUNCH-REVIEW: findings (2026-12-25)

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of KEPT-RELAY-AT-LAUNCH on `claude/app-shell-phone-cell`
at `273c00677` (code `faa0c1e09`), draft PR 844 into `claude/release-v0`, against its brief and its status file's plan.
Base read: `4eab079c3` (the branch before the row). The reviewer wrote none of the work.

**Verdict: no blocker. Ready to merge: `claude/app-shell-phone-cell`, `273c00677`.** M1 should reach the sitting before A3.

## What was checked

* **The diff** `4eab079c3..273c00677`: the workflow's patch step and mutant step, `lab/app-client-cost/kept-relay.patch`
  (5 changed lines against `63d2333c8`: `Carrier` takes `relay`; `MainActivity` reads the extra `relay`, default
  `Carrier.RELAY`, records it in `native`), `lab/app-client-cost/run.sh` (`KEPT_RELAY`, the extra, the stop), the shell's
  own tree (same two Kotlin edits, `lab/viewer-shell/android/run.sh` passes the extra), docs and rows. Nothing else.
* **The kit's APKs read** (run 51823578306's `phone-kit`, downloaded here, `sha256sum -c` all OK and identical to the
  committed `SHA256SUMS`): both `kept-*.apk` dex carry `ws://192.0.2.1:47100/` and no `10.0.2.2`, and the string
  `relay`; `viewer-shell-*.apk` still carry `ws://10.0.2.2:47100/` (their `ws`/`fallback` links build no `Carrier`, as
  the row says); `viewer-shell-fallback`'s `dev-transport.json` names `192.0.2.1` (SHELL-SERVER-AT-LAUNCH's design);
  `compose.apk`'s libraries hold `/home/runner/...` only as Rust panic source paths, not paths opened at run time.
  No other emulator- or runner-only address found in any kit APK (*measured*, `strings`/`grep` over the unzipped APKs).
* **CI run 51823578306** at `faa0c1e09`: both jobs success; the patch step's `git diff --stat` 2 files, 6+/4-; the
  mutant step printed "the page kept never reached its relay at its built-in address; nothing counted" and wrote no
  `visit.json`. Committed rows: on each series the page-kept row has `relay` `ws://127.0.0.1:47100/`, all six rows
  `exact: true`; the relay logs hold sessions (114 and 26 lines matching ` session `); the mutant's relay log is empty.
  The result's figures match the rows.
* **Gate**: CI `gate` success on `400bb0c6a` (51825044348) and on the tip `273c00677` (51830724865). The local gate was
  not run (its wasm prerequisites are absent here, as the row found). On the tip merged onto `claude/release-v0` in a
  scratch tree: every line doc within 12 288 bytes, `comment_budget.sh` ok, `check_links.py` 3 unresolved, the same 3
  as the base.
* **The phone commands word by word from an empty folder** (`client-cost-emulated.md` §On a phone, with the kit step of
  `viewer-in-app-shell.md` §On a phone): a fresh `git clone --branch claude/app-shell-phone-cell` (tip `273c00677`),
  `gh run download 51823578306 ... -n phone-kit -D kit` and `sha256sum -c` (0 failures), both `git worktree add`s, the
  three builds in `../kept` (series-server, loopback-relay, `ts/build.sh --product`) and the one in `../compose`: all
  exit 0. The loop's first `run.sh` stops at its first `adb` call (`adb: command not found`): the phone is needed there.
  With a stand-in `adb` that only logs, `run.sh` went on to `adb reverse tcp:47100`, installed `kit/kept-dbts_a1.apk`
  and `kit/compose.apk` and launched Chrome Beta before the 60 s cap (behaviour only; nothing about a phone).

## Findings

**M1 (before A3).** The commands say "this branch at the cell's commit" without the commit. The new kit's page kept
works only through the extra, which only `run.sh` at `faa0c1e09` or later passes. A laptop still at an earlier commit of
this branch (the one sitting A used) runs the old `run.sh`: no extra, no stop, so each page-kept visit waits for
`check.json` and ends `exact: false` after the deadline, for 10 rounds (*derived* from `run.sh` at `4eab079c3`). The
check that would have caught it is the new stop, which that `run.sh` lacks. Fix: name `273c00677` (or "`faa0c1e09` or
later") in the comment line of the commands. Wording only: goes to the row that gathers minors, and the sitting is told
now.

**m1.** The stop greps the whole run's `host-kept/relay.log` for any session, so it guards only the first page-kept
visit; a later one that misses its relay is not stopped and ends as an inexact row (`app_file` returns `null`). It is
reported, not silent, and the brief asks the first visit's stop. A simpler exact form: count the log's sessions before
the launch and require one more after it.

**m2.** Beyond the brief: the shell's own tree takes the extra and `lab/viewer-shell/android/run.sh` always passes
`ws://127.0.0.1:$RELAY_PORT/`, so a carrier-link shell run on the emulator now reaches its relay through `adb reverse`
rather than `10.0.2.2`. The brief asked for such places to be named; fixing it follows the file's same-day rule. CI
compiles that tree (the kit's `.:ws` and `.:fallback` builds) but no run on this branch drives the shell's carrier link,
so that route is checked only through the identical page-kept code. A line in `viewer-in-app-shell.md` naming the change
would do.

**n1.** `run.sh`'s header still says "on the booted emulator" (from before this row).

## Simpler form looked for

Changing the constant to `127.0.0.1` would drop the extra (the emulator reaches it through the same `adb reverse`), but
it moves the measured code at `63d2333c8` and loses the made-unreachable default that the mutant relies on. The extra is
the simpler form that keeps the arms' code as measured.
