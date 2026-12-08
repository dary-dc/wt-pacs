# V0-SIMPLIFY-SEARCH-CLIENT

state: done
by: koXPQWDg (resumed 2026-12-08 15:36 UTC; first run by promo-V0-SIMPLIFY-SEARCH-CLIENT)
started: 2026-12-07 23:41 UTC
heartbeat: 2026-12-08 15:38 UTC (done)
read: `origin/claude/release-v0` over `origin/main` (merge base), `client/` only. Read-only: a proposal, nothing deleted.
Not repeated: `docs/queue/SIMPLIFY-AUDIT.md` (R1-R6, C1-C8, S1-S2, I1-I4), `claude/api-v0:docs/design/api-v0.md`,
`claude/delete-fill-cancel`, `claude/delete-lab-hooks` (none of them touches the files below for these lines).
Fixtures: none; nothing run or timed. Each candidate is a static trace at the release tip, with its users by `git grep`.

## Resume

Two candidates, both lab switches the evidence already settled (S1 rejected, S2 adopted). Read and no candidate found:
the release's diff of `client/decode/` (av1, av1-frame, av1-webcodecs), `client/transport/downloader.js` (the dial
back-off doubles `dialMs` only when a dial times out and resets on adopt: product behaviour, kept),
`client/view/controller.js` (lost exact asks now wait and re-ask; `decodedBehind` and `drawnMs` each have a reader in
`screen.js:69` and `visit-report.js:49`), `client/viewer/viewer.js`, `dial-link.js`, `fullscreen.js` (features with
users, none dead). The lab hooks in `viewer.js` and `view.js` (`lab = {}`, `lab.started`, `lab.pinned`) are
`claude/delete-lab-hooks`' and are not repeated.
Read in a second pass, no candidate: `client/viewer/head.js`, `list.js` (the preload list and `dialPort` are the measured
list preload and dialling link), `screen.js`, `strip.js`, `touch.js`, `client/view/view.js`, `view-worker.js`, `store.js`,
`client/contract/dispatch-rig.ts`, `drive_page.cjs`, `client/paint/window.mjs`, `visit-report.js`, `list.html` (both features with readers). The release's own removals left nothing
behind: `git grep -E 'paintAfter|exactRetryMs|lostOnce|paintAfterPair|paired\('` over `client/` at the tip finds no
user (the `paired` class that remains is set once at `client/viewer/viewer.js:122` and read by `index.html:108`).
Read in the resumed run (2026-12-08, koXPQWDg), the files owed: `client/viewer/check.mjs` (+234: the touch screen's panel,
full screen; every new check has a feature behind it, `--shots` a review aid kept), `client/viewer/index.html` (+81: S3
below), `client/README.md` (+128: one stale paragraph, R7 below), `client/view/controller.test.mjs` (+393: no test pins a
lab switch; the one test lever, `retryMs`, times the re-ask and has 15 users; `keepAhead`/`?window=v0` is SIMPLIFY-AUDIT D3's,
not repeated).

## Candidates

All three are proposals; nothing is deleted. Fixtures: none, nothing run or timed; static traces at `claude/release-v0`'s
tip `77ee2a51e`, fetched 2026-12-08 15:36 UTC, users by `git grep`.

### S1 (minor) the lab's `copyBuffer: "kept"` switch: `client/decode/av1-webcodecs.js:11,17,69-74,148,176,184,196`, `client/decode/av1.js:60-67`

What it removes: the per-decoder kept copy buffer (`keepCopyBuffer`, `kept`, `borrow`, each picture's `release`) and the
`try/finally` in `decodeFrame` that hands the buffer back. With it gone `readFrame` allocates `new ArrayBuffer(size)` again
and the picture carries no `release`.
Why it can go: its own evidence rejected it. `docs/client/evidence/copying-a-frame-out-of-the-decoder.md` §3.4: "**Do not
keep one copy buffer a decoder (B)**: by §2's rule it fails ... beside the fast pack that costs +270 MiB in 90 s". The
default is off (`d.copyBuffer === "kept"`), so no page path uses it; `git grep copyBuffer` at the tip finds only these
files, `client/README.md:150`, the test, and the evidence doc's commands.
Capability check: the default route never takes the kept branch (`keepCopyBuffer` false makes `borrow` return a fresh
buffer and a no-op `release`), so decode output is unchanged by construction; `node client/decode/av1.test.mjs` minus the
kept half of the test at `client/decode/av1.test.mjs:615-687` (its fresh-buffer half stays) and the demo check
(`client/viewer/demo-check.mjs`) on both routes confirm it.
What is lost: the phone cell's arm `C@{"copyBuffer":"kept"}` in the evidence doc §4 (not run). That cell's question for C
was whether its `malloc` climbs on a phone too; the verdict already rejects C on the host, so the arm only re-confirms a
rejection. If the coordinator wants that cell run first, this waits for it.
Lines: about 9 in `av1-webcodecs.js`, 5 in `av1.js`, 2 in `client/README.md`, about 40 of the 72-line test. ~55 total.

### S2 (nit) the lab's `pack: "loop"` switch: `client/decode/av1.js:16`, `client/decode/av1-frame.js:9-10,30`

What it removes: the init option that turns the adopted native pack off (`packNatively(d.pack !== "loop")`), and the
module flag it sets. `copyRows` and `place` both stay (`place` serves every split, signed, offset or multi-component frame).
Why it can go: the evidence doc §3.5 adopted D ("**adopted**, no regression in time, memory or exactness, on both routes")
and keeps the switch only "for a measurement". The test at `client/decode/av1.test.mjs:584-613` already calls
`packNatively` directly; it would compare `copyRows` with `place` through the export, or keep `packNatively` as a test-only
export.
What is lost: the phone cell's A and A2 arms (`'A@{"pack":"loop"}'`), not run. Same caveat as S1: delete after the phone
cell, or drop the cell.
Lines: ~4 product, 1 README line; the test changes its lever, not its claim.

### S3 (nit) the strip's line following an unfolded bar, defeated on a touch screen by `!important`: `client/viewer/strip.js:83-86`, `client/viewer/index.html` (`body.tap #strip { bottom: var(--bottom) !important; }`)

What it is: `runStrip`'s `ResizeObserver` on the bar writes `line.style.bottom` whenever the bar unfolds; on a touch screen
(`body.tap`, `viewer.js:32-36`) the counts leave the bar and the line is fixed at the bottom edge, so the inline style is
written and then overridden by the one `!important` in the page. Two mechanisms for one place.
Simplification: write the inline style only off a touch screen (one condition in `strip.js`) and drop `!important`; or move the
desktop rule into CSS (`body:not(.tap) #bar.unfolded ~ #strip` cannot reach it, the line precedes the bar, so the condition in
`strip.js` is the smaller one). Nothing lost: on a desktop the line still follows the unfolded bar.
Capability check: `client/viewer/check.mjs --strip --phones` (`stripOnAPhone`: the line at its fixed place before and after the
unfold; `barOnPhones`: `strip`, `counts`) and the desktop `--strip` check, unchanged.
Lines: about 1 changed, 1 `!important` removed. Value: one fewer override for a reader; no behaviour change.

### R7 (a correction, not a deletion) `client/README.md:841-844`, the `--phones` check described as it was before the touch screen's page

It says "at 320 and 412 CSS px (iPhone SE's width and a Pixel 7) ... each still so after 5 s"; `check.mjs` `barOnPhones` now runs
seven touch viewports (320x760 to 430x760 and two landscapes), the panel shown by a tap, 40 px targets, the picture's box fixed,
scroll and pinch, full screen and the turned screen, retrying 3 s (`docs/client/evidence/full-screen.md:69` already says the new
widths). Fix: rewrite the paragraph from `barOnPhones`' doc comment. About 4 lines.

## Result

Done 2026-12-08 (first run 12-07 by promo-V0-SIMPLIFY-SEARCH-CLIENT, S1-S2; resumed by koXPQWDg, S3, R7 and the owed files).
Every file `claude/release-v0` changes in `client/` read; three deletion candidates and one stale paragraph, none a blocker:
* S1 (minor, ~55 lines): the `copyBuffer: "kept"` lab switch, rejected by its own evidence (+270 MiB in 90 s).
* S2 (nit, ~5 lines): the `pack: "loop"` lab switch, the native pack adopted.
* S3 (nit, ~2 lines): the strip line's inline bottom, overridden by `!important` on a touch screen.
* R7 (correction): the README's `--phones` paragraph describes the old two-width bar check.
Fixtures and limits: static reading only, no run, no timing; `git grep` finds users in this repository, not in a reader's head.
S1 and S2 each cost a phone arm not yet run (the evidence doc's §4): delete after that cell, or drop the cell.

For the owner, in plain words: the client in the release has very little left to cut. Almost everything the release added is a
feature somebody uses (the phone's panel, full screen, the dialling link, the re-asks after a lost connection), and its tests
check those features rather than lab switches. What can go is two switches kept only so an old measurement could be repeated:
one makes the decoder keep a reusable copy buffer, which the measurement showed costs memory for no gain; the other turns
off the faster way of copying pixels out of the decoder, which was adopted. Removing both is about 60 lines, mostly a test,
and changes nothing a reader sees. The catch is that each switch is also one arm of a phone measurement not yet run; you
decide whether that arm is worth running first (it would only re-confirm the verdict) or is dropped with the switch. The
third item is a tidy-up, and the README paragraph is simply out of date. Decision for you, with goal 2: S1 and S2 now, or
after the phone arm.
