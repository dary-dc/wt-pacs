state: done
started: 2026-12-21 14:49 UTC
heartbeat: 2026-12-21 14:55 UTC
by: E64Q73W3
outputs: findings in docs/queue/APP-SHELL-PROBE-REVIEW.md (claude/work-ledger 8643981aa); PR 584 reviewed, not merged

## Plan

Decided: a blind review of `claude/app-shell-probe` (PR 584) at its done tip, read before its author's Result.
1. Read every file under `lab/devices/app-shell-probe/` and the PR's other changed files whole (the diff against `claude/release-v0`).
2. Redo the build from its README alone in this container (SDK and Gradle as the README says); run its unit tests; one mutant per test.
3. Rerun the desktop Chromium smoke the README gives.
4. Match the page's checks against APP-SHELL-PROBE-THEORY's pre-registered list (`claude/app-shell-probe-theory`, the dated section of
   `docs/native/evidence/app-shell-options.md`): each check present, measured as the theory defines it, its refuting result reachable.
5. Rules: CLAUDE.md names and comment budget, public-repo hygiene, the brief's *Rules out* (no product code, no server change).
Findings as B (blocks), M (should fix), m (minor), each with file:line and how it fails; not merged.
Ruled out: running on a phone (a later local session).

## Findings

Reviewed blind: `claude/app-shell-probe` at `5b1e7a76b` (PR 584), every file of the diff read whole before the author's Result;
the checks matched against §9.4 of `docs/native/evidence/app-shell-options.md` at `claude/app-shell-probe-theory` `be5a82927`
(its own review still running at the time). Line numbers are at `5b1e7a76b`, under `lab/devices/app-shell-probe/`.

**Reproduced (measured, 2026-12-21, this cloud container: 4 cores, JDK 21.0.13, Gradle 8.14.3, SDK `platforms;android-36`,
`build-tools;35.0.0` fetched by the README's commands).** README's `gradle assembleDebug testDebugUnitTest` as written: fails,
`repo.maven.apache.org` 429 (as the README records). With its mirror init script: `BUILD SUCCESSFUL in 47s`, `app-debug.apk`
1,300,768 bytes, `EchoServerTest` 3 tests, 0 failures. `node smoke.mjs`: exit 0 in HeadlessChrome 158.0.8127.88; both pages
`crossOriginIsolated`, `atomicsWait: "timed-out"`, every size exact; messagePort "not offered". Its rates are the Python
echo's on a shared host, not a measurement. Not run: anything on a phone (no device; a later local session).

**B1. Three of the theory's pre-registered Android checks cannot be run with this app.** I3 (as I1 without the allowlist):
`open()` sets the allowlist for every source (`MainActivity.kt:61`), so no load has DIP without it; I3 is the check that
refutes "the allowlist makes isolation concrete", and without it an I1 pass cannot be put down to the allowlist. W2 (no
cleartext config): the one manifest sets `android:usesCleartextTraffic="true"` (`AndroidManifest.xml:4`), so every build
is W1's setup. S1 (a streamed response from the app's scheme, 64 KiB chunks with pauses): nothing in the app streams; the
asset loader answers whole files. *Fix:* a load with DIP and an empty allowlist (`setCrossOriginIsolatedAllowlist(emptySet())`,
the profile's report recorded); a second build or a launch switch without cleartext; a `/stream/` path answering a
piped `InputStream` written in 64 KiB chunks with a pause, the page timing each chunk of a `fetch` reader.

**M1. M1 names another API.** §9.4 M1 is `JavaScriptReplyProxy.postMessage(byte[])` (`addWebMessageListener`); the probe
echoes through `createWebMessageChannel` and `WebMessagePortCompat` (`MainActivity.kt:100-116`). Its row does not decide M1 as
written. *Fix:* add a `WebMessageListener` echo, or have the theory's fix name the port as M1's setup.

**M2. The port carrier pays one copy the WebSocket does not.** `probe.js:110` sends `bytes.buffer.slice(0)` without a
transfer list: a copy by `slice`, then structured clone copies again; `socket.send(bytes)` copies once. Both carriers'
numbers are the row's comparison, and README §Limits names only the app side's extra copy. *Fix:*
`port.postMessage(bytes)` (one clone), or state the copy in Limits.

**M3. A peer gone without a close frame kills the echo thread with an uncaught exception.** `EchoServer.serve` lets
`EOFException`/`IOException` escape (`EchoServer.kt:44`, `:87`). Shown on the JVM with a scratch test (connect, handshake,
close the socket): the default handler got `echo-53850: java.io.EOFException`. On Android an uncaught exception on any
thread ends the app's process (theory, not run on a device), losing a row not yet saved: a reload, a renderer gone, Back
mid-run. *Fix:* catch `IOException` in `serve` and return.

**m1.** The port is offered without `WEB_MESSAGE_ARRAY_BUFFER` (`MainActivity.kt:101-105`): each size then waits 20 s and
records "no answer" instead of "not supported"; a string echo becomes a zero-length `Uint8Array` (`probe.js:109`), read as
`exact: false`.
**m2.** Close and ping replies are untested: mutants "close frame not answered" and "ping not answered" both survive
`EchoServerTest`; "16-bit form at 65536" and "continuation overwrites opcode" are caught.
**m3.** Nothing off the phone runs `messagePortCarrier`; `smoke.mjs` checks isolation and `exact` only, so a `same()` that
always answered true would pass it (derived from reading, not run).
**m4.** M2 (the `SharedArrayBuffer` message) needs androidx.webkit 1.19.0-alpha (theory S34); the app pins 1.18.0. Not in
this row's brief; README §Limits should say it is not probed.
**m5.** W1's setup names a `/<secret>` path; the echo accepts any path from any app on the phone (`EchoServer.kt:33-36`).
**m6.** The page waits 3 s from module start for the port (`probe.js:10`) and the app posts it at `onPageFinished`; on a
slow phone a late post reads "not offered" (theory).
**m7 (for the theory's review).** §9.4 I2 ("as I1 without the header") and I4 differ only if I1's page has no COOP/COEP;
the probe's `/dip/` sends all four headers, so I2 is either I4 or an unprobed headerless page.

No product code or server change; names and comment budget pass (`comment_budget.sh`: ok). Not merged.

## Resume

2026-12-21 14:50 UTC: 14:58 plan pushed; code read whole at 5b1e7a76b (worktree /tmp/probe); draft findings: I3/W2/S1 not runnable, port slice copy, EchoServer EOF crash. Next: build from README (SDK to $HOME/android-sdk, gradle assembleDebug testDebugUnitTest), smoke.mjs, mutants.
2026-12-21 14:49 UTC: claimed. Next: the brief.

## Result

Blind review of PR 584 (`claude/app-shell-probe` 5b1e7a76b): one blocker, three should-fix, seven minor (§Findings above). Not merged.
Reproduced in this cloud container (measured, 2026-12-21; 4 cores, JDK 21, Gradle 8.14.3, SDK 36/35.0.0): the README's build fails on Maven Central's 429 as it says; with its mirror script the APK builds (47 s, 1,300,768 bytes), 3 unit tests pass, the desktop smoke passes in HeadlessChrome 158 (both pages isolated, every size exact; Python-echo rates, not a measurement). No phone run.
B1: the app cannot run three of the theory's pre-registered checks: I3 (isolation without the allowlist), W2 (no cleartext permission), S1 (a streamed app response).
M1: it probes a message port, not the `JavaScriptReplyProxy` call M1 names. M2: the port path copies each message once more on the page side than the WebSocket path. M3: a peer leaving without a close frame throws an uncaught exception on the echo thread (shown on the JVM), which on Android ends the app (theory).
APP-SHELL-PROBE-FIX and its review appended (the review fix loop); the fix row updates `docs/lines/native.md`.

In plain words: the app builds and its test page works, but as it stands the phone run could not tell whether Android's
isolation setting is what turns isolation on, whether the loopback socket works without the cleartext permission, or
whether the app can stream to the page; those are three of the checks the theory set in advance. Two smaller things would
skew or lose results: the message-port numbers carry one extra copy, and an interrupted run can crash the app before it
saves. The fix row adds those loads and repairs, then a second review checks it before the owner's phone run.
