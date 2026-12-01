# The demo path, simplified: proposals

Written 2026-11-11 by a session that had read none of the earlier reviews when §1 and §2 were written; §4 compares
with them afterwards. **Proposals only: nothing here is implemented, and no removal happens without the owner's yes.**

Read at `claude/demo-fixes-1` `daee0d1d` (the demo tip; `claude/demo-fixes-2` does not exist): `client/viewer`,
`client/view`, `client/paint`, `client/decode`, `client/transport` (`consumer.js`, `downloader.js`, `ts/`),
`server/dev-server.py`, `server/` (the flags and the session's shape; `read_path.rs` and the tests were not read
line by line), `README.md` §Demo, `client/README.md` §The viewer, `docs/lines/client.md`,
`docs/lines/optimal-quality.md`.

Every path below is a path at that commit; some are not on `main` yet.

**No claim below rests on a run of mine.** Each is a reading of the code at that commit: a `grep` that shows who
uses a thing, and the name of the test that would fail if the capability went. Where a proposal needs a measurement
to decide, it says which.

## 1. Essentials: what the demo does, in one path

A presenter has to be able to say this, and no more:

1. **The page** (`viewer/index.html`, `head.js`, `viewer.js`) reads the series' metadata and the transport file,
   then starts one **downloader** worker.
2. **The downloader** (`transport/downloader.js`) owns the WebTransport session (`transport/ts/`) and a pool of
   **decoder** workers. It asks the server for frames in the order the view wants them, hands each frame's coded
   bytes to a decoder, and forgets a frame once the view has acknowledged it.
3. **A decoder** (`decode/decoder.js`) decodes one frame (AV1 through WebCodecs, dav1d-WASM if WebCodecs refuses;
   HTJ2K through OpenJPH-WASM), hashes the pixels with XXH3 when the series has digests, and posts them straight to
   the view in shared memory.
4. **The view** (`view/controller.js` over `view/store.js`) holds the frames by index, knows the current frame, and
   paints it (`paint/paint-worker.js`: WebGL2, the DICOM window as a table).
5. **The pairing**: an optimal-quality series names its exact series. The page checks the two describe one source
   (`viewer/pair.js`), opens a second downloader on the exact series' server, and on **Lossless** asks that one frame;
   the label says *Lossless* only once the frame's digest matched and it was painted.

That is five boxes and one arrow between each. The code holds that shape, and it is sound. What makes it hard to
explain is not the shape but what is threaded through it:

| what a reader meets | where | how many |
| --- | --- | --- |
| two places the view can live, chosen by URL | `?view=page`, `?view=worker` | 2 of everything the view does |
| three ways the view asks the downloader | `fill`, `ask` + `cancel`, `want` | 3 |
| three writers of a cache that is off | `?writer=store`, `decoders`, `view` | 3, none on by default |
| two cines | `View.play` (the page's timer), `clock.js` `Cine` (four tick sources) | 2, one of them lab only |
| lab and check hooks inside the product page | `viewer.js` | about 100 of 330 lines |
| settings a URL can turn | `lab/viewer/levers.js` → `?opts=` | over 20 named in the code read |
| one clock helper, written out | `at`, `abs`, `now` | 7 definitions, 3 names |

## 2. The simplest shape that keeps every capability

Written before any earlier finding was read.

**One view: the view worker.** The owner's target (2026-10-28) is that frames never return to the main thread. Then
the page is only intents and events, and these go: the page's painter (`paint/painter.js`), the paint worker's own
message handler, the controller's page branch (`#asks`, `#steps`, the cancel dance in `show`), `heldAcks` and
`port` as options (they become the only way), and the second arm of every check. `View` and `ViewWorker` become one
class. This is the largest saving and the one that needs a decision the owner has reserved for the phone runs.

**One way to ask: the want.** `want(indices)` already expresses the other two: a fill is a want of the whole series,
an on-demand step is a want of one frame. With one view, `fill`, `ask` and `cancel` stay only for the exact series'
single-frame ask and the check's protocol. Whether the exact series' ask can also be a want of one frame is a
follow-up, not a requirement.

**One cache writer, chosen by its measurement, or none in the tree until it is chosen.** The cache is a decided
capability (OPFS, no re-decoding) that is not on: no page passes `?writer=` unless the lab does. Three writers are
kept switchable for a comparison. Once the comparison names one, the other two, their plumbing in `decoder.js` and
`consumer.js`, and the `writer` argument itself go.

**The page knows nothing of the lab or the check.** `viewer.js` builds the page and exposes one handle (the view,
the event stream, the counters it already keeps). The check and the lab harness load beside it and drive that handle,
instead of the page calling `lab.started?.()`, `lab.filled?.()`, `lab.finished?.()`, tracing steps, counting
messages and polling for the fill's end.

**Start-up has one order.** `pageDials`, `viewWorkerFirst`, `glAfterDial` and `shortRuns` are four switches for one
question (what starts first). The answer becomes the code; the switches go.

**One cine.** The product's cine is a page timer; the worker's `Cine` class and its four tick sources exist for the
lab's frame-clock study. Either the worker's clock becomes the product's (the target in `docs/lines/client.md`
§Open 2) with the one source the study chose, or it lives with the lab until then.

**Layers import downwards only.** `view/controller.js` imports `viewer/pair.js`; `decode/decoder.js` imports
`view/frame-file.js`; `view/cache.js` starts `viewer/store.js` as a worker; two unrelated files are both `store.js`.
`depthCut` and `CUT_DEPTH` belong beside the payload they describe, the cache files beside each other, and one of
the two stores takes another name.

**One command starts a pair.** Two servers and a static host, with a `sed` and five flags between them, is what
`demo-check.mjs` already starts by itself. A presenter should type an ID.

What stays exactly as it is, because it is already the simplest thing that does the job: the downloader's record
and queue, the survival path (stall, re-dial, the transport file followed across a restart), the decoder's check
and second decode, the paint module's two passes, the DICOM window table, the pairing check and the label's rule,
`dev-server.py`'s headers and policy, the server's session loop. None of these has a second implementation beside
it, and each has its reason one pointer away.

## 3. Proposals

Ranked by what each saves someone who must explain the demo. **Before** means safe before 2026-11-13; **after**
means it touches code the demo runs and waits for the freeze. Sizes are counted from the files at `daee0d1d`.

| # | proposal | saves | size | when |
| --- | --- | --- | --- | --- |
| P1 | one command starts a pair | the set-up is an ID, not three terminals | +1 script, README −50 lines | before |
| P2 | three doc statements the code contradicts, corrected in place | a presenter does not repeat them | docs, ~10 lines | before |
| P3 | the page knows nothing of the lab or the check | `viewer.js` reads top to bottom | ~100 lines out of the page | after |
| P4 | one way to ask, whichever view | one asking protocol to explain, not three | ~60 lines, one behaviour change | after, measured |
| P5 | one view | "where are the frames" has one answer | 250–600 lines | after, the owner's |
| P6 | start-up has one order | four switches become none | ~50 lines | after, with its timing |
| P7 | one cache writer | two writers and their plumbing go | ~110 lines, one file | after |
| P8 | one cine | the worker's clock class leaves the product | 85 lines, 4 intents | after |
| P9 | layers import downwards; one clock helper; one `store.js` | no surprise imports | mechanical | after |
| P10 | AV1 decode: what the ≤ 10-bit rule makes unreachable | two branches a presenter can skip | ~25 lines | after |
| P11 | the server's default build lists only what a deployment sets | `--help` is the product | ~30 lines | after |

### P1. One command starts a pair — before

*What goes.* README §Demo's three-terminal block and its phone twin (two copies of two `series-server` lines, a
`sed` into `target/exact-transport.json`, `dev-server.py` with four flags, an order to start them in).
`client/viewer/demo-check.mjs` `serve()` (at `daee0d1d`, lines 50–61 and on) already runs exactly those commands,
certificate first. One starter under `scripts/`, taking the series' ID, replaces the block, and `serve()` calls it so the two cannot drift.

*No capability lost.* The servers and their flags are unchanged; only who types them changes.
`demo-check.mjs` on the 20 optimal-quality series is the check, through the same starter. The phone block needs the
laptop's address in both transport files: one variable of the starter.

*Saves.* The presenter types one ID. "Why 4434" has one answer, in one file. *Size.* One short script; README −50.
*Risk.* Low: it changes how the servers start, not what they serve. The phone block is also being edited by the
phone set-up work, so it goes in with that or after.

### P2. Three statements the code contradicts — before, docs only

A presenter repeats what the docs say. These three are not what the demo tip does:

1. `client/README.md` §The viewer, *Frames*: "each frame checked `true` is also written to OPFS by a store worker
   … and past 256 MiB the frames on disk farthest from the current one leave memory". The same section, two
   paragraphs on, says there is no cache without a writer, which is the truth: `viewer.js` passes no writer unless
   the lab names one, and nothing passes `budget` to the controller (`grep budget client/viewer/viewer.js
   client/view/view-worker.js client/view/view.js`: nothing), so `FrameStore`'s budget is `Infinity` and no frame
   ever leaves memory.
2. `docs/lines/client.md` §State now says the view worker's controller holds "the cine clock". The product's cine is
   a timer on the page (`view.js` `View.play`); `clock.js` runs only when the lab calls `play` with a source.
3. `client/view/view.js`, on `play`: "Paced from the page for now; the clock moves into the view worker in a later
   row". A comment that carries the project's history, against `CLAUDE.md` §Comments; one word of code, so it waits
   for the freeze, but the fact belongs in `docs/lines/client.md` §Open 2, where it already is.

*No capability lost.* Words only; each is corrected in place, as `CLAUDE.md` §Docs asks. *Size.* About ten lines.

### P3. The page knows nothing of the lab or the check — after

*What goes from `viewer.js`* (about 100 of its 330 lines): the `lab` object and its refusal (19–30), `booted`
(31), the `boot` stamps (34, 109, 112, 157), the check's stop hooks and `?deadline=` (56–62), `seen`,
`carriesPixels`, `watch` (95–103), `lab.started` and `firstWant` (155, 169–170), the trace and `stepped`
(215–230), `report` (295–299) and the whole tail that polls for the fill's end and runs the check or the lab's
steps, cine and ledger (301–329). From `controller.js`: `ledger` (14 lines). From `view-worker.js` and `view.js`:
the `ledger`, `cine`, `play`, `tick`, `pause` entries.

*The shape instead.* The page ends by publishing one handle: the view, the event stream it already has (`on`),
and the counters it already keeps (`progress`, `shown`, `errors`). `head.js` already decides whether a lab or a
check is present; where one is, it loads that module beside the page, and the module drives the handle. For work
that must run beside the controller in the view worker, one entry already exists: `CALLS.check` imports a module
and runs a named phase with the controller. The ledger, the lab's cine and the test frames (`hold`) are phases of
that kind, so they need no entries of their own.

*No capability lost.* `client/viewer/run_check.sh` (each view, each client, cine and on demand) and
`lab/viewer/levers.test.mjs` (both at `daee0d1d`) pass unchanged; `demo-check.mjs` opens the page as a reader and must pass on the 20
series; one lab run (`lab/av1/delivery/total-time/run.mjs`) shows the ledger still arrives. Mutant: do not load
the check module, and the page check must fail while the demo check passes.

*Saves.* The page reads metadata → pair → connect → label → keys. The web image stops shipping check code.
*Size.* ~100 lines leave the page, ~30 leave the view layer, ~15 are added. *Risk.* Medium: the gate's browser
checks hang on these hooks, so a slip blinds the rehearsal. After the freeze.

### P4. One way to ask, whichever view — after, measured

*Today.* The controller has two bodies in `show` (`controller.js` 141–168). Where the store has a downloader
(the view worker) it states a **want**, and the store sends the misses. On the page it **asks** frame by frame,
tracks `#asks` and `#steps`, and on demand **cancels** before each new ask; the series itself arrives by a
**fill** named at connect. The downloader serves all three (`fill`, `ask` with `cancel`, `want`), and
`view/check.js` has two listeners and two step protocols to test both.

*What goes.* The page branch of `show`, `#asks`, `#steps`; `fill:` at the page's connect; one of `check.js`'s two
`listen` bodies and one of `stepsOnDemand`'s. The page connects as the view worker does: `want` at the start,
`store.link(client, want)`, acks held by the store. `Controller.show` becomes three lines. `fill`, `ask` and
`cancel` stay in the downloader for the exact series' single-frame ask and for the contract's clauses.

*No capability lost — to be shown, not assumed.* The want already carries both jobs under the view worker:
`controller.test.mjs` "worker view: the misses go to the downloader in the want's order, once", "worker view: a
frame of a replaced want is kept", "a scroll through a group after a jump into it asks nothing". But the page's
on-demand rule changes: today a new step cancels the ask before it ("the newest ask alone"); under a want the frame
already asked is kept. That is a behaviour change on `?fill=0`, the demo's on-demand step. **Deciding
measurement:** on-demand latency of a jump during the fill and of three quick steps, page view, the two asking
paths interleaved, on the three DBT volumes; latency only.

*Saves.* "How does the view get a frame" has one answer on both views, and the two views then differ only in which
thread runs the same controller. This is worth doing even if P5 is never decided. *Size.* ~60 lines and half of
`check.js`'s protocol. *Risk.* It changes the demo's default path, so not before 11-13.

### P5. One view — after, and the owner's

*Today.* `?view=page` is the default and what every demo check has run; `?view=worker` is the client line's target
(the owner, 2026-10-28). Both are kept, so `viewer.js` branches on `where`, `View` wraps either, and the gate runs
every viewer check twice.

*What goes, by the answer.*

* **The view worker is the one view:** `paint/painter.js` (62 lines), `paint-worker.js`'s own message handler (17),
  the `where` branches of `viewer.js`, `heldAcks` and `port` as options, the page arm of every check, and `View`
  folds into `ViewWorker`. About 250 lines, and half of `run_check.sh`'s matrix.
* **The page is the one view:** `view-worker.js` (168), `ViewWorker` (165 lines of `view.js`), and with it the place
  the decided OPFS cache lives. About 600 lines, but it undoes a decision, so this document does not propose it.

*What decides.* Not a correctness check alone. `docs/adr/frame-path.md` §7 kept the page as default by its own
rule: the view worker's first exact frame came later, by at least 16.7 ms in five decided cells, on cloud hosts
(indicative only). The start-order change that answers it (P6) is built and not timed. So the deciding runs are
§7's protocol again with that start order, and the phone runs the owner has set aside for this.

*No capability lost.* `demo-check.mjs --view worker` passes the 20 series (`docs/reviews/view-worker-check.md` at `daee0d1d`,
2026-11-11; correctness only), and `run_check.sh`'s worker rows pass in the gate.

*Until it is decided*, a presenter says one sentence: "the frames are held on the page; a worker is the target and
is off by default."

### P6. Start-up has one order — after, with its timing

*What goes.* `pageDials`, `viewWorkerFirst`, `glAfterDial`, `shortRuns`: four lab settings for one question,
threaded through `viewer.js` (`booted`, `firstWant`), `ViewWorker.boot` and its constructor, `ViewWorker.#link`
(`dialled`, `refuseUnstartable`, `startAndDial` on the page), `view-worker.js` (the `gl` promise that defers the
painter, `dialled`, `sent`), `FrameStore.link(downloader, sent)`, `DownloaderClient.connect`'s `dialled`, and the
downloader's `whole` test in `serveWant`. `run_check.sh` already runs all four on together as "the start's fix".

*The shape instead.* The timing run names the order; that order is the code, without a switch. If the fix wins,
the page always dials and the view worker always joins; if it loses, the four leave with their result in the ADR.
Folding them into one `lab` object, as an earlier finding suggests, keeps every branch and hides the count.

*No capability lost.* `run_check.sh`'s three "fix" rows become the plain rows. *Size.* ~50 lines over six files.
*Deciding measurement.* `docs/adr/frame-path.md` §7, *The view worker's start, timed*, already pre-registered.

### P7. One cache writer — after

*Today.* The cache is off unless the lab's `?writer=` names `store`, `decoders` or `view`. The ADR names `store`
(the packed file in a store worker) as the writer the cache will use when the owner turns it on
(`docs/adr/frame-path.md` §3, *Built*: "`store` (the default …)"), and a removal of the comparison's rig is prepared on
`claude/demo-clean`, which lists it as concluded.

*What goes.* `cache.js` `files()` (20 lines), `view/frame-file.js` (38), `decoder.js`'s `cache`, `write` and its
import from `view/` (~15), `consumer.js`'s `#writes`, `#written`, `writable` and `frame.write` (~10),
`view-worker.js`'s `cache:` option, `FrameStore`'s `write: f.write`, the `writer` argument itself, two of
`run_check.sh`'s three writer rows, and three of `levers.js`'s refusals.

*No capability lost.* The cache with the `store` writer keeps its tests: `controller.test.mjs` "cache: …" (seven
tests), `client/viewer/store.test.mjs` at `daee0d1d`, `run_check.sh --writer store --tabs`. *Needs the owner:* that the
comparison is closed for `decoders` and `view`. *Size.* ~110 lines and one file.

### P8. One cine — after

*What goes from the product tree.* `view/clock.js` (85 lines: `Cine`, four tick sources) and the view worker's
`play`, `tick`, `pause`, `cine` entries. The view worker's own comment says it: "A lab's cine on a clock it names;
the product's cine is the page's." They live with the frame-clock study until its rule
(`docs/adr/frame-path.md` §A frame clock in the view worker) names the source; then the product gets that one.

*No capability lost.* The product's cine is `View.play`, checked by `check.mjs --cine`. `clock.test.mjs` moves with
the class. *Size.* 85 lines and four entries, replaced under P3 by a phase beside the controller.

### P9. Layers, one clock helper, one `store.js` — after, mechanical

* `view/controller.js` imports `CUT_DEPTH` and `depthCut` from `viewer/pair.js`: the view reaches up into the page.
  They describe the payload; they belong in `decode/` beside it, and `pair.js` imports them from there.
* `decode/decoder.js` imports `view/frame-file.js` (goes with P7).
* `view/store.js` is the frames in memory; `viewer/store.js` is the OPFS store worker, started from `view/cache.js`.
  Two files, one name, two concepts; `docs/lines/client.md` already confuses them ("the OPFS cache (`store.js`)").
  The worker moves beside `cache.js` under a name of its own, defined in `docs/glossary.md`.
* `performance.timeOrigin + performance.now()` is defined seven times under three names (`at` ×4, `abs` ×2, `now`
  ×1). One export, one name.

*No capability lost.* Moves and renames; the unit tests of each module and the gate. *Risk.* Low, but it touches
demo files, so after the freeze.

### P10. AV1 decode: what the ≤ 10-bit rule makes unreachable — after

The owner's decision of 2026-11-11: an optimal-quality series is always ≤ 10 bits, and the stored form is a lab
option. In `decode/av1.js` that leaves two things reachable only from the lab:

* `refusedDeep` and `route`'s last two lines: a lossy payload over 10 bits tried on WebCodecs with no probe. On the
  product path every optimal-quality payload is ≤ 10 bits and takes the line above.
* `cfg.mixed` and the `av1-mixed` route: a third route name the overlay could show, never without `opts.mixed`.

With the earlier findings' `onePass` (decided on) and `reuseCopyBuffer` (decided off), that is four switches whose
answers are known. *No capability lost:* `client/decode/av1.test.mjs` names each branch; the tests of the removed
arms go with them and the stored form keeps its lab series. *Needs the owner:* that the stored form's rig no longer
needs the deep route in the product module. *Size.* ~25 lines.

**A question, not a proposal.** `consumer.js` takes `onPreview`, `decoder.js` posts a scalable payload's lower layer
as a preview, `av1-dav1d.js` walks the layers for it. No product page passes `onPreview`
(`grep -rl onPreview client lab`: `consumer.js`, the contract's `dispatch-rig.ts`, one lab page). The decided
approach is "no low-resolution preview". If that covers the scalable layer too, about 15 lines and one contract
clause go; if not, it stays and a presenter should know it is off the demo path.

### P11. The server's default build — after

Read less deeply than the client: the flags and the session's shape only. `--send-window-follows-cwnd` and
`--stream-mode per-frame-asks-first` are documented "Lab only" in their own doc comments yet parse in the default
build, while four other lab flags sit behind the `lab-levers` feature. They belong with those four.
*No capability lost:* the test `the_default_build_refuses_every_lab_lever` extended to them; the lab's scripts
build with the feature. Nothing else is proposed for the server: its session loop has one path, and the congestion
options are the owner's to keep.

## 4. Against the earlier findings

Read after §1 and §2 were pushed (`cb66cb3f`): `claude/demo-simplify:docs/lines/proposals.md` §Simplify (S1–S8),
`claude/demo-understand:docs/reviews/understand/` (`clean.md`, `defaults.md`, `names.md`), and the list on
`claude/demo-clean:docs/reviews/experiments-off.md`.

**Agree.**

* S3 (one starter) is P1, and both of us find it the one thing safe before the demo.
* S1 and `clean.md` §1 (the harness out of `viewer.js`) is P3; we count the same lines within ten.
* `clean.md` §3 on `onePass` and `reuseCopyBuffer`; `defaults.md` 5 on the server's lab flags (P11; it also names
  `--reply-repeated-initial`, which I did not check).
* `defaults.md` 4: `?opts=` is spread after `digests`, so a lab URL can turn the exactness check off. Spreading it
  first is one line and worth doing with P3.
* S4 and `names.md` 2: the grey *unchecked* mark beside *Optimal quality* is two signals for one fact. The owner's.
* `names.md` 3 (`showLossy` beside the label *Optimal quality*): yes.
* S6 (WebSocket and race bundles out of the product build), S8 (the `wasm` client stays): yes.

**Disagree.**

* **S2's decider.** S2 would retire the page view "if the worker passes" the 20-series check. That check is
  correctness. The ADR's own timing rule kept the page, on first-frame time; the view decision needs that rule run
  again with the start order of P6, and the phone runs. Passing 20 series is necessary, not sufficient.
* **`clean.md` §2, one `lab` object passed through.** Five named parameters becoming one opaque object makes the
  signature shorter and the code no simpler: every branch stays, and a reader can no longer see which exist. Decide
  each setting and delete it (P6), or move the work to a phase beside the controller (P3).
* **S1's lab entry page.** A second page that "starts the same modules with hooks" is a second copy of the start
  sequence to keep true. One page that publishes a handle has no copy.
* **`names.md` 1, `requestExactFrame` → `requestFrame` before anything else.** Right about the name, but 133
  occurrences in 48 files is the largest change on the list for one word. A glossary line now; the rename when P4
  has reduced the callers.

**Further.**

* **P4** has no counterpart: the earlier findings treat the two views as one fork. They are two forks, where the
  controller runs and how it asks, and the second can close without the owner choosing a view.
* **P7 and P8.** The earlier findings list the cache writers and the clock as part of the worker half; neither asks
  whether three writers and four tick sources are still needed there.
* **P2's corrections** and **P9's layering** (the view importing from the page, two `store.js`).
* **P10's deep route**, which the decision of 2026-11-11 afternoon made unreachable on the product path after the
  earlier findings were written.

## 5. If only one thing is done before 11-13

P1 and P2: one command, and three sentences made true. Everything else changes code the rehearsal checks stand on,
and none of it is needed to give the demo. For the demo itself, §1's five boxes are the explanation; the table
under them is the list of what a presenter may say is "off by default, and being decided".

*Fixtures and limits.* Nothing here was run. The checks named as evidence use: `run_check.sh`, a three-frame 16-bit
HTJ2K series made from the contract's frame, headless Chromium; `demo-check.mjs`, the 20 optimal-quality series of
three tomosynthesis volumes from one dataset (`dbts_a1`, `dbts_b1`, `dbts_c1`); no ultrasound cine; 4-core cloud
hosts without a GPU. The ADR's timing quoted in P5 is from cloud hosts and is indicative only.

## 6. 2026-12-01: the evaluation release, audited (SIMPLIFY-AUDIT)

Row SIMPLIFY-AUDIT of `claude/work-ledger:docs/queue-2026-11-30.md`. Read at `claude/eval-release` `1fdb51eb` (PR
450's head), read-only: **nothing built, nothing timed**. Run: `git grep`, `git ls-files`, `wc -l`,
`scripts/comment_budget.sh` (ok) and `scripts/check_lab_absent.sh` (OK) on that tree. *Code lines* below are the lines
of tracked `.rs .js .mjs .ts .py .sh .c .go .html` files, tests included; that set gives `lab/` 115 909 where the
brief's count gave 112 575. *Timed path* means the item's code runs in a cell that times the README's three speeds
(first picture, fill, jump), read from the code. Sources: §3's P1–P11, `docs/lines/coordination.md` §Unification
items 3–4, the downloader's and the page's settings, `final-state.md` §5 condition 4, PRs 411, 412, 424 and 449, and
the decision pages on `claude/reviews-2026-11-28`.

### 6.1 P1–P11 on the tip

| # | at `1fdb51eb` | left |
| --- | --- | --- |
| P1 | landed: `scripts/demo-pair.sh` and `demo-pair_test.sh` | — |
| P2 | 1 and 2 landed (`client/README.md` *Frames* describes the 256 MiB window now built; `docs/lines/client.md` no longer gives the worker the cine clock); 3 not | `client/view/view.js:47`, a history comment (C8) |
| P3 | mostly landed (CLEAN-PRODUCT: the hooks in `lab/viewer/hooks.js`; `viewer.js` 330 → 278 lines) | `lab.opts` is spread into every downloader's config (`viewer.js:156`): every setting below reaches the product through it |
| P4 | applies: the page view's `show` asks frame by frame, `#asks`, `#steps`, `cancel` (`controller.js:82–84`, `:187–206`) | folds into C1 |
| P5 | waits on VIEW-DECISION (today's phone round) | C1 |
| P6 | applies: 34 lines over six files; round 2 runs the view worker with all four on, "the start's fix" (`claude/phone-run-2:lab/devices/round_plan.mjs:23`) | folds into C1 |
| P7 | CACHE-DESIGN-1130's: its build brief deletes `cache.js`, `store-worker.js`, `frame-file.js` and their tests, −669 lines (`claude/cache-design-1130:docs/client/evidence/cache-plan.md` §11) | C2 |
| P8 | applies: `clock.js` `Cine` and the view worker's `play`, `tick`, `pause`; the product's cine is `View.play`, a page `setInterval` in both views (`view.js:47–51`), while round 2 times the lab's cine, `Cine` on the worker's own timer (`lab/viewer/levers.js` `cine`: `worker.play(fps, t0, "timeout")`) | folds into C1 |
| P9 | landed in part (PR 426): the depth cut in `decode/depth-cut.js`, the OPFS worker named `store-worker.js`, `now` exported by `clock.js` | `abs` still defined at `decoder.js:18` and `downloader.js:10` (C8); `decoder.js:7` imports `view/frame-file.js` (goes with C2) |
| P10 | applies: `refusedDeep` (`av1.js:35`), `cfg.mixed` and `av1-mixed` (`:73`, `:82`), `refuseWebCodecs` (`:39`); `onPreview` and the decoder's layer preview (`consumer.js:16–111`, `decoder.js:78`) | C5 |
| P11 | landed: the server's lab flags behind `lab-levers`, refused by the default build (`server/src/main.rs:134`) | — |

### 6.2 The items

Evidence is who uses the thing (`git grep` on the tip, `lab/` directories that PR 449 removes not counted), the test
that fails without it, and its lines. A *setting* is a key of `?opts=` or of the downloader's `cfg` that no product
file sets.

**The repository: what reaches `main` beside the product**

| # | what | evidence | timed path | action |
| --- | --- | --- | --- | --- |
| R1 | PRs 411 (the frame clock's lab arms), 412 (`handoff/`), 449 (36 `lab/` directories, 19 862 code lines by this count), then 424 (five lab crates in a workspace of their own) | Amendment 1 answered yes, 449 with no tags; row RELEASE-REMOVALS carries them | no | remove (queued; not asked again) |
| R2 | `lab/` after PR 449: 30 directories, 96 047 code lines (`av1` 40 761, `scripts` 10 300, `disk-access-bench` 6 620, `metadata-store` 5 724, `container-bench` 4 414, `window-harness` 3 517) | still tied to `main` (`docs/reviews/lab-off-main.md` §2, re-read): T1 8 workspace members, 16 `COPY` lines in `deploy/Containerfile` (424 cuts 5 members); T2 `server/Cargo.toml` → `lab/cc-classify`, `lab/server-telemetry`; T4 product checks import lab helpers (`client/paint/check.mjs:15` `lab/order.mjs`, `settle-check.mjs:12` `lab/opfs-cache/browser.mjs`, the dav1d scripts `lab/scripts/gen_frame_pnm.py`); T6 the demo's pairs and the stacks' fixtures come from `lab/av1/` (`scripts/demo-series.sh:20,28`, `scripts/stacks_end_to_end.sh:15`, `.github/workflows/gate.yml:48,84,90–97`); T7 11 of the gate's 59 steps; T8 3 248 lines of `docs/` name `lab/` | no (the absence check: OK) | keep out of `main`, after Friday (§6.3) |
| R3 | `docs/phone-rows/raw/`: the first phone run's counters and server traces, 19 files, 54 005 lines, 7.8 MB (`4e492c92`, 2026-11-11) | read by `lab/phone/rows.py` and `losses.py`; cited by 10 documents | no | keep out of `main`; the 10 documents cite them at `4e492c92` |
| R4 | `client/native/` (`native-fill`, `native-window`), paused (`paused-lines` items 1–3) | 3 203 code lines; a default member, copied into the image's build stage (`deploy/Containerfile:16`); 4 gate steps, two needing lavapipe; reads `lab/fixtures/window_grey16`; `paused-lines` item 3 wanted its lab settings out of `window.rs` and `count.rs` before `main` | no | keep out of `main`; a resume restores it from the removal's parent |
| R5 | the carrier's HTTP/3 listener, "experimental" (`carrier/src/quic.rs` 88 lines, feature `quic`: `h3`, `h3-quinn`, `quinn`) | one gate step; TCP (HTTPS) is the owner's link of 2026-10-11 (`docs/ingest/link.md`) | no | remove |
| R6 | dated records in `docs/`: `av1/queue.md` 4 708, `merge-readiness.md` 1 124, `lines/proposals.md` 1 522, `reviews-2026-11-1{0,1,3}.md` 794, `handoff-2026-10-3{0,1}.md` 328, `cloud-queue.md` 269 | the provenance `docs/levers.md` and `claude/eval-release:docs/defaults.md` cite (*cq 94*, *row 229*) | no | keep; DOCS-PAIRS (`unified-to-main` item 6) after Friday |

**The client**

| # | what | evidence | timed path | action |
| --- | --- | --- | --- | --- |
| C1 | one view (P5), with P4, P6 and P8 | if the **view worker** wins: `paint/painter.js` (62), the paint worker's own handler, the page branch of `show` (P4), `heldAcks` and `port` as options, the page arm of `run_check.sh`; `View` (`view.js:5–65`) folds into `ViewWorker`; P6's four become the code with no switch, as round 2 ran them; and the cine becomes the one round 2 timed, `Cine` on the worker's timer, `View.play`'s page timer going (a page timer waits behind the page's work in either view, so the product today does not run the cine the round measures). If the **page** wins: `view-worker.js` (173), `ViewWorker` (`view.js:66–232`), P6's four and `Cine` go; `View.play` stays; P4 still owed (a measured behaviour change, §3) | **yes**, all three | fold into one, timed interleaved against the parent |
| C2 | the cache's three writers (P7) | replaced, not kept beside, by CACHE-BUILD-MINIMAL (about 1 000 lines out, `cache-plan.md` §11) | yes | the cache row's, not a SIMPLIFY-BUILD row |
| C3 | the three ask-order settings awaiting the owner: `waitAhead`, `span`, `holdEveryOther` (`docs/client/design.md` *Settings awaiting the owner*) | 13 product lines; users `lab/viewer` (Experiment 1), `lab/av1` (1); ASK-MODEL: `waitAhead` "stays off for DBT", `span` and `holdEveryOther` "have no state to act on"; Amendment 1's scroll window (nearest first in the scroll's direction, no eviction) is the order they were candidates for | yes, off by default | remove |
| C4 | downloader settings a measurement closed: `refill` `"ask"` and the third mode (row 229 adopted `"head"`, `docs/WIRE.md` §An ask during a fill), `openingAsk: false` (on since 2026-10-02, measured), `wireBuffers` (a derived default; no lab user) | 8 product lines; their arms in `downloader.test.mjs` and the contract | yes, never taken by default | remove |
| C5 | the AV1 paths the ≤ 10-bit rule and "no low-resolution preview" leave unreachable: `refusedDeep`, `cfg.mixed` and `av1-mixed`, `refuseWebCodecs`, the scalable layer's preview (`onPreview`, `decoder.js:78`, `av1-dav1d.js` `picture`'s layers) | 22 product lines and one contract clause (`dispatch-rig.ts:41,110`); users: the stored form's rig (`lab/av1`), `lab/proposals` (`refuseWebCodecs`); P10's question is answered by the product direction ("a low-resolution preview is never re-proposed") | yes, the AV1 decode, never taken by default | remove |
| C6 | settings kept, each open or owned: `readMin` (the owner's, cq §Open), `startOnNeed` (a premise), `recycleAtBytes` (WebKit's 16 MB stall, `ARCHITECTURE.md` §The TCP fallback; off), `pixels: "transfer"` (Experiment 3, awaiting the owner), `settle` (the rigs' paint fence: 29 product lines and `paint/settle.js`, the instrument every *shown* time rests on), `survival` overrides (the tests') | — | yes | keep; SIMPLIFY-BUILD leaves them |
| C7 | the WebSocket fallback and the race: `ws-session.ts` 74, `race-session.ts` 40; the server's `websocket.rs` 228 and 49 lines in `server.rs`, `link.rs`, `main.rs`; the contract's 262 and `run_wire.sh`'s WebSocket half | **no page can load it**: `head.js`'s `CLIENTS` names `ts` and `wasm` only, and the deploy passes no `--websocket`; the owner's open question 3 of 11-30 recommends it built and off | no | keep, and say *unreachable from the page* where it says *off* |
| C8 | P9's and P2's leftovers: `abs` defined twice beside `clock.js`'s `now`; `view.js:47`'s history comment | one helper, three definitions | no | fold into one; drop the comment |

The WASM transport client (`client/transport/wasm/`) does the TS client's job, a tie (fill 120 against 125 ms), and
stays: the owner's word of 2026-10-16, "We want two product clients" (`docs/CLIENTS.md`). Not listed.

**The server**

| # | what | evidence | timed path | action |
| --- | --- | --- | --- | --- |
| S1 | lab levers inside `server/`, behind features: `transport/lab_levers.rs` 116, `media/lab_frame_cache.rs` 59, 57 `cfg(feature = "lab-…" / "telemetry")` lines, two optional dependencies on `lab/` crates, the `reply-repeated-initial` patch's lever | the default build carries none (the absence check); `final-state` condition 4 reads "no test lever outside `lab/`" | no | keep with `lab/` for Friday; they leave with R2, the lab branch carrying them |
| S2 | `--congestion` `cubic`, `bbr`, `bbr-bound` beside the default `cubic-restart`; `--stream-mode per-frame` | the owner's to keep (§3 P11; question 3 of 11-30, `bbr` an option); `per-frame` "stays a flag" (`docs/adr/stream-shape.md`) | no | keep |

**Ingest and tools**

| # | what | evidence | timed path | action |
| --- | --- | --- | --- | --- |
| I1 | the demo's optimal-quality writer and the stacks' fetch live in `lab/av1/` (`lab/av1/tools/ingest_coded.py`, 83 lines over `ingest/coded-frames/ingest.py`'s `coded()`; `fetch_data.sh`, `data.json`, `requirements.txt`) | R2's T6: `demo-series.sh`, `stacks_end_to_end.sh`, CI's fixture cache | no | move into `ingest/` and `fixtures/`, before R2 |
| I2 | two optimal-quality writers that disagree above 10 bits: `ingest.py` codes 12 bits at profile 2, `ingest/from-parser/src/optimal.rs` cuts or refuses | `claude/eval-release:docs/defaults.md` §Open; the owner's rule of 2026-11-11: an optimal-quality series is always ≤ 10 bits | no | fold into the product's rule |
| I3 | two HTJ2K ingests, the Python reference and `from-parser`, byte-identical | `same_test.py` in the gate; kept until the site's parser is read (`docs/FIXTURES.md` §A compiled ingest at the site) | no | keep |
| I4 | two readers of the parser's group file (audit item 5): `from-parser/src/group.rs` 72, `receiver/src/group.rs` 169 | `pacs-sync` row 8 (a key written twice refused, tested): yes, queued | no | fold into one in `common/`, after Friday |

**Names.** *View* (page, worker) and *cine* (`View.play`, `Cine`) each name two things until C1; the clock helper has
two names until C8. The glossary and UNIFIED-NAMES' list were not swept again here.

### 6.3 What `main` carries

**The product, its tests and gate, and the documents its defaults point to**: `server/`, `client/` without
`native/`, `common/`, `ingest/`, `carrier/` without its HTTP/3 listener, `tools/`, `deploy/`, `patched/`, `patches/`,
`fixtures/`, `scripts/`, and `docs/` without raw rows (R3).

**`lab/` stays on `main` for Friday, under the absence check, and moves to one `lab` branch next week**
(`lab-off-main.md` option B). Friday's release loses nothing by it: the check keeps every lab crate, source and
module out of the images and the default build (OK at `1fdb51eb`). Cutting the ties first is two days' work on the
gate and CI in the demo's week: T4's helpers into the product's test trees, T6 into `ingest/` and `fixtures/` (I1),
T1 and T2 out of the workspace (424 does five of eight; S1 goes with the rest), T7's 11 steps and the nightly job to
the lab branch's CI, and T8's citations rewritten to `<commit>:lab/…`, which `scripts/check_links.py` accepts.

**The archive, by pointer, not by tag** (the trade-off the owner asked for, Amendment 1). A commit pointer
(`e0dd6d4fb:lab/irtt/`) is exact, needs no ref, and `check_links.py` already accepts it. What a tag adds is a list of
what was removed; `git log --diff-filter=D --name-only -- lab/` gives that list with each removal's commit, so the
removal commit's message, naming each directory, is the index. A tag costs a ref and a step per removal and decides
nothing the pointer does not. Recommended: pointers, no new tags, the 33 existing tags left as they are.

**Its effect.** `claude/eval-release:docs/defaults.md` names `lab/` twice (the gzip row's `lab/page-open/README.md`, and the general
exclusion); both become `<commit>:` pointers; every other row points into `docs/`, which stays. The gate goes from 59
steps to 48, and to 43 with R4 and R5, and `gate.yml` loses `lab/av1/requirements.txt`, the two Go caches and the
fetch under `lab/av1/data`, once I1 has moved them. `perf-nightly.yml` runs `lab/` and moves with it. The measurement
history stays where `CLAUDE.md` puts numbers, in `docs/`; only raw rows leave (R3), and dated records wait for
DOCS-PAIRS (R6).

### 6.4 The PRs, by gain over risk

Each is a draft PR into `claude/eval-release`, reviewed by a session that wrote none of it, gate green, `--no-ff`
(the week's rule). A product change is timed interleaved against its parent on the cells it could move.

| PR | items | gain | risk |
| --- | --- | --- | --- |
| RELEASE-REMOVALS (queued) | R1 | ~20 000 lab lines, `handoff/`, five crates out of the lock | none: no product file |
| SIMPLIFY-BUILD-RAW | R3 | 54 005 lines, 7.8 MB out of `docs/` | none: citations by commit |
| SIMPLIFY-BUILD-PAUSED | R4, R5 | 3 291 lines, 5 gate steps, the lavapipe and `h3` dependencies | none to the browser path |
| SIMPLIFY-BUILD-SETTINGS | C3, C4, C5 | 43 product lines and their test arms; condition 4's "no test lever" closer | low: every removed branch is off by default; timed on fill and jump |
| SIMPLIFY-BUILD-ONE | C8, I2 | one helper, one rule above 10 bits | low |
| SIMPLIFY-BUILD-VIEW | C1 (after VIEW-DECISION) | 250–600 lines, half of `run_check.sh`'s matrix, one cine, one ask path | the highest: all three speeds; its own review |

After Friday: R2 with I1 and S1 (the lab branch), I4, R6. C2 is CACHE-BUILD-MINIMAL's; C6, C7, S2, I3 stay.

### 6.5 For the owner

**Yes or no**, one line each, by gain over risk; *yes* means as proposed, and the recommendation is yes on every line.

1. R3: the first phone run's raw logs (54 005 lines in `docs/phone-rows/raw/`) leave `main`; the docs cite them by commit.
2. R4: the paused native client (3 203 lines, 4 gate steps) leaves `main` until it resumes.
3. R5: the carrier's experimental HTTP/3 listener leaves; TCP stays the link.
4. C4: the downloader's settings a measurement already closed (`refill` modes, `openingAsk: false`, `wireBuffers`) leave.
5. C5: the AV1 paths nothing reaches (the deep route, the mixed route, `refuseWebCodecs`, the layer preview) leave.
6. C3: `waitAhead`, `span` and `holdEveryOther`, which wait on you, leave; the scroll window replaces them.
7. C8 and I2: one clock helper; both optimal-quality writers follow your ≤ 10-bit rule.
8. C1: after today's round, one view: the other view's code, the page's ask-by-ask path, the four start switches and the second cine leave (if the worker wins, its timer becomes the product's cine, as measured).
9. R2: `lab/` stays on `main` for Friday and moves to one lab branch next week, by commit pointers, no new archive tags.
10. C7: the WebSocket fallback stays built and off, said to be unreachable from the page until a page can choose it.
11. S1: the server's lab levers stay behind their features until `lab/` moves.
12. R6: dated records stay in `docs/` until DOCS-PAIRS.

**In plain words.** The release is the product plus a large measuring kit. The product's server and client are about 29 000
lines; the kit in `lab/` is about 96 000 even after the removal you approved (PR 449). The kit never reaches a user, a check
proves it, so it costs only readers' attention and gate time. Moving it off `main` is right but touches the gate and
CI, so this list leaves it for next week and keeps Friday safe (9). The smaller items are of three kinds. First,
things that are finished or paused but still in the tree: the raw logs of the first phone run, which documents can
cite by commit instead (1); the native client you paused (2); an HTTP/3 upload path you decided against in October
(3). Removing them touches nothing a browser runs. Second, settings left over from experiments: each was a switch
for a comparison that is now decided, or for a case that can no longer happen, such as a lossy frame over 10 bits or
a low-resolution preview (4, 5, 6). They are all off by default, so removing them should not change speed; each
removal is still timed against its parent. Third, one job done twice: a time helper written three times, and two
ingest scripts that give different answers above 10 bits, which your rule already settles (7). The largest saving is
the view (8): today two complete views live side by side, and after today's phone round one of them, with its
start-up switches and its second cine, can go; it is the riskiest change, because it is on every path that is timed,
so it gets its own build, timing and review on Wednesday. One thing it fixes on the way: the cine the round times
runs on the view worker's own timer, but the product's cine button drives a timer on the page, which a busy page
delays in either view; if the worker wins, its timer becomes the button's, so the product plays what was measured. Lines 10–12 keep things on purpose: the WebSocket fallback
is finished work for networks that block UDP (note that today no page can pick it), the server's lab switches are
compiled only into lab builds, and the dated records are where the numbers in `docs/` come from.

*Fixtures and limits.* Nothing run but the reads above; nothing timed, so every speed claim is read from the code
(a branch off by default). The trace is static, as PR 449's was: a path built from parts at run time would be
missed. Owed runs' branches were not re-read beyond `claude/phone-run-2` and `claude/cache-design-1130`. Counts are
this section's method (§6's first paragraph), which differs from the brief's for `lab/`.
