state: done
started: 2026-12-09 13:36 UTC
heartbeat: 2026-12-09 13:58 UTC
by: m8CRuwFa
outputs: findings here; docs/queue/API-V0-D2-PROBE-REVIEW/ (mutants.txt, per-commit.txt, gate-quick-deb80c254.txt, lab-run.txt); docs/lines/client.md; nothing pushed to claude/api-v0-d2, no PR
## Resume
Done 2026-12-09 13:58 UTC. Nothing to resume. No blocker, so no fix row.
## Result
`claude/api-v0-d2` at `deb80c254` (from `claude/release-v0` `5ae01d87e`) reviewed blind. **No blocker.**
* Each commit's claim re-run (measured, per-commit.txt): `tick` out and `valueAt` out break nothing; the door's first commit
  `26f976163` fails only the comment budget (view.js 0.20, 27/135), fixed at `825e589f9`; view 13/13 -> 14/14, controller 74/74,
  every lab/viewer unit test ok at each commit. Quick gate at the tip: **OK** in 628 s, 12 skips, all for this container's missing
  tools (ingest build, nginx, lavapipe, netem, cargo-audit, fixtures); viewer check through the door on TS and WASM passed.
  Not re-run: the whole gate with the decoders' rebuild (docker) and per commit; the probe's recaps show it OK on three commits.
* Callers: only `client/viewer/viewer.js` makes a `View`; it calls none of the seven moved or deleted names, before or after (read).
  The door's callers, `lab/viewer/hooks.js` (4) and `levers.js` (1), all moved; `client/viewer/check.mjs` calls `View` only through
  hooks.js's `runCheck` (`check`, `close`). Nothing the product calls is behind the door. Surface 22 -> 16 reproduced.
* The lab run for `ledger` and `cine` (lab-run.txt, measured): the tip posts the probe's result (3 exact frames, 14 boot stamps,
  10 draws in 1 s at 100 ms); with `cine` out of the door, no result and `no lab call "cine"`.
* m1: `client/view/clock.js` still accepts `source: "posted"` (line 14's doc: "ticks the page sends") and skips its own timers
  for it; with `tick` gone nothing can tick such a clock. Nothing sends it today (searched); delete the branch and the doc line.
* m2: the door's test checks `close` reaches the worker, not its page half (the triggers' abort, the downloaders' end): mutant R1
  (`close` sent through `#call`) survives (mutants.txt). Pre-existing: no test read `View.close`'s page half at `5ae01d87e`. The
  evidence page's "`close` not special-cased, killed" holds for its own form of that mutant only; one assertion on `terminated` closes it.
* n1: `docs/ARCHITECTURE.md` §Messages still says `close` is sent "on `View.close`"; it is now `View.lab("close")`.
* Fixtures and limits: one cloud container, headless Chromium (SwiftShader), the gate's 3-frame grey HTJ2K series; no Firefox,
  no real series, nothing timed (no product path changed: read).
* For the owner: the probe does what it says. The page that patients' images go through never called the seven names, so moving
  five behind `view.lab(...)` and deleting two changes nothing it does; the lab and the gate's check still reach inside the view
  worker through the one door, and I re-ran each step's tests, the gate and the probe's hand-run lab page to see that. Two small
  leftovers if you pick V2: a clock option that only `tick` could drive, and no test that closing the view also stops its
  downloaders (that gap was there before). V1 or V2 is still yours to decide.
