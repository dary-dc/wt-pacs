state: done
started: 2026-12-21 21:42 UTC
heartbeat: 2026-12-21 21:48 UTC
by: Z8KXTYzk
outputs: findings in docs/queue/LOCAL-LINK-PROBE-REVIEW.md (claude/work-ledger 768a076ba); fix rows appended (91c8ef187); PR 584 reviewed, not merged

## Plan

Decided by the brief: a blind review of `lab/devices/app-shell-probe/` on `claude/app-shell-probe` at `737ec1e88` (PR 584)
against LOCAL-LINK-COST's §3 and §5 at `dab24ea08`; findings here, nothing merged; blockers append FIX rows.
1. Read the app, page, server, smoke and tests whole. 2. Redo the build (README §Build) and the unit tests; run the smoke.
3. Each check (W1t, W1r, S1t, S1f, M1t) against its prediction and refutation, and the status file's protocol against §3's
bands, by the study's own script. 4. Mutants of my own. Blocker: a check or verdict rule that could call the theory
refuted (or upheld) when its own formula says otherwise, or a check that cannot run on the phone.

## Findings

Read 2026-12-21 at `737ec1e88` (the app, the page, `serve.py`, `smoke.mjs`, the tests, README) by a session that wrote none
of it; the study at `dab24ea08` (`docs/native/evidence/local-link-cost.md`, `local_link_cost.py`).

**Build redone (measured, cloud, function only).** SDK per README §Build (`platforms;android-37.0`, build-tools 35.0.0),
JDK 21, Gradle 8.14.3 with the Maven mirror: both APKs build; 8 unit tests, 0 failures. Smoke (`node smoke.mjs`, HeadlessChrome,
4-core cloud host, stand-ins): exit 0, every link every round, held body 102 400 B ended at 2 003-2 004 ms. Comment budget ok.
`gate.sh --quick` stops at the missing WASM build, as on the row (`LOCAL-LINK-PROBE-REVIEW/gate.log`).
**Threads (derived from the aar's bytecode, androidx.webkit 1.19.0-alpha04):** `JavaScriptReplyProxy` is `@UiThread` and is
called on the UI thread; `WebMessagePortCompat.postMessage` is `@AnyThread`, so the port thread is allowed;
`SharedArrayBuffer.allocate(String, int)`, `mapAndCreateByteBuffer()`, `getSize()` exist as used.
**Checks that hold.** W1t and S1f frame thresholds (6.54, 2.78 ms) and M1t idle/busy (0.87, 10.87 ms) are §3's slow ends and §5's
rule; the stamp sits where §5 starts the clock (the relay's write; the reply proxy's before its hop to the UI thread, which
§2.1 counts). S1t traced: `/held/` writes 100 KiB into a 64 KiB pipe and flushes; WebView's `Read` loops to 64 KiB, so 36 KiB
waits for the end, as §5 predicts. The rotation is one link a round (smoke-checked). W1r unanswered, as the protocol says.
My mutants: `Ask.parse` accepting 0 frames, a stamp per message: both caught by the unit tests.

**B1 (blocker, derived): the fill verdicts compare a 130-frame fill against the study's 16-frame bands.** §3's fill is
34 000 000 B in 16 frames (`links(FILL, FILL_FRAMES=16, ...)`); the per-frame terms (a request a frame for the scheme, 3 hops
a frame) scale with the frame count. The probe's fill is 130 frames of 262 144 B. The study's own script at the probe's fill,
`links(130*262144, 130, end)`: WebSocket 27.3-224.1 ms, scheme 38.5-360.8 ms, reply proxy 10.3-113.7 ms, against the protocol's
190, 246 and 74 ms. A scheme fill of 300 ms would be called a refutation of a formula that predicts up to 361. Fix, simplest
first: restate the fill thresholds (and fast ends) from the script at 130 frames, dated, before any run; or ask the fill as
16 frames of 2 125 000 B, the study's shape. Either keeps the frame checks unchanged.
**m1: the clock mapping is untested.** Flipping the offset's sign in `frameMs` (`page/links.js:109`) survives build, tests and
smoke (exit 0, measured): the smoke has no `probeApp`. Every frame verdict but the scheme's rests on it. A stand-in `probeApp`
in the smoke (`nowUs` on a shifted clock, stamps from the stand-in source) would catch it.
**m2: a failed visit leaves its stamps for the next visit of that link.** `stamps(link)` is taken only on success
(`links.js:125`); after a timeout the next visit's `stamps[i]` are the last round's, so its 40 frame times are wrong; its
WebSocket is not closed either. Take (discard) the link's stamps at the visit's start and close in `finally`.
**m3: the verdict rule ignores the clock bracket.** The midpoint's error is up to half the bracket, one sign for a whole visit
(theory); against the reply proxy's 0.08-0.87 ms band that can move a verdict. Rule: refuted only when the median less half
the median bracket is over the slow end; within half a bracket, undecided.
**m4 (theory): the shared buffer is asked whenever the WebView has the feature, isolated or not.** The study quotes "The
receiving JavaScript context has to be cross-origin isolated" (L1); what `postMessage(SharedArrayBuffer)` does otherwise is not
found, and a throw inside `ui.post` ends the app's process mid-run. Gate `shared` on `crossOriginIsolated` in `links()`.
**n1:** the status file's plan gives the ask as four words; the code and README have five (the link first).
**n2:** README §Local links points at "that row's status file" with no path; name where the protocol lives.
**n3 (pre-existing):** `PORT_FEATURES` lacks `WEB_MESSAGE_PORT_POST_MESSAGE`, which `postMessage` on the port requires.

## Resume

2026-12-21 21:43 UTC: 2026-12-21 21:55 UTC: claimed; app and page read (737ec1e88); next: the build redone (SDK per README §Build), LOCAL-LINK-COST §3/§5 against each check, smoke, findings in this file
2026-12-21 21:42 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of the probe's local-links checks (`claude/app-shell-probe` 737ec1e88, PR 584) against the local link cost study (`dab24ea08`). One blocker; not merged; LOCAL-LINK-PROBE-FIX and its review appended.
Redone (measured, cloud, function only): both APKs build (JDK 21, Gradle 8.14.3, android-37.0); 8 unit tests pass; desktop smoke exit 0; comment budget ok; gate --quick stops at the WASM build, as on the row. Threads checked in the aar's bytecode (reply proxy @UiThread, port @AnyThread).
Holds: the frame thresholds of W1t, S1f, M1t (6.54, 2.78, 0.87 and 10.87 ms) and where each stamp sits; S1t's held tail traced through the 64 KiB pipe; the rotation; two mutants of mine caught.
B1 (derived): the fill verdicts use the study's 16-frame bands for a 130-frame fill; the study's script at 130 frames gives slow ends of 224 / 361 / 114 ms (WebSocket / scheme / reply proxy), not 190 / 246 / 74, so a correct theory could be called refuted. Fix before any run: restate the thresholds.
m1 the clock mapping untested (a sign flip survives the smoke); m2 a failed visit's stamps misalign the next; m3 the rule ignores the clock bracket; m4 shared buffer asked without isolation (theory); n1-n3 small. All in docs/queue/LOCAL-LINK-PROBE-REVIEW.md.
Line doc (`docs/lines/native.md`) lives on the PR's branch, not written by a review: the fix row updates it.
Owner, in plain words: the test app is built right and times each way the page can get pictures from the app, but its pass/fail rule for a whole 34 MB window was copied from a study that counts that window as 16 pictures, while the app sends it as 130 smaller ones; each picture adds a fixed cost, so the rule was too strict by up to half. One small fix to the numbers before the phone run, plus four smaller ones. No decision asked.
