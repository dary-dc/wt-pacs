# Lab hooks in the product: what each one is for

**The question.** The V0 inventory of 2026-12-05 (on the work ledger, §2) lists the lab switches that live in product modules (its
candidates 4 and 12) and asks of each whether it can go. This page answers it by deletion probes: delete one switch, move what only `lab/` or a test
needs there, run the gate, and record what broke and why. A probe is evidence about why a thing exists, **never the decision**:
nothing here is merged; the client's API options read it, and the owner decides.

**Protocol** (written 2026-12-06 by the worker that ran it, before the runs). Branch `claude/delete-lab-hooks` from
`claude/release-2026-12-04` `abc59e2c7`. One probe a commit. A probe that breaks what cannot be moved cheaply is committed and then
reverted, so history keeps it and the branch's tip stays green. The gate is `scripts/gate.sh` with `run` changed to record a failing
step and go on (so one run names every failure, not the first); each probe's own breakage is seen by running the steps it touches
with its removed tests still in place.

**Fixtures and their limits.** One 4-vCPU cloud container; headless Chromium; the gate's own fixtures (the smoke series, the
contract's fake sessions, the viewer check's synthetic series). Six gate steps skip here, as on the base: the DICOM ingest's
build, the fetched clips (`usb_cine`, `dbts_a1`), the end-to-end stack pages and the native decode; so the stack-to-page check
(the page and the view worker on real series) did not run for any probe. Nothing was timed: no probe changes what a deployed page
does except where marked, and none of the kept deletions was measured.

## Results

| # | switch | probe | what broke | why it exists | verdict (the probe's, not a decision) |
| --- | --- | --- | --- | --- | --- |
| 1 | downloader `startOnNeed` | `b3c61c639`, `5701ac1ca` | its own unit test only (2 checks) | decoders started on first need, measured as a trade-off (`docs/decode/README.md` §Not yet tried), an open owner decision (`docs/merge-readiness.md` H3) | **removable**; the test kept as the pool's asks-first and per-decoder clause (two mutants killed); two lab arms lose the flag |
| 2 | downloader `recycleAtBytes` | `8e69011fd` | two dispatch-rig clauses (`aSessionNearItsBudgetIsReplaced`, `aRecycledSessionTakesTheOwedAsk`): restored on the probe's tree, 2 checks fail over each of the TS and WASM clients (776/778, 94/96) | WebKit bug 319818's 16 MB stall (`docs/ARCHITECTURE.md` §Recycling before the stall): an outside fact, off by default, waiting for a device rule | removable from today's product, but **a chosen trade**: an outside fact worked around, which an iPhone check would need back |
| 3 | `readMin` (TS client's BYOB read) | `649658586` | its own tests: 2 failing in `ts/test`; its dispatch-rig clause, restored, still passes, since without `readMin` it tests the default reader again (a duplicate); 1 telemetry test renamed | −97 ms downloader CPU and −38 MB renderer peak a fill at 16 KB, off by default, an open owner decision (`docs/CLIENTS.md` §Reading a frame whole) | removable; the pinned bundle changes (`manifest.sha256`) |
| 4 | downloader `survival` overrides | `279806ae3`, reverted `7a5fab9f6` | 6 downloader unit checks, and every dispatch-rig survival clause by construction | the only way a test sets the deadlines (3 s stall, 5 tries) short | **keep**: a test seam, not a lab switch |
| 5 | downloader `cfg.transport` | `62b4dff36`, reverted `02df3ab98` | every downloader unit test that dials, every rig | **the product uses it**: `viewer.js` names the client (TS, WebSocket, WASM) through it (`docs/CLIENTS.md` §Choosing the client) | **keep**: the inventory's "lab switch" reading is wrong |
| 6a | `View.tick` and the worker's `tick` | `fa44282b1` | nothing (its own intent test, rewritten) | the page's ticks for the cine; nothing calls it | **removable** |
| 6b | `View`'s `lab` (watch, settle, check), `ledger`, `check` | `e73b1ce97`, reverted `631b960a7` | the viewer check (`view.check is not a function`), and `view.js` over the comment budget once its code shrank | the viewer check's and the lab harness's only channel into the view worker | **keep**: the gate's behaviour check stands on it |
| 7 | the view worker's lab half: `settle`, the `check` module imported from a URL, `ledger`, `Controller.ledger` | `634c146aa`, reverted `2760934a6` | the same viewer check (6b's other half) | the same channel, on the worker's side | **keep**, with 6b |
| 8 | server `lab_frame_cache.rs` (`lab-frame-cache`) | `d0503a651`, reverted `798b2880a` | the gate's "each closed arm's patch still applies" (`fit-zeroed.patch`, `ring-no-coop.patch`) | the disk-access bench's B1 arms (`docs/adr/disk-access.md` §13); compiled out of the default build | **keep** while the closed arms are kept reproducible |
| 9 | server `lab_levers.rs` (`lab-levers`) | `dac9c356b`, reverted `e2f909729` | `scripts/perf_counts.mjs` (the gate's perf counts serve every read as a miss through `--force-pool-reads`), the gate's `lab-levers` test step, the arms' patches, six lab rigs | ten lab flags; compiled out of the default build (`check_telemetry_absent.sh`) | **keep**: the gate's own performance guard needs it |

**Lines.** Kept deletions (1, 2, 3, 6a): product −123 +7; tests, rigs, lab and the rebuilt bundle −223 +37. The reverted probes would have removed 413
(lab levers) and 86 (frame cache) server lines, all compiled out of the default build already.

**Behaviour.** Probes 1, 2, 3 and 6a remove paths that are off in the product (`startOnNeed`, `recycleAtBytes`, `readMin` unset by
the page; `tick` uncalled): theory says the deployed page does the same work, and the viewer check and the contract's rig pass on
them (below). Not timed.

**Left by the probes.** After 9 the server would keep fields that only the levers set (`Sessions`' `advise_tile_names`, `stall`,
`cwnd_ahead`, `fill_resumes`, `ask_stream`; `TransportTuning`'s `reply_repeated_initial`, `segmentation_offload`): a second
candidate, not probed. Docs that
name a removed switch (`ARCHITECTURE.md`, `CLIENTS.md`, `levers.md`, `merge-readiness.md`) are not corrected: a probe is not an
adoption.

## The gate

Keep-going copy of `scripts/gate.sh` (full, browser steps included), one container, `PYTHON` the ingest's venv:

| tree | failing steps | skipped |
| --- | --- | --- |
| base `abc59e2c7` | the decoders' rebuild: Docker Hub refused the pinned base image's metadata (the environment; it passed on the next run) | 6: the DICOM ingest's build, the fetched clips, the end-to-end stack pages, the native decode, nginx's web-host check, the viewer's cross-codec arm |
| every probe kept, 6b and 7 in (`dbee465d3`) | the viewer check (`view.check is not a function`, from 6b and 7); the comment budget (`view.js`, from 6b); the page's own link | the same |

| the tip, 6b and 7 reverted (`594831054`) | none | the same 9 kinds as the base |

On the tip: the contract 244/244 across three clients and the race, the viewer check whole on Chromium over TS and WASM, the perf
counts (the client's asks, the server's forced-miss reads, the envelope bytes on 24 frames) 9 as in their baseline: the deletions kept
moved none of what the gate counts. The two failures of the second row name their probes, which are reverted.

**Why the viewer check needs a channel.** It judges what the page painted and holds from inside the view worker (each frame's
digest, the store, the ports that reached the page), and the view worker answers only messages it knows: 6b and 7 are that
message. A lab-only build of the view would remove them from the product at the cost of a second view to keep true; not tried.

**Why the lab levers stay compiled out but present.** The default build already refuses each flag (`check_telemetry_absent.sh`
and `the_default_build_refuses_every_lab_lever`), so the deployed server carries none; the cost is source in product modules, eight
`cfg` sites in `server.rs` and the fields only the levers set.

## For the owner

Ten lab switches were deleted one at a time to see what each one is holding up. Four can go: `startOnNeed` (start decoders lazily),
`recycleAtBytes` (swap the connection before an iPhone's 16 MB stall), `readMin` (read a frame in large chunks) and `View.tick`
(nothing calls it). They are off in the product today, so removing them changes nothing a reader sees; the gate stays green and its
counts of asks, disk reads and bytes do not move (counted, not timed). Two of the four are trades you left open (`startOnNeed`
saves decoder CPU, `readMin` saves about 97 ms of CPU and 38 MB a fill but can re-dial a very slow link), and `recycleAtBytes` is
the only answer we have for iPhones, so deleting it is a choice, not a cleanup. Six must stay, each for a named reason: the
`survival` overrides are how the tests shorten the 3 s timeouts; `cfg.transport` is how the page picks its TS, WebSocket or WASM
client, so it is product, not lab; `View`'s `lab`, `ledger` and `check` and the view worker's half are the only way the viewer
check sees inside the worker; the server's frame cache and lab levers are compiled out of the deployed server already, and the
gate's own performance guard needs `--force-pool-reads`. Every probe is a commit on `claude/delete-lab-hooks`, so any one can be
taken or left.
