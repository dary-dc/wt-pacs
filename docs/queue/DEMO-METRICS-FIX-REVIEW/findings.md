## Re-review (DEMO-METRICS-FIX-REVIEW)

By a session that wrote none of PR 470, its review or its fix. It read `claude/demo-metrics` `914ebb386` against
`claude/eval-release` `23367a270`, then against `f939a78bf`. **Verdict: not merged. One blocker: PR 466 merged during
this review and the PR no longer merges onto the release. The code itself has no blocker. The fix loop goes on
(DEMO-METRICS-FIX-2, then -FIX-2-REVIEW).**

### The earlier findings: all closed (read, and measured where marked)

* **B1** was closed at the time. `914ebb386` merged the tip as of then, `23367a270` (PR 462). That merge commit came
  at 19:25 UTC, after DEMO-METRICS-FIX was marked done, and no ledger claim records it. Its one resolution is correct:
  the downloader uses its own local `now` (`performance.timeOrigin + performance.now()`, unchanged by PR 462 so the
  worker starts with one fetch fewer) for `lastByteAt`, and the consumer uses PR 462's `now()`.
* **B2** is closed (read). The panel has no counter of its own. Bandwidth is computed from the downloader's
  `arrivals.bytes` and the cached count from the consumer's `cached`. `bytesIn` and `count()` are gone. The panel
  labels its counts *decoded ahead* and *kept ahead*.
* **M1** is closed (read). Both READMEs now say the loss counts the client's sent packets (its asks and
  acknowledgements), not packets in the frames' direction.
* **m1** is closed (read). `pollMetrics` catches a rejected poll, shows the error and tries the next poll.
* **Mutants** (measured, on `914ebb386`, Node 22). `lab/demo-metrics/mut.sh` killed 9 of 9. This review added five
  mutants of its own (`mut-review.sh`): 4 killed (paint time not summed, decode time not summed, the reading
  direction ignored, `lastByteAt` not moved by kept-ahead frames) and 1 survived. The survivor is *cache reads timed
  as wire*. It is **equivalent**: a frame read from the cache never carries `wireMs` (`read()` stamps only
  `cacheRead`, and a refused read goes back to the wire without `cacheRead`), so the controller's `else` cannot
  change a result.

### Gate on the merged tree as of 23367a270 (measured)

`scripts/gate.sh` ran in full on `23367a270` with `--no-ff` `914ebb386` (the same tree as the branch), with
`PYTHON=.venv/bin/python`. Every step passed up to the decoders' rebuild. Docker Hub answered `429 Too Many Requests`
for the pinned `debian:bookworm-slim@sha256:7c7b2c96…`. The gate's own rebuild command was then run with the same
digest pulled from `mirror.gcr.io` (a local edit of `pins.sh`, reverted). Because the digest pins the base image's
bytes, the base was the same image: **rebuilt to the committed bytes**. The three absence checks were run by hand:
all OK. Skipped by name, as in earlier gates: the two ingests compared, DICOM to `.sbnd`, the stacks end to end,
optimal quality, the native decode, painter and window (no `ingest/tools.sh` build, no lavapipe or Xvfb), the
viewer's cross-codec arm and Firefox, and nginx. Log: `gate.txt`. This gate does **not** cover the new tip
`f939a78bf`.

### Timed against the new parent 23367a270 (measured)

The timing used `lab/demo-metrics/fill.sh`, with the four arms interleaved in Williams order. A and A2 are the parent
(A2 gives the noise floor), B is the branch with the panel off, and M is the branch with the panel on. The figures
are the median per-round difference against A, with a 95 % bootstrap interval, in ms:

| view | measure | rounds | A2 − A (floor) | B − A (off) | M − A (on) |
| --- | --- | --- | --- | --- | --- |
| worker | fill | 48 | +4 [−8, +19] | +11 [−12, +27] | +4 [−6, +24] |
| worker | first picture | 48 | −2 [−12, +8] | +5 [−7, +20] | −2 [−10, +13] |
| worker, `?window=v0` | fill | 16 | −21 [−42, +2] | −3 [−27, +9] | −2 [−30, +11] |
| worker, `?window=v0` | first picture | 16 | −10 [−42, +12] | −2 [−15, +3] | −6 [−24, +4] |
| page | fill | 16 | −2 [−18, +26] | +6 [−7, +11] | −1 [−15, +13] |
| page | first picture | 16 | +1 [−9, +14] | +4 [−1, +12] | −2 [−6, +5] |

**No slowdown.** Every interval includes zero, and each one is about as wide as the floor's. The fix's unresolved
+12 ms on the page's first picture with the panel on does not reappear here (−2 [−6, +5]). Rows and summaries:
`fill-review-*.tsv` and `*.summary.txt`.

### Blocker

* **B3. PR 466 (the page view's removal) merged at 19:34 UTC, during this review. On the new tip `f939a78bf`,
  `git merge --no-ff origin/claude/demo-metrics` conflicts in five files:** `client/view/controller.js` (the panel's
  `#time` and `metrics()` sit beside the removed page-view `link()`), `client/view/view.js` (the page `View` class
  that carried `metrics()` is gone: only `ViewWorker` remains), `client/viewer/check.mjs` (`--view` is gone, and
  `METRICS` was declared beside it), `client/README.md` (the `?view=` list), and `docs/lines/client.md`. These
  conflicts are structural, so the author resolves them, not the reviewer. Fix: merge `claude/eval-release` into
  `claude/demo-metrics` (no force-push). Keep `metrics()` on the path that remains (`ViewWorker` → the view worker's
  `CALLS.metrics` → `controller.metrics()`). Drop the page arm from `lab/demo-metrics/fill.sh`, or say why it stays.
  Run the full gate on the merged tree. Re-time the worker view against `f939a78bf` (plain and `?window=v0`). A
  slowdown blocks.

### Nits (no change asked)

* n1. The controller's `else` before the wire sum is redundant (see the equivalent mutant above). It can stay because
  it states the intent.
* n2. The root README's "(Firefox, not Chrome)" for `getStats` comes from documentation and is not measured here.
  MDN marks `WebTransport.getStats()` as not Baseline. The panel's fallback text (*not counted by this browser*)
  covers the case either way.
* n3. "mean download" is a frame's share of the wire during a fill: the time since any frame's last byte (m2, which
  the first review accepted as documented). On a phone link it reads lower than one frame's latency.

### Fixtures and limits

The fixture was one synthetic 200-frame HTJ2K `grey-16` series of tiny frames, served over loopback to headless
Chromium (the pre-installed Playwright build, on SwiftShader) on a 4-core cloud container. Server and browser shared
the host, and nothing past it is claimed. The series fits the memory window, so `?window=v0` never runs its keep
part. The round-trip and loss lines are not exercised (Chromium has no WebTransport `getStats`). There was no phone,
no real link and no Firefox. The gate and the timing cover the tree as of `23367a270`, not `f939a78bf`.

### For the owner, in plain words

The live panel is right: it uses the release's own counters, labels the browser's "loss" honestly, survives a failed
reading, and costs nothing measurable. 48 interleaved rounds on the release's view showed no difference larger than the
noise. It still cannot merge. While this review ran, the change that removes the old page view landed, and the panel
had added a few lines to that page view. Someone has to move those lines onto the one view that remains, which is
small but real authoring work, and then re-check and re-time it. That is the next row, DEMO-METRICS-FIX-2.
