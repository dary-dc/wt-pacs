# What the product carries that only the lab uses

*A census, 2026-12-25, read from the code at `claude/release-v0` `2b7610d05` and from the open branches; nothing run,
nothing removed. Each verdict is a recommendation for the owner. The owner asked, of decoding one frame on several threads:
"Do we even use that?"*

**Decision.** What leaves the product tree, what moves to `lab/`, what stays and why, and what the app routes need not
carry. Possible outcomes for each piece: *remove* (no user), *move to `lab/`* (a lab user, no product user), *keep* (a
product user, an owner's standing word, or a pending run that needs it, named).

**Cited, not listed again.** [`paths-inventory.md`](paths-inventory.md) (every switch with more than one path, 2026-12-21,
C1–C16, S1–S13, D1–D13, its §Proposals and §Product and lab), [`surface-census.md`](surface-census.md) and
[`surface-census/`](surface-census/client.md) (what no client sends or reads; its candidates since removed by four merged
changes), [`client/evidence/isolation-need.md`](client/evidence/isolation-need.md) (what needs cross-origin isolation),
and `docs/app/decision.md` §7 on `claude/native-transport-decision` (what native removes, and the removals held for the
owner's yes: the byte-triggered recycle with `--stall-after-bytes`, `--opening-ask`, `frame:N`, the address's two readers).
This page adds the threads question, `ingest/`, the state of each earlier candidate at `2b7610d05`, and what the queue
carries into the app routes.

## 1. Threads on one frame, and shared pixels

**Who sets it: nobody in the product** (read). The product's decoders are single-threaded builds: dav1d `-msimd128`
without `-pthread`, OpenJPH 0.31.0 likewise (`client/decode/wasm/build/inside.sh`); the committed glue
`client/decode/wasm/built/{dav1d,openjph}/*.js` names no `SharedArrayBuffer`, no `Atomics`, no `pthread` (`grep -c`, 0 each).
No product page, default or operator's setting asks for a thread or a shared frame.

| piece | where (lines) | who uses it | measured gain | verdict |
| --- | --- | --- | --- | --- |
| dav1d's thread count | `av1-dav1d.js:16` `d.threads ?? 1`; `dav1d_wrap.c:12–15` `av1_open(threads)` | the product passes nothing (1); the lab's audit passes 1 (`lab/av1/audit/c_arm.js:81`); only `exact.mjs` and `dav1d.mjs` ask for 4, on the lab's own build | none on the product's frames: **×1.00 with two threads and no tiles** (`av1@2`, ×0.96–1.04, `lab/av1/decode/settings/README.md` §Screen, headless Chromium 141, 3 cores); with tiles ×0.37–0.68 a frame, but the ingest writes no tiles (`ingest/coded-frames/ingest.py`, `from-parser/src/optimal.rs`: no tile flag, read) and on a fill every variant is −3 to +4 % ("the decoder's total CPU work sets the fill's time", same README §Fill) | product: `1`, the option gone (**remove**); the wrapper's argument **keep** (the lab's `simd-mt` build uses it) |
| `mainScriptUrlOrBlob` | `av1-dav1d.js:15`, `htj2k.js:37–38` (with its comment) | read only by a `-pthread` glue: the product's glue never reads it; the lab's threaded HTJ2K variants loaded through the product's decoder worker (`lab/av1/delivery/total-time/run.mjs:103`, `top-first/run.mjs:104`, the builds of `lab/decode-bench/wasm/build.sh`); **and** the contract's `flip-glue.js:8`, which reads it as a channel for `?all` | see the next row | **move to `lab/`**: the product drops it; the lab's variant glue gets it from the lab's own loader, and `flip-glue.js` takes `?all` from its own URL |
| the threaded HTJ2K pool | `lab/av1/decode/htj2k-profile/cb-threads.patch`, `lab/av1/decode/htj2k-threads/` | the lab only; not adopted (`docs/decode/README.md` §A build of our own: "Adopted: the single-threaded build") | **17–30 % off one frame from 1914×2572 up**, two threads, 4×; 2–19 % below that and not every round; **a fill under 3 %**, slower nowhere (`docs/decode/README.md` §Code-blocks on threads, headless Chromium 141, 4 cores, 50 Mbit and `lte-good`) | **keep in `lab/`** (it is there) |
| dav1d `simd-mt` | `client/decode/wasm/dav1d/build.sh:7,18,90`, `exact.mjs:16,67`, its `README.md:38–42` | lab: `lab/av1/decode/settings/`, `lab/av1/delivery/fill/`, `lab/devices/ios-shell-probe/` (the device kit); nothing in the gate builds it | as the first row | **keep**: the owner's word on the dav1d tooling, "the wasm client along with everything it needs, including decoders and build tools, is considered another product path. We keep them" (2026-10-16, [`CLIENTS.md`](CLIENTS.md)); the README's "which the client already has for its `SharedArrayBuffer`s" is stale (isolation-need) |
| `pixels: "shared"` | `frame-buffer.js` (the branch, 3 of 9 lines), `decoder.js:19`, `consumer.js:39` (`LAB_KEYS`), `decoder.test.mjs:54–58`; the lab's refusal `lab/viewer/levers.js:19–20` and its test | the lab: `lab/phone/viewer_cells.py:57`, cell M of the phone sitting | the phone run is pre-registered and not run; theory predicts its rule removes the arm (a tie on fills, a handle's move, [`exact-decode-and-frame-memory-on-a-phone.md`](client/evidence/exact-decode-and-frame-memory-on-a-phone.md) Q2) | **keep until that run**, then remove by its rule, which already lists what goes |
| the isolation headers | `deploy/nginx/wt-pacs.conf.template:28–29` and CORP, `check_equivalence.sh:150`, `deploy.sh:31`, `deploy_test.sh:46`, `BY-HAND.md:93`, `NEW-MACHINE.md:64`, `README.md:194,605–610` | nothing the product runs (isolation-need §1); the lab's `wait` clock and shared pixels, which the lab's own servers (`server/dev-server.py`, `client/paint/check.mjs`, `client/viewer/crafted.mjs`, the decode checks) isolate themselves | none | **the owner's**, already asked (isolation-need §3); this census adds one reason against keeping them: a threaded decoder is the only product use they could ever serve, and no product frame gains from one |

**The case for keeping threads, as strongly as it can be put.** Phones first: a phone's exact fill is decode-bound
below about 212 Mbit/s (*theory*, the phone page above), so a phone pays decode time a desktop on these links does not.
The first picture of a large frame — a mammogram 3328×4096, a projection 1914×2572 — is one frame on one decoder while the
others idle, and there two threads took 17–30 % off (*measured*, desktop Chromium, HTJ2K pool). A jump to a large frame is
the same case. **Against it:** (a) a fill already uses every core through three decoders, one frame each, so threads
inside a frame move a fill by under 3 % (*measured*) and by nothing when the cores are busy (*theory*); (b) the gain is
HTJ2K's, from a patch of ours to OpenJPH the product does not carry; dav1d gains nothing without tiles, and tiles cost
bytes the product has not taken; (c) threads need a cross-origin-isolated page, which an iPhone app's own page is not on
the WebKit read (*derived*, `docs/native/evidence/ios-shell.md` on `claude/ios-page-threads`), so on the first platform the
gain may not be reachable at all; (d) no phone has timed one frame on two threads. **What would change it:** a phone's
first picture of the largest frame measured slow enough that a reader waits on its decode, not its bytes.

**How it serves the value statement.** A product that decodes each frame on one thread is one that runs unchanged in a
browser, an app's page and any web view; the threads' only claimed gain is on one frame, and it has not been shown on a
phone.

## 2. The rest of the tree

Searched as `paths-inventory.md` §How it was found was, over `client/`, `server/src`, `common/`, `deploy/` and `ingest/`,
then each name over `lab/`, `scripts/`, `.github/` and the lab scripts of the 225 branches not merged into the release with a
commit since 2026-12-10. "Last edit" is the newest non-merge commit to a script that passes it, not a run date: the
release's history merges many of these files at `a7a6e2d02` (2026-12-09), so "≤ 12-09" means no edit since.

| piece | where | who uses it | last edit of a user | cost | verdict |
| --- | --- | --- | --- | --- | --- |
| `--fill-resumes-after-asks` | `lab_levers.rs:34–36`, its branch, `main.rs:137,164` | **nobody**: no script in the tree or on the open branches (search below); named only as a design at its best on paper (`claude/messages-by-metrics:docs/design/protocol-metrics.md`, which recommends today's messages) | — | a lever's branch in the read path and its tests, in every `lab-levers` test build the gate runs (`scripts/gate.sh:442`) | **remove** (paths-inventory S6 proposed it) |
| `--hold-sessions` | `lab_levers.rs:17`, `link.rs` | **nobody runs it**: two `lab/disk-access-bench/arms/*.patch` carry it as context; the open branches' `lab/dial-deadline/run.mjs` is a removed harness (at `e0dd6d4fb`) on five stale tool branches | ≤ 12-09 | as above | **remove**, the two patches' context refreshed (paths-inventory S6) |
| `--advise-tile-names` | `lab_levers.rs:31–33`, `read_path.rs` | `lab/disk-access-bench/tile_advice_ab.py` only; its measurement closed "not adopted" (`server/README.md:153`, `adr/disk-access.md` §9) | ≤ 12-09 | as above | **remove** with its script; the closed result stays in its doc |
| the other `lab-levers` (`--force-pool-reads`, `--segmentation-offload`, `--send-window-follows-cwnd`, `--send-window-bytes`, `--initial-rtt-ms`) | `lab_levers.rs` | lab scripts by name (e.g. `lab/scripts/cold_series.sh`, `lab/transport-waste/run.mjs`, `lab/ranked-deep-cause/run.mjs`, `lab/asks-first/run.mjs`, `lab/scripts/controller_cells.sh`) | 12-22 to 12-24 | off the product build | **keep** (live) |
| `--stall-after-bytes`, `recycleAtBytes` | | | | | cited: decision.md §7, held for the owner's yes |
| `startOnNeed` | `downloader.js:69,206–208,889`, its test | `lab/av1/delivery/top-first/run.mjs`, `total-time/run.mjs`, `lab/decode-bench/netrules/arms.sh` | 12-22 | 6 lines and a test in the shipped downloader | **keep** while those harnesses pass it; a candidate at their next retirement |
| `readMin` | the sessions' read option; `dispatch-rig.ts:584–586` | `lab/downloader-cost/` and the contract clause | 12-22 | one clause | **keep** (a contract clause is its user) |
| `perDecoder`, `askDepth` | `PRODUCT_KEYS`, set only by tests | `askDepth` is the lever of a pending fix row (the ask depth by the link) | — | none | **keep**; surface-census client C9's move to `LAB_KEYS` still stands |
| `transportFileOnFailure` (*corrected 2026-12-25*: `networkChange` gone, its `redial` every page's, [`redial-after-a-drop.md`](transport/evidence/redial-after-a-drop.md) §6) | `transportFileOnFailure` in `downloader.js` (*corrected 2026-12-26*: was `downloader.js:700–708,920–933`, the first range a flag that is gone) | `lab/session-survival/page.js`; owed network-change runs | 12-23 | off by default | **keep** (owed runs: [`network-change.md`](transport/evidence/network-change.md) §6) |
| `refuseWebCodecs` | `av1.js:40` | `demo-check.mjs` (the gate's only browser check of dav1d on ≤ 10-bit frames), `lab/dav1d-fetch/` | 12-22 | one line | **keep** |
| the cine's `posted` source and `View.tick` | `client/view/clock.js:13,21`, `view.js:177`, `view-worker.js:120` | **nobody** but their tests (`clock.test.mjs`, `view.test.mjs`, `view-worker.test.mjs`); no lab page or script | — | a branch, a message kind | cited: paths-inventory C8 and surface-census (`View`'s lab calls wait for the owner's word on `api-v0.md` D2) |
| `--optimal-quality`, `--group` | `ingest/from-parser/src/main.rs:24–33` | `ingest/from-parser/same.py:75`, `lab/noise-ingest/run.py:24`; no deploy | — | the experimental bundle's code path | cited: `surface-census/server.md` (with the Rust ingest, the complexity summary's item 1) |
| `ingest/from-dicom/stack_fixture.py` options | `--size`, `--channels`, `--modality`, `--cine-rate` | the fixtures' generator (tests) | — | — | **keep** (test fixtures) |

The deploy's candidates (paths-inventory D1, D2, D6, D11, D12, D13) are all still present at `2b7610d05` and unchanged; none
is new. `common/` has no option, flag or feature of its own (read: no `clap`, no `[features]`).

**The search that found nothing** (each "nobody" above): `git grep -l -E -e '<name>' <ref> -- lab scripts ':!*.md'
':!*.jsonl' ':!*.csv'` over the release and each of the 225 open branches: `fill-resumes-after-asks` none;
`hold-sessions` only the two patches and the removed `lab/dial-deadline/run.mjs`; `threads: [2-9]` (a decoder asked for threads)
none in `lab/` or `scripts/`.

## 3. What the queue carries into the app routes

* **The iOS page's threads**: a reading of why an iPhone app's page shares no memory (`ios-shell.md` §Why the app's page
  shares no memory, on `claude/ios-page-threads`, draft PR 841), its simulator run now in flight, and its fix and review
  held for this census. All of it serves only the threaded decoder of §1, which no product frame gains from.
  **Recommended:** the held fix and its review dropped; the simulator run kept only as far as it answers the app page's
  isolation for something else the product needs (none is known).
* **The device kit's probes** (`lab/devices/ios-shell-probe` i1c loads `simd-mt`; `lab/devices/app-shell-probe` asks for
  a shared buffer over the message port): kept by the standing rule on the kit; no change.
* `claude/native-transport-decision:docs/app/decision.md` §4 already says the iOS page stays on one thread "and nothing is lost today"; nothing of §1 is
  on the native part's list.

## Fixtures and limits

No fixture and no run: a reading of the code at `2b7610d05`, the committed glue, and the open branches' lab scripts. The
gains quoted are their pages' (desktop headless Chromium 141 on 4-core cloud hosts, software decoders), none from a phone.
"Last edit" is not a run date. A lever passed from a shell history or a branch older than 2026-12-10 would not be found.

## For the owner, in plain words

No: the product never decodes one frame on several threads. The threaded builds exist only in the lab, and the product
carries two small hooks for them (a thread count it always sets to one, and a loader option only a threaded build reads),
which can go. The real gain was a lab patch to the HTJ2K decoder: about a quarter off one very large frame on a desktop,
almost nothing on a whole series, and never shown on a phone; on an iPhone app's own page it may not even be possible.
The shared-memory frames are the same story, but a phone test already planned decides them, so they wait for it.
Three server switches nobody runs can go. The iPhone threads work now on the queue serves only this unused feature.
