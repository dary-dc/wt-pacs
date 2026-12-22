# LOCAL-LINK-ANDROID-EMULATOR-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote none of the work: PR 618, `claude/local-link-emulator` at `40105b1a1`, into
`claude/app-shell-probe` (`349dd3fed`); the page `docs/native/evidence/app-shell-emulator.md`; run 50971992653 and its
artifact `app-shell-emulator` (17513771885). Read against the brief (`docs/queue-measure-2026-12-22.md` §LOCAL-LINK-ANDROID-EMULATOR)
and §Reviews.

## What was checked, and how

* **Page before the counted run (measured from git and the Actions API).** The page is at `83950d003`, 02:10 UTC; the counted run
  50971992653 started 04:26 UTC at `eeb73a6e3`. All eight runs of the workflow on this branch are listed; the seven before it
  ran with `LINKS: '--no-links'` (read at each head) and are the page's setup runs; no run followed it (`paths-ignore: docs/**`),
  so none could be substituted. Between `83950d003` and `eeb73a6e3` the page changed the image (Android 17 to 16) and so W2's
  expected answer, labelled in place as a setup correction; the W2 row of the table (opens on 17+, refused below) is unchanged.
* **Rows are the run's (measured).** Every committed file under `app-shell-emulator/2026-12-22/` but `run.txt` and `setup-*`
  is byte-identical to the artifact's; the artifact's `emulator.log` and `logcat-all.txt` are left there, as `run.txt` says.
  `device.txt`: Android 16, API 36, `ro.debuggable=1`. Both `loads.json`: six of six loads `row`.
* **Numbers recomputed from the rows (derived).** I0 false on 133, true on 162; `crossOriginIsolated`, `SharedArrayBuffer`,
  shared Wasm memory and `Atomics.wait` (`timed-out` in a module worker) true only on 162's `/dip/`, `dip-cleartext-default` and
  the typed URL (allowlist `https://10.0.2.2:8460`); false on `/coop/` and the empty allowlist on both. W1, W3, M1 (port and
  proxy): 4 of 4 sizes exact in every load that opens. W2: `cleartextToLoopbackPermitted` false and `closed before open: code
  1006` on both WebViews, with the echo listening in that load (its `/proc/net` record), so the refusal is the policy's. S1:
  28 to 31 reads of 1 048 576 B, the typed URL's 62. Links: 25 visits on 133 (five links, the shared buffer not offered, the page
  not isolated), 30 on 162 (six), each 170 stamps, 40 paced frames, a fill, no error, rotated by one a round. S1t: 102 400 B in
  every one of 5 rounds per WebView read by 10.13 ms at most, the end at 2.00 to 2.01 s: refuted, as the page says. The echo's
  listening socket is `::ffff:127.0.0.1` in 12 of 12 loads.
* **Inside the fixtures.** No time is read or quoted; the verdict's scope names one x86_64 Android 16 emulator, two WebViews, CI;
  the limits name the software GPU, no Play WebView, W3 as private-to-loopback.
* **Arms at their best.** The stock arm is the image's own WebView (133), below the allowlist's 153 by construction; the snapshot
  arm (162) is the current build with the allowlist. Neither is held below what the question asks.
* **Code: m1 (measured, desktop Chromium, smoke).** LOCAL-LINK-PROBE-FIX-REVIEW's own two mutants, `(takeStamps(link.name), [])`
  and `stamps[i - 1]`: exit 0 with `349dd3fed`'s `smoke.mjs`, exit 1 with `40105b1a1`'s. Two more of mine fail it too:
  `stamps[i + 1]` and a stamp 15 ms late. Unmutated: exit 0.
* **Code: the rest.** The echo's bind is the one app change, measured by `/proc/net`. `emulator_run.py` is plain and does
  what the page says (force-stop each load, the certificate flag for the typed URL only, a screenshot on a miss). The workflow:
  push to its own branch only, `contents: read`, no secret, actions pinned by commit, no existing workflow changed. Nothing
  outside the brief changed. `comment_budget.sh` ok.

## Findings

* **B1 (blocker, measured): the gate's personal-path check fails on this branch.** `scripts/check_personal_paths.sh` exits 1 at
  `40105b1a1` on `.github/workflows/android-emulator-app-shell.yml:28` (`ANDROID_AVD_HOME: /home/runner/.android/avd`, and
  line 27's `ANDROID_USER_HOME`), and 0 at `349dd3fed`. It runs in `scripts/gate.sh --quick` (step "no personal path"); the
  work's gate stopped earlier at its prerequisites, so it never reached it. No merge can show a green gate until it is fixed.
  Fix: take the paths from the environment (`$HOME`, written to `$GITHUB_ENV` in a step) or drop them if the defaults serve.
* **M1 (major, not of this PR): the phone sitting is listed ready on a build that fails it.** `docs/queue-measure-2026-12-22.md`
  §The phone names the app-shell probe "ready at `claude/app-shell-probe` `349dd3fed`". This run shows that build's echo on
  `::1` only (every loopback WebSocket would close with 1006 on a phone too: W1, W3 and the links' WebSocket), and its first two
  buttons under the action bar from targetSdk 35, which a person's tap meets as the driver's did. The echo is fixed here (not
  merged); the buttons are not fixed anywhere. For the coordinator: the sitting's line moves to the commit that carries both
  fixes, and the buttons need a row (insets or a layout that keeps them below the bar).
* **n1.** "All of /held/ within 10 ms": the slowest read is 10.13 ms (snapshot, round 0); say 11 ms or 10.1 ms.
* **n2.** The page's "No check above changes after this commit" stands beside a W2 expectation changed after it; the correction
  is labelled and follows from the image change, but the sentence should say "no check's rule".
* **n3.** The full logcat and the emulator log live only in the artifact, which expires; `run.txt` will then point at nothing.
  Committing them compressed, or saying the expiry, would keep the pointer true.
* `check_links.py` reports 5 unresolved on both `349dd3fed` and `40105b1a1`, the same five: not this PR's.
* Not run here: the gate past its prerequisites (no `wasm-pack` in this container: the WASM client build is missing, and a worker
  installs nothing). The PR changes no product file.

Verdict: one blocker (B1), trivial and mechanical; the measurement itself stands as written. Not merged.
