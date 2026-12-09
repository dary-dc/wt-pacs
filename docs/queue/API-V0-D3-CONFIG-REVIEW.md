state: done
started: 2026-12-09 12:27 UTC
heartbeat: 2026-12-09 12:51 UTC
by: oeVDwGEb
outputs: claude/work-ledger: this file; docs/queue/API-V0-D3-CONFIG-REVIEW/ (mutants.txt, mut.sh, gate-quick-584924c02.txt). Read claude/api-v0-d3 at 584924c02; no branch touched, no PR, nothing merged.
## Resume
2026-12-09 12:27 UTC: claimed (docs/queue-client-2026-12-09.md, first due row in table order: API-V0-D3-CONFIG done, claude/api-v0-d3 unmoved since 12:02). Next: read the brief and API-V0-D3-CONFIG's status file; check every key the downloader reads at 584924c02 against the type or the refusal; run the lab's unit tests and the gate's rigs; re-run the refusal tests' mutants.
2026-12-09 12:29 UTC: read the diff 88d9dcf9d..584924c02; every cfg.<key> read in downloader.js (22, plus m.config's copy) is listed; node tests green (consumer, view, view-worker, window, downloader, levers); mutants A, B, D, E re-run killed, own F, G killed, H survived (mutants.txt). Next: the gate on 584924c02 if the container can build it; then the result.
2026-12-09 12:29 UTC: starting prerequisites (rustup wasm32 target, cargo install wasm-pack 0.15.0 and cargo-audit 0.23.0, playwright 1.56.1, fetch_openjph.sh, fetch_xxh3.sh, .venv from ingest/requirements.txt) then PYTHON=.venv/bin/python scripts/gate.sh --quick on 584924c02 (the change is client-only; the decoders' rebuild and absence checks ran green in the author's whole gate), log to API-V0-D3-CONFIG-REVIEW/gate-quick-584924c02.txt. If stalled: re-run those; the mutants stand.
2026-12-09 12:34 UTC: prerequisites built; the quick gate running on 584924c02.
2026-12-09 12:51 UTC: quick gate GATE OK on 584924c02 (873 s; the WASM client built first: client/transport/wasm/build.sh). Done. Next: API-V0-GATHER (or -EARLY, which leaves D3 out by its brief).
## Result
**No blocker.** `claude/api-v0-d3` at `584924c02` (decision 4, option C2) may enter `claude/release-v0` through API-V0-GATHER.
* **Every key the downloader reads is listed or refused** (*read*): `downloader.js` reads its configuration only as `cfg.<key>` (22 keys) and
  through `start`'s copy of `m.config`; no destructuring, `cfg[...]` or `cfg?.` read. The 22 are the 15 of `PRODUCT_KEYS` and the 7 of
  `LAB_KEYS`. Every start of the product passes `configOf` first: `View.dial` (the view's downloader; `worker` and `firstWant` taken off
  before) and `DownloaderClient.connect` (the exact one, through the view worker, and every lab page). `?opts` reaches the page only where
  `lab/viewer/levers.js` is served (`client/viewer/head.js` refuses it otherwise, *read*).
* **Lab keys still reach the downloader** (*read* and *measured*): the lab's pages and rigs send `decode`, `decoders`, `decoder`,
  `decoderWorker`, `transport`, `digests`, `groupLength`, `frameCount`, `survival`, `recycleAtBytes`, `readMin`, `cache`, `pixels`: all listed.
  `refuseWebCodecs`, `copyBuffer`, `pack` (`?opts`) now go to the AV1 decoder only, as before; at the top level the downloader never read them.
  `lab/viewer/levers.test.mjs` ok; node tests ok (consumer, view 14/14, view worker 3/3, window, downloader).
* **Mutants** (*measured*, `mutants.txt`): the author's A, B, D, E re-run, killed; own F (lab keys dropped from `configOf`) and G (`connect`
  skips `configOf`) killed; **H survived**: `viewer.js` `startOf` spreading `...options` again in place of `...levers`.
* **Gate** (*measured*): `PYTHON=.venv/bin/python scripts/gate.sh --quick` on `584924c02`, GATE OK in 873 s (contract and dispatch rigs on
  ts, ws, wasm; the viewer check). Skipped by name: `--quick`'s rebuild and absence checks (the author's whole gate ran them green), ingest's
  build (DICOM, optimal quality, native decode, the two ingests), namespace test, native painter and window, stacks end to end, the viewer's
  cross-codec arm and Firefox, nginx. Fixtures: the gate's own (3-frame viewer series, SwiftShader, fake sessions); one cloud container,
  headless Chromium, node 22.
* **Minors, not blockers**: M1 (mutant H) the lever strip in `startOf` is held by no gate step: `?opts={"refuseWebCodecs":true}` would fail
  connect with `unknown option`, and only `client/viewer/demo-check.mjs --refuse-webcodecs` (not in the gate) would see it; a check of
  `startOf`'s output, or that arm in the gate, closes it. M2: the lists-equal-reads test greps `cfg.<key>`; a later `const { a } = cfg` or
  `cfg?.a` would escape it. M3: `lab/viewer/view_frames.py`'s `viewWorkerAfterDownloader` arm is now refused by name, where it was ignored;
  that script's other arms are already refused by the levers (stale before this row). The author's stated departure (3), lab keys not
  refused by origin, stands on the `head.js` refusal read above; the owner may want it named when reading §5.

**For the owner, in plain words.** The new settings list does what it says: every setting the downloader uses is on it, nothing else gets
through, and the lab's experiments still pass their settings. The tests catch every deliberate break tried but one: if someone later undid the
line in the viewer that keeps three AV1-decoder switches out of the main settings, no automatic check would notice, and only a lab run with
those switches would fail. That is a small gap to close with one test, not a reason to hold the merge.
