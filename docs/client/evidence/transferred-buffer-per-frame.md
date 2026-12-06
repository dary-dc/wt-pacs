# A transferred buffer per frame

**Question:** Does a transferred `ArrayBuffer` per frame free memory that a `SharedArrayBuffer` does not?

*Moved 2026-11-14 from `docs/adr/frame-path.md` at `e5b20cba` (§Experiment 3: a transferred `ArrayBuffer` per frame),
word for word but for queue-row names. A bare §N or §Name is a section of that ADR: [its map](../../adr/frame-path.md)
names the file each now lives in. Choices 1–8 are [the cache's](cache-in-opfs.md#the-choices-and-what-decides-each).
The design these findings shape is [`../design.md`](../design.md).*

## Experiment 3: a transferred `ArrayBuffer` per frame (2026-10-29)

*Rank 3 of the ranked table of experiments beside the target (`claude/vw-experiments`, frame-path.md §Experiments
beside the target): `claude/frame-memory`'s (a′), against the `SharedArrayBuffer` the decoders write today. On this branch the target is
§3's* Built *above, so the experiment sits here. **Pre-registered, built, not run**; the run is a row of its own,
after a methodology review. The smoke below proves the arms run, and gives no number.*

**The claim.** V8 counts a `SharedArrayBuffer` as 0 bytes towards collection, so a frame the store lets go during a
fill is not freed until something else collects (`claude/frame-memory`'s M2 diagnostic: after a 2.03 GiB fill under a 256 MiB window,
2.4 GiB stayed resident until `gc()` ran in the decoder workers); a transferred `ArrayBuffer` is counted at its
length in the view worker, which then collects it. With a window, (a′)
bounds a fill's growth by the window plus the collector's slack: **predicted** 600–800 MiB on Chromium and 650–1 100
on Firefox, against 2.6–3.2 GiB shared on Chromium (`claude/frame-memory`'s M5). Its costs are predicted nil: the copy count is the same
(the decoder's one), and the transfer replaces the handle.

**What this build can test.** The want's store keeps every frame: the view worker passes no budget, and a budget
under a want is not built (§3, *Not built*; a step would want again what it evicted, and `ledger()` would hash only
what is held). With every frame held, both arms hold the whole series, so the claim's cell **W** needs two things
first: the store's window under a want (its own row) and M5's rig
(`claude/opfs-cache-fixes:lab/opfs-cache/run.mjs`, cell `m2`) carried to this build. Cell **T**, the costs, runs now.

**The arms.** One build, one setting, `pixels`, a connect option the lab sets per variant (`client/README.md`): absent,
`shared` (the default); `"transfer"`, each decoder writes the frame into an `ArrayBuffer` and transfers it to the
consumer. Both under `?view=worker`, both cross-origin isolated (dropping isolation is another change), the same
decoders, store and transport. **`shared′`** is `shared` under a second name: the A/A pair.

| cell | rig | sets, links, CPU | measured | arms |
| --- | --- | --- | --- | --- |
| **T** (costs) | `lab/av1/delivery/total-time/run.mjs`, viewer variants `"view": "worker"`, `"pixels"` per arm | `ct_nlst` (512²) and `dbt12_ea1141` (614×1359, the largest frames this rig has); `r50000` clean; 1× and 4×; Chromium and Firefox | fill (issue → every frame on screen), first (issue → first exact frame on screen: the opening frame, asked cold), exactness by the decoder's XXH3 and the rig's SHA-256, each worker's CPU ms | `shared`, `shared′`, `transfer` |
| **W** (the claim) | M5's rig as M5 states it: 80 × 3328×4096 (2.03 GiB) on loopback, a 256 MiB window, the browser tree's PSS each second, growth = peak less the value before the dial | Chromium and Firefox, 1× | growth, fill, exactness | the same three, and each again with every frame held (no window): the control |

**Order and rounds.** Cells, and the arms inside each, in `lab/order.mjs`'s Williams order per round, as the rig does;
a fresh browser profile and server per visit. 12 rounds; a cell VOID at 12 gets two more, then stays VOID.

**VOID**, per cell: in T, the median per-round `shared′`/`shared` fill ratio outside 0.98–1.02 or the median
|`shared′` − `shared`| first over 16.7 ms; in W, the median |`shared′` − `shared`| growth over 64 MiB (M5's bar). A visit
the relay marks VOID is dropped, as the rig does. A VOID cell is reported and rules nothing.

**Saturation guard.** The browser has cores 0–2 and the relay core 3. A T visit whose workers' CPU ms over its fill
exceed 0.9 × 3 cores × the fill's wall time is saturated; a cell with any saturated `shared` visit is reported as
saturated and rules nothing (4× with three decoders is where this is expected). In W a visit stops at 10 GiB of growth
and counts as failed: the container stops near 12 GiB (M2).

**The rule, stated before any data.**

* **T holds** if, in every cell neither VOID nor saturated, the median per-round `transfer`/`shared` fill ratio is ≤ 1.02,
  the median `transfer` − `shared` first is < 16.7 ms, and every frame of every visit of both arms is exact by both
  checks. An inexact frame under `transfer` alone is a defect, not a cost: the experiment stops.
* **W holds** if, on each engine, in every round not VOID, `transfer` completes, every frame is exact, and its growth is
  ≤ 608 MiB (M5's bar: the floor's 537, the A/A's 64, rounded up); and in the control, the median |`transfer` −
  `shared`| growth is ≤ 64 MiB (nothing kept by a clone where a transfer was meant).
* **Adopt** `transfer` as the default only if T and W both hold; `claude/frame-memory`'s (c), the slot ring, is then not built. **Reject**
  it if T fails, whatever W says, naming the regression. If T holds and W has not run, nothing changes and the setting
  stays off. If W fails, (c) stays `claude/frame-memory`'s recommendation, with the numbers. WebKit is not run (no build in the
  container): an adoption says so.

**Built.** `client/decode/frame-buffer.js` allocates a frame (`htj2k.js`, `av1-frame.js`) and names its transfer list;
`decoder.js` sets it from `init` and lists the buffer on the frame's and the preview's messages; the downloader passes
`pixels` to every decoder; the consumer wraps either buffer in its `bytes`. The total-time rig takes `"pixels"` per
variant; `client/viewer/check.mjs` takes `--opts`. Each check was mutated and its mutant failed:

| claim | check | mutant |
| --- | --- | --- |
| by default a frame is a `SharedArrayBuffer` on no transfer list; under `transfer` an `ArrayBuffer` that is its message's whole transfer list, samples and range intact; a later start without the setting is shared again | `client/decode/decoder.test.mjs`: `decoder.js` and `htj2k.js` as built over a stand-in OpenJPH glue | never listed; always shared; the setting never read; the frame's post without the list; the setting never reset |
| `pixels` reaches every decoder the downloader starts | `downloader.test.mjs` *pixelsReachTheDecoders* | `pixels` left out of `init` |
| a frame's `bytes` is a `Uint8Array` over its buffer, shared or transferred | `consumer.test.mjs` *bytesOverEitherBuffer* | the old wrap, shared buffers only |
| the setting reaches a browser's decoders | the viewer check with `--opts '{"pixels":"transfer"}'` | an allocation that throws under `transfer`: 11 failing |

The module's own default (`false`) is an equivalent mutant under `decoder.js`, which sets it at every start; it is
what a codec module used alone (`av1.test.mjs`) gets. (*Corrected 2026-12-03*, MEMORY-CHURN-CLOUD-FIX m5: on `claude/memory-churn` the
variable is `shared` in `frame-buffer.js`, default `false`, transferred; its mutant `shared = true` is the equivalent one, for the same
reason. There `"transfer"` is refused by the levers, as naming the default, and `"shared"` is the old arm.)

*2026-12-03 (MEMORY-CHURN-CLOUD):* a cell like W, within one load on the release's view worker in Chromium only, is measured in
[`navigation-memory.md`](navigation-memory.md) §7: a cine past the window piled shared frames to 5.0–9.7 GB in 90 s, transferred ones
stayed at 0.85–1.0 GB, and no slowdown of the fill or the first picture was resolved at n = 8 (up to 7 % not excluded, §7.2). T on Firefox and at 4× is still not run, so the rule above has not adopted it;
`claude/memory-churn` carries the default flipped, unmerged.

**Smoke, 2026-10-29, one round per arm, no number reported.** The total-time rig on a three-frame set of the
contract's 16-bit grey codestream (`r50000`, 1×, Chromium), variants `shared` and `transfer`: both complete, every
frame exact by both checks. The viewer check under `--view worker --opts '{"pixels":"transfer"}'`, filled with a cine
and on demand: complete, exact and drawn, no pixel reaching the page. Not smoked: Firefox, the 4× throttle, the sets
of cell T (they need `lab/av1/fetch_data.sh` and the AV1 tools), and W, which has no rig on this build.

## Cell T at 4×, Chromium, on the release (CLIENT-CALLS-T, 2026-12-06)

*Pre-registered 2026-12-06 15:14 UTC (`8b679c4c3`) by CLIENT-CALLS-T, before any row; the rows below this paragraph's commit are its run.*

**Why now.** Transferred frames are the default since `claude/memory-churn` (§7 of
[`navigation-memory.md`](navigation-memory.md)), timed at 1× only; the rule above asks T at 4× and on Firefox too.
This container has no Firefox (the environment ships Chromium alone), so **Firefox stays not run**; this is 4× on Chromium.

**Deviations from the cell as registered above** (*stated, not hidden*): the rig is `lab/viewer/memory-churn.mjs` on
`claude/release-2026-12-07` `972b5fe3b` (the release's own view worker; the total-time rig does not drive it), with a
4× slowdown of the whole browser tree by `lab/scripts/cpu_throttle.mjs` (each thread capped at a quarter of one CPU;
`--check` here: a worker's loop 215 → 628 ms, 2.9×; *corrected 2026-12-06*: without `cores` this is slow threads on a fast
4-core box, not a slow machine, so work spread over many threads, the decoders' 24 dav1d threads among them, is slowed less
than 4×; "4×" below names the setting); the series are `dbts_b1-q8-g1` (15 frames of 2560×3328 filled,
the window holding less than the series) and `dbts_a1-q8-g1-cut` (56 frames of 1142×1785, held whole), built by
`scripts/demo-series.sh`, not `ct_nlst` and `dbt12_ea1141`; first picture is the view worker's first `shown` (§7.2), not
the first exact frame.

**Arms**, each series' three together in a round, rotated so each is first in 3 of 9 rounds: `transfer` (the default),
`shared` (`pixels: "shared"`), `shared′` (the same setting under a second name: the A/A). 10 s of cine after the fill, as §7.2.
**9 rounds**, a fresh browser a load.

**The rule, before any row.** Per series, from per-round pairs:

* tolerance on the fill = the larger of 0.02 and |median(`shared′`/`shared`) − 1|; on the first picture, the larger of
  16.7 ms and |median(`shared′` − `shared`)|;
* **T holds at 4×** on a series if median(`transfer`/`shared`) fill ≤ 1 + its tolerance, median(`transfer` − `shared`)
  first ≤ its tolerance, the cine's decodes a second of `transfer` not below `shared`'s by more than 5 %, and every load
  of every arm completes with no error and no frame *not exact*;
* **saturated**: a series whose `shared` loads show the host over 90 % busy across the fill rules nothing;
* the 95 % interval (t, n − 1) of each ratio is reported beside it, as §7.2 does, and a cell whose A/A interval
  excludes 1 is reported as unresolved;
* T failing on either series is a regression of the default, named, for the owner; T holding changes nothing (the
  default stays) and leaves Firefox and a phone open.

**Rows** (*measured*, 2026-12-06 15:22–15:41 UTC): `lab/viewer/rows/client-calls-t-4x.jsonl`, 54 loads, none with an error
or capped; read by `lab/client-calls/cell_t_summary.py` (`lab/client-calls/rows/cell-t-4x-summary-2026-12-06.txt`).
Medians over the per-round pairs; intervals 95 % (t, 8).

| series | `shared` fill, first (ms) | A/A `shared′`/`shared` fill | `transfer`/`shared` fill | `transfer` − `shared` first | cine decodes a second, `transfer` / `shared` | by the rule |
| --- | --- | --- | --- | --- | --- | --- |
| `dbts_a1-q8-g1-cut` (held whole) | 1 696, 735 | 0.971 (0.921–1.058) | 1.017 (0.944–1.038), faster in 3 of 9 | −4 ms | no decode after the fill | **holds** |
| `dbts_b1-q8-g1` (window 15 of 50) | 2 622, 1 137 | 1.051 (**1.002–1.096**) | 1.097 (0.999–1.168), faster in 2 of 9 | +76 ms (tolerance 55) | 6.64 / 6.29 | **unresolved**: its A/A interval excludes 1 |

The host was at most 44 % busy at a `shared` fill's sample. *Corrected 2026-12-06*: that share runs from the previous
load's last sample (the browser's launch and the server's switch included), not over the fill alone, so it is diluted; and
under per-thread caps the rig saturates in each thread's quota, not in the host's busy share, so it shows no saturation
either way. Fills fell by about a fifth from the first rounds to
the last in every arm (2.9 → 2.1–2.7 s on `dbts_b1`), a drift the rotation spreads over the arms but 9 rounds do not
cancel. Views carry no digest, so "no frame not exact" checks nothing here.

**Verdict, scope** (*corrected in place 2026-12-06* after the cell's review: it read that `dbts_b1` was
**unresolved**, that "the default does not change (T failing is what would reverse it)", and gave only the A/A's word,
though the same rule's hold test failed on these rows, fill 1.097 > 1.051 and first +76 > 55 ms, and the summary script
prints "T at 4x FAILS"). At 4× on Chromium, transferred frames cost nothing shown on a series the window holds whole. On a
series larger than the window, the first 9 rounds are unresolved by the rule (their A/A interval excludes 1) with T
failing its hold test; the rerun below, with the order balanced by position, has an A/A interval that includes 1 and
**T fails at 4× on `dbts_b1`, on the fill** (`transfer`/`shared` median 1.106; first picture no cost). By the rule this is a
**regression of the default, named for the owner**: whether the default changes is the owner's (listed in the work
ledger's decisions of the week, on branch `claude/work-ledger`). Its size, pooled over 18 rounds, is about
4–6 % on the fill with a noise floor of the same order (below). A mechanism that would make it real (*theory*, not
tested): a transferred frame is counted by the collector, which is why it frees memory (§7); on threads each capped at a
quarter of a CPU those extra collections land in the fill's time. What decides it further: the same cell on a phone, where
the CPU is slow by nature, and on Firefox. Fixtures and limits: two DBT series of one dataset (`dbts_b1` 2560×3328,
10-bit, Q 8 G 1, 15 frames filled; `dbts_a1` 1142×1785, its cut view, 56), built by `scripts/demo-series.sh`; one 4-core
cloud container, headless Chromium of Playwright's build, software decode, SwiftShader, loopback, the browser's threads
capped by cgroup (a worker's loop slowed 2.9× by `--check`, not exactly 4×, and not a slow machine); no Firefox (not in
the container), no phone, no WebKit.

### Rerun on `dbts_b1`, balanced by position (the cell's review, 2026-12-06)

**Rows** (*measured*, 2026-12-06 16:47–16:57 UTC, by the review, in another 4-core cloud container): the same rig, setting
and series, 9 rounds of `dbts_b1`'s three arms in all six orders and then the reversed cycle, so each arm is in each
position 3 times (`lab/client-calls/cell_t_balanced.sh`); 27 loads, none with an error or capped:
`lab/viewer/rows/client-calls-t-4x-review.jsonl` and its summary on `claude/client-calls-t-review` `b992b8199`. Read by the
registered rule with `lab/client-calls/cell_t_summary.py`; the further ratios *derived* from the same rows. Medians over
the per-round pairs; the 95 % interval (t, 8) is the mean's, beside it.

| `dbts_b1-q8-g1`, 9 rounds | median | mean (95 %) | slower in |
| --- | --- | --- | --- |
| `shared` fill, first (ms) | 2 718, 1 249 | | |
| A/A `shared′`/`shared` fill | 1.054 | 1.024 (0.976–1.072) | |
| `transfer`/`shared` fill | **1.106** (tolerance 1.054) | 1.073 (1.011–1.136) | 8 of 9 |
| `transfer`/`shared′` fill (*derived*) | 1.050 | 1.049 (1.003–1.095) | 8 of 9 |
| `transfer` against both shared arms' mean, fill (*derived*) | 1.073 | 1.060 (1.011–1.110) | 7 of 9 |
| `transfer` − `shared` first | −23 ms (tolerance 44) | | |
| cine decodes a second, `transfer` / `shared` | 6.40 / 6.23 | | |

By the rule: the A/A interval includes 1, the first picture and the cine hold, the fill does not: **T fails at 4×**.

**Pooled, 18 rounds** (*derived*, the first run's 9 and these 9; the two runs differ in container and order, so this is a
reading, not the registered test): `transfer` against both shared arms' mean, fill median 1.061, mean 1.058 (1.019–1.097),
slower in 14 of 18; `transfer`/`shared` mean 1.078 (1.032–1.125); but the two identical shared arms differ too,
`shared′`/`shared` mean 1.037 (1.006–1.067). So the cost is about 4–6 % of the fill, with a noise floor between two
identical arms of the same order: real by the rule on this rig, small against what separates two identical arms.
