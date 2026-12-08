# V0-SIMPLIFY-SEARCH-CLIENT

state: started
by: koXPQWDg (resumed 2026-12-08 15:36 UTC; first run by promo-V0-SIMPLIFY-SEARCH-CLIENT)
started: 2026-12-07 23:41 UTC
heartbeat: 2026-12-08 15:36 UTC (resumed as a stalled row: the unread files next)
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
Unread, owed by a next run: `client/viewer/check.mjs` (+234, a gate harness), `index.html`,
`client/README.md` (+128), and the tests' growth (`controller.test.mjs` +393) for tests that only pin a lab switch
(S1's and S2's are named below).

## Candidates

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
