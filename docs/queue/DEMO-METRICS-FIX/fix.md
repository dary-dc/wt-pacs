## Fix (DEMO-METRICS-FIX)

By a session that wrote neither PR 470 nor its review. Commits on `claude/demo-metrics`: `1bf81fdce` (the merge of
`claude/eval-release` `86f19817d`, with B2, M1 and m1), `c1cb41e63` (`fill.sh`'s `WINDOW` and `VIEWS`), `46117b824`
(the timing rows and `summary.py`), `5724bc2ed` (the line doc).

* **B1, closed.** `claude/eval-release` merged into the branch (`--no-ff`, no force-push); the eight conflicts resolved
  on the release's side and the panel re-applied on it. The branch now holds the tip, so the PR merges without conflict.
* **B2, closed.** The panel keeps no counter of its own. Bandwidth: the downloader's `arrivals` (the frames' coded
  bytes, no envelope: the panel says *of the frames' coded bytes* in `client/README.md`); `bytesIn` removed. Frames
  cached: the consumer's `cached` (frames the cache took this visit, of them kept ahead under `?window=v0`); the
  cache's `count()` removed. The panel's first line now says **decoded ahead** (the controller's store, as before), and
  its second says how many of the cached frames were **kept ahead**, so under `?window=v0` both are on screen, each
  named. A frame's wire time now starts at its ask or at **any** frame's last byte, the later, kept-ahead frames
  included (before, a kept-ahead arrival did not move the start).
  Limit of the count: frames found on disk from an earlier visit are not in *cached* (the cache did not take them this
  visit); they show as *read from the cache* once used.
* **M1, closed.** Both READMEs say the loss is of the client's sent packets (asks and acknowledgements), not the
  frames' direction; the panel's text (*lost X of Y sent*) is unchanged.
* **m1, closed.** A rejected `view.metrics()` is shown on the panel (`metrics: <reason>`) and the next poll is tried.
  Not unit-tested (it lives in `viewer.js`, browser only); read, and the browser check passes.
* **Mutants**, `lab/demo-metrics/mut.sh`, each applied alone: 9 of 9 killed (the wire time from the ask alone; metrics
  without the link; without `arrivals`; the consumer's `cached` not attached; an ended client leaving a poll
  waiting; the controller dropping `arrivals`; the kept-ahead count not shown; Mbit/s without its ×8; an ended poll's
  missing bytes read as 0).

**Timing** (measured; `lab/demo-metrics/fill.sh`, interleaved Williams order, A and A2 = the parent `86f19817d`, B =
this branch with the panel off, M = on; medians of per-round differences against A with 95 % bootstrap intervals,
`lab/demo-metrics/summary.py`; rows and summaries `lab/demo-metrics/rows/fill-fix-1202.*`, `fill-fix-v0-1202.*`,
`fill-fix-page2-1202.*`):

| view | measure | A2 − A (floor) | B − A (off) | M − A (on) |
| --- | --- | --- | --- | --- |
| worker | fill | −7 [−28, +25] | −3 [−46, +20] | −14 [−36, +1] |
| worker | first picture | −6 [−27, +19] | −2 [−30, +4] | −10 [−16, −2] |
| worker, `?window=v0` | fill | −10 [−30, +15] | −7 [−19, +1] | −22 [−30, −8] |
| worker, `?window=v0` | first picture | −7 [−28, +12] | −12 [−20, −1] | −6 [−26, −1] |
| page (32 rounds) | fill | −8 [−24, −1] | −4 [−13, +8] | +2 [−17, +20] |
| page (32 rounds) | first picture | −2 [−12, +15] | +2 [−11, +18] | +12 [−3, +28] |

ms; 16 rounds each but the page's 32 (the first 16 read +17 ms for B's first picture, unresolved, so 16 more were
run and pooled). **No slowdown**: no interval lies above zero. The page view's first picture with the panel on, +12
ms, is unresolved and under the 30 ms floor the PR's first timing used; the panel is off by default, and the view
worker is the release's view. Fixtures and limits: one synthetic 200-frame HTJ2K `grey-16` series (tiny frames) over
loopback, headless Chromium 158 on SwiftShader, a 4-core cloud host; the series fits the memory window, so
`?window=v0`'s keep part never runs and its *kept ahead* count is 0 here; a ~0.3 s fill sees at most one poll; the
round trip and loss lines are not exercised (Chromium 158 has no WebTransport `getStats`); both arms used one
server build. No phone, no real link.

**Gate**: `scripts/gate.sh` (full, with `PYTHON=.venv/bin/python`) on `claude/demo-metrics`, which contains the tip `86f19817d` (so the branch is the merged tree): every step green up to the decoders' rebuild, 54 steps; the rebuild **did not run**: Docker Hub answered `429 Too Many Requests` for the pinned `debian:bookworm-slim` base, twice (an environment limit; this PR changes nothing under `client/decode`, `ingest`, `server` or `common`, and the committed decoder builds passed their manifest check in the gate's first step). The three absence checks after it were run by hand: all OK. Skipped by name: the native painter and window checks (no lavapipe, Xvfb), the stacks end to end (fixtures not fetched), the viewer's cross-codec arm and Firefox, the web host's check (no nginx). The reviewer reruns the rebuild where Docker Hub answers.

**For the owner, in plain words.** The live panel now reads the release's own counters instead of keeping its own:
the bytes that came in are the downloader's count of the frames' coded bytes, and the frames cached are the count the
cache already reports, split into those decoded ahead of you and those only kept on disk ahead of you (the window v0
setting). The "loss" line is documented as the loss of the few small packets the browser sends, not of the image
data coming down. A failed reading no longer freezes the panel. Timed again against today's release, the panel costs
nothing measurable in the view the release uses; on the page view, which is being removed, its effect on the first picture
is too small to tell apart from noise.
