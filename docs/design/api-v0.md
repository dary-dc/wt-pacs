# The client's two APIs for V0: options

The downloader's messages and `View`'s surface as the product would keep them, with a typed configuration, the exact
frame's path and the native protocol's place. **Options and recommendations; nothing is decided here and nothing built.**
Written 2026-12-06. Code read at `claude/release-2026-12-07` `972b5fe3b` (the newest gathered release; `main` is
`ab2cc0fb0`), the deletion probes at their branches' tips. Labels: **read** (from the code), **measured** (a run, named),
**derived**, **theory**. Each probe is evidence about why a thing exists, never the decision.

## 1 · What it is

```
 page: viewer.js                 view worker: view-worker.js                 downloader workers          server
 ┌────────────┐  intents ──────▶ ┌────────────────────────────────┐  port   ┌──────────────────┐  WT   ┌────────┐
 │ View       │  calls   ──────▶ │ Controller · FrameStore · paint │ ──────▶ │ view downloader  │ ════▶ │ view   │
 │ (view.js)  │ ◀────── events   │ DownloaderClient ×2 (consumer)  │ ◀────── │ want ack check … │       │ series │
 └─────┬──────┘ ◀────── replies  └────────────────────────────────┘  port   ├──────────────────┤  WT   ├────────┤
       │ makes both downloader Workers, starts and dials the view one ──────▶│ exact downloader │ ════▶ │ exact  │
       └──────────────────────────────────────────────────────────────────▶ │ ask              │       │ series │
                                                                             └──────────────────┘       └────────┘
```

Two APIs: **the view API**, the page's `View` (`client/view/view.js`) speaking to the view worker; **the downloader API**,
the messages between a `DownloaderClient` (`client/transport/consumer.js`) and a downloader Worker
(`client/transport/downloader.js`). The page makes both downloader Workers and hands each a port; after `connect`, only
the view worker talks to them (read).

## 2 · The answer

| # | choice | recommendation | what it removes | evidence's quality |
| --- | --- | --- | --- | --- |
| D1 | the downloader's messages | **take** `fill`, `cancel` and the request generation out; **take** the consumer's own-Worker mode out; keep `recycleAtBytes` until an iPhone is checked | 2 commands, 1 reply, the `gen` stamps; the `worker` option; product −96 +35 and −16 +5 lines | both probes: the whole gate green, mutants killed, reviewed blind with no blocker; **nothing timed** (theory: no product path sends them) |
| D2 | `View`'s surface | **take** `tick` out; **probe** one lab door in place of `ledger`, `check`, `cine`, `repaint`, `close` and the constructor's `lab`, and `valueAt` out by the same probe | 1 method now; 5 methods and 1 option after a probe | `tick`: probed, gate green; the rest: **not probed**, a design |
| D3 | configuration | **one typed product config**, every key named and an unknown one refused; `?opts` stays the lab's; `?window=v0` stays until the ask bound is decided (*read 2026-12-22*: the preset it opened stays, now `?preset=wider`; the alias itself is refused by name, `client/README.md` §The viewer) | the silent copy of any key into the downloader's `cfg` | **read** only |
| D4 | the exact path | **keep A** (two downloaders) for V0, with its levers once their branch is in a release; C stays the owner's trade-off | nothing now | C −39 to −50 % against A on a first press during a download, clean links; +28 to +116 % under 1 % random loss (**measured**, one cloud host, relay) |
| D5 | the native protocol | **take** `--raw-quic` off by default and `client/native` out of the default build (PR 496) | an open protocol surface on every deployed server | reviewed blind, no blocker; the gate `--quick` green; not timed (no frame path moved) |

## 3 · D1, the downloader's messages

**Today** (read, `downloader.js` 2026-12-23): the downloader hears 10 kinds and says 9.

* in: `link`, `start`, `dial`, `want`, `ask`, `ack`, `undelivered`, `check`, `telemetry`, `close`
* out: `started`, `pixel-port`, `frame`, `failed`, `kept`, `cached`, `uncached`, `telemetry`, `closed`

Corrected in place: this list read 12 in and 12 out, the state before 2026-12-09, when P1 took `fill`, `cancel` and
`cancelled` out; PR 684 (2026-12-22) took `resumed` and `recycled` out; their stamps now ride the `telemetry` reply. The
prose and options below read the state before P1.

The product sends the view's downloader `want`, `ack`, `check`, `telemetry`, `close` (and `undelivered` when a port fails), the
exact one `ask`; the page sends both `link`, `start`, `dial`. **No product path sends `fill` or `cancel`**: `view.js` and
`view-worker.js` pass `fill: undefined` (read). `DownloaderClient`'s methods are `connect`, `requestFrame`, `want`, `fill`,
`cancel`, `stats`, `telemetry`, `check`, `close`; the view worker calls `requestFrame`, `stats`, `telemetry`, `close`, its store
`want`, and the page's triggers `check` (read).

**Options.**

* **K, keep.** Costs ~15 sites of a generation counter that is constant for a downloader's life once nothing cancels
  (read), 11 contract tests of a path the product never takes, and a second way to say what to fetch.
* **P1, delete `fill`, `cancel` and the generation** (`claude/delete-fill-cancel` `363632e45`). What broke, and why
  (measured, the gate step by step): tests and rigs that reached the downloader through `fill`; two jobs the generation did
  besides cancel, both kept and now tested by name: dropping the start's index −1 failure after the start, and the AV1
  decoders' chain check (now keyed on the index). Exposed: the transport's `endStream` has no product caller left, and
  `resume()`'s "nothing owed" return is untested (read): the next candidates.
* **P2, P1 and `recycleAtBytes`** (`claude/delete-lab-hooks` `b8e35c57b`): also removes the `recycled` reply (gone since PR 684 on its own). `recycleAtBytes` is the one
  workaround for WebKit's 16 MB stall (`ARCHITECTURE.md` §Recycling before the stall), an outside fact; Safari is unchecked.
* **P3, one verb for both downloaders** (`want([i])` in place of `ask`). Considered, not recommended: a `want` replaces the
  wanted set and an `ask` adds one frame (read), and the exact path rests on one exact ask in flight; no probe.
* **The consumer's own Worker** (`claude/delete-own-worker` `7a5c4c600`): `connect` makes a Worker when given no `port`. No
  product path reaches it: `view-worker.js` always passes the page's port (read). Deleting it found one real job: a refused
  `connect` never left a Worker behind; the rig now ends its own (mutant killed). Gate whole, green (measured).

**Recommendation: P1 and the own-Worker deletion**, which leave 10 in (`link`, `start`, `dial`, `want`, `ask`, `ack`,
`undelivered`, `check`, `telemetry`, `close`), 11 out, and a consumer of `connect(url, hash, {port, …})`, `requestFrame`,
`want`, `stats`, `telemetry`, `check`, `close`. **Not P2** until an iPhone or Mac says whether the stall exists. The cost:
the three probe branches start from `claude/release-2026-12-04` and share test files (`downloader.test.mjs`,
`dispatch-rig.ts`), so adoption is a rebase with conflicts; their reviews' minors (lab rigs naming deleted options,
`client/README.md` lines on `opts.worker`, a `?tree=` arm booting two workers) are fixed in the same commits;
`ARCHITECTURE.md` §Messages lists whichever set is taken.

**Taken 2026-12-09 (the owner): P1 and the own-Worker deletion**, merged together on `claude/api-v0-d1` with their reviews'
minors; `ARCHITECTURE.md` §Messages lists the 10 in and 11 out; 9 out since PR 684 (2026-12-22) took `resumed` and `recycled` out.

## 4 · D2, `View`'s surface

**Today** (read): the page calls `View.boot`, `View.dial`, the constructor, `connect`, `join`, `connectExact`, `show`, `exact`,
`setDisplay`, `resize`, `play`, `pause`, `playing`, `telemetry`, `strip` and reads `current`. **Lab and tests only**:
`ledger`, `check`, `cine`, `repaint`, `close`, `valueAt`, `tick`, and the constructor's `lab {watch, settle, check}`, which reach the view
worker's `ledger`, `check` (it imports the module a URL names), `cine`, `settle`. `close`'s one caller is the lab's harness
(`lab/viewer/hooks.js`); the product page never closes its view. `View.valueAt`'s one caller is its own failure test
(`view.test.mjs`); nothing in `lab/` calls it (read).
*Corrected 2026-12-06 (API-V0-OPTIONS-REVIEW, B1). Was*: "the page calls […] `strip`, `close` and reads `current`", and
"`valueAt` has no caller outside the controller's tests and the lab's check".

**What the probes found** (`claude/delete-lab-hooks` `b8e35c57b`, `docs/client/evidence/lab-hooks.md` there): `tick` goes with nothing
broken; `lab`, `ledger`, `check` and the worker's half are **the viewer check's only channel** into the view worker: deleting
them fails the gate's behaviour check (`view.check is not a function`) (measured).

**Options.**

* **V1, keep**, minus `tick` (*removed 2026-12-25*, with the cine's posted ticks, at the owner's yes). Seven names a reader of `view.js` must learn are not the product.
* **V2, one lab door** (theory): the constructor's `lab` and a single `View.lab(kind, args)` call carry `ledger`, `check`,
  `cine`, `repaint`, `close`; `valueAt`, which nothing but its own test calls, goes like `tick`; the worker's lab half is
  imported only when `lab` was given. The product's surface is then the 14 names above (*corrected*, B1; was 15, with
  `close`, and `valueAt` behind the door). Cost: `lab/viewer/hooks.js` and `check-view.js` rewritten to the door; the channel itself stays. **Not
  probed.** In a deployed page none of it is reachable today: `head.js` loads the lab's levers only for a lab parameter, and
  the deployed host does not serve `/lab/` (`deploy/check_equivalence.sh` lists `/lab/viewer/levers.js` as hidden) (read).
* **V3, a lab-only view** (a second `View` in `lab/`): removes the door too, at the price of a second view to keep true;
  the lab-hooks page names it, not tried. Not recommended: the check would then judge a view the product does not run.

**Recommendation: V1 now, V2 by a probe** (the door built, the gate whole, the viewer check green, mutants on the door).

## 5 · D3, the configuration

**Today** (read): the downloader's `cfg` starts from `{decoders, decode, perDecoder, survival, askDepth}` and `start` copies
**every** key the page sends into it (`downloader.js` `start`); 22 keys are read. The page builds that object in `startOf`
(`viewer.js`): `transport`, `transportFile`, `digests`, `groupLength`, `frameCount`, `levels`, `cache`, `keepAhead` (since 2026-12-11 `keepMs`, VIEW-DK-BUILD), the lab's
`?opts` spread in, `decoder`, `firstWant`. `refuseUnstartable` checks three things (codec, group length, isolation). A
mistyped key is copied and ignored, silently. `?opts` is already the lab's alone: the deployed host refuses it (above).

The URL's product switches: `?series`, `?delivery=view|exact|level`, `?fill=0`, `?window=v0` (since 2026-12-11 `?preset=`, the two its aliases, VIEW-DK-BUILD), `?client=ts|ws|wasm`,
`?strip=1`, `?telemetry=1`, `?port` (a dialling link).

**Options.**

* **C1, keep.** Cheapest; the downloader's real configuration is spread over `startOf`, the defaults and the levers.
* **C2, one typed config**: a JSDoc type naming every product key with its unit, one `configOf` (grown from
  `refuseUnstartable`) that refuses an unknown key by name, and the lab's keys (`survival` deadlines, `readMin`,
  `startOnNeed`, `recycleAtBytes`, `decoderWorker`, `pixels`) accepted only from the levers. Removes the silent copy. Cost: one list to keep
  true, and a test per refusal.
* **The URL switches**: `?fill=0` (on demand) stays: it beats the default on single-frame volumes under loss and the
  head-first re-check did not recover that (measured, `claude/modes-one` `6de386331` `docs/client/evidence/one-mode.md`, one cloud host,
  software decode). `?window=v0` stays off by default (the same run: worse on `g1` reading, ties on `g8`) and **stays
  built** until the ask bound (`docs/client/evidence/ask-during-a-fill.md` on `claude/ask-bound`) and the window's kept part
  are decided: removing it now would remove the only built candidate for that question. `?delivery=` and `?client=` are
  the owner's (the deliveries' default and the three clients).

**Recommendation: C2**, with the lab's keys listed beside the product's; the switches as they are.

**Taken 2026-12-09 (the owner): C2**, built on `claude/api-v0-d3` from `claude/api-v0-d1`. `consumer.js` lists the 15 product keys
and the 7 lab keys (`decode: false` among them) with their units, as code (`PRODUCT_KEYS`, `LAB_KEYS`), not a JSDoc type: nothing
type-checks the client's JS, and a test holds the lists equal to the `cfg.<key>` reads in `downloader.js`. `configOf` grows from
`refuseUnstartable` and refuses an unlisted key by name; `View.dial` and `connect` call it before anything starts, so every key
the downloader copies into `cfg` is listed. The copy itself is unchanged: it skips an unset key, which direct starts rely on. The viewer's decoder levers (`refuseWebCodecs`, `copyBuffer`, `pack`) go to the
decoder only. Keys a lab page sends are not refused by where they come from: the deployed host refuses `?opts`, and the lab's pages
are not deployed. Since 2026-12-22 `perDecoder` and `askDepth` are lab keys: nothing in the product sets them, and a test
holds every product key to one the page or the view names.

## 6 · D4, the exact path: A or C

**A** (today): the exact series on a downloader and a WebTransport session of its own (`View.connectExact`). **C**: the exact
frame on the view's session, ranked first (`docs/queue/EXACT-PATH-OPTIONS/page.md` on `claude/work-ledger` `7aaf5d1b5`, §1-2).

**Evidence** (`claude/exact-race-run` `6941f78f6` `lab/exact-race/README.md`; one 4-core cloud host, headless Chromium, the userspace
relay, `dbts_b1` with its view at Q 8 G 1; no phone, no ultrasound clip, no second exact series), press to *Lossless*,
median, C against A at their best (measured):

| link | first press during a download | second press during | first at rest |
| --- | --- | --- | --- |
| clean, 18 and 103 Mbit/s, 46 ms, five queues | −39 to −50 % | −50 % to +2 % (the rule not met on four of five) | −5 to −37 % |
| 1 % random loss, 18 / 103 Mbit/s | +28 % / +32 % | +61 % / +43 % | +41 % / +39 % |

Under loss C sat at the one-connection Mathis bound (about 6 s) and A under it; why is theory (A's idle session restarting
its window; one window cut by the view's losses), not tested. C's build cost (theory, read): the wire names no series, a
server session holds one store, and an exact stream ranked above the view's is not adopted (PR 473; ranked streams
measured faster on jumps, ×0.15-0.47, `claude/ask-bound`).

**Recommendation: A for V0.** The settled target is a phone on a lossy wireless link, the one cell where C lost; one phone on
home Wi-Fi measured its loss congestive, not random, so the relay's iid loss is not that link either. A's own levers (the
exact frame pausing the download, a 38 400 B start) are on `claude/exact-levers`, reviewed with no blocker, in no release
yet. **For the owner**, once the mechanism row has run: whether C's clean-link gain is worth its lossy-link cost.

## 7 · D5, the native client and `wt-pacs/1`

**Today** (read): the server offers `wt-pacs/1` beside HTTP/3 on its one port, and `client/native` is in the
workspace's `default-members`. The native line is paused (`docs/lines/native.md`).

**Options.** **N1, keep.** **N2, off by default** (PR 496, `claude/native-off` `3919e7d04`): the ALPN offered only under
`--raw-quic`, a client offering only it refused in the handshake (`no_application_protocol`); `-p native-client` builds the
crate; a test that the default server refuses the ALPN, mutants killed both ways. **N3, delete** the native crate and the raw
mapping (~2 310 lines of `client/native`, read from the inventory's sizes): a commit history keeps, but the line is paused,
not closed.

**Recommendation: N2.** It closes the surface no user needs and keeps the paused line one flag away. N3 is the owner's.

## 8 · What this page does not decide

The three transport clients (TS, WebSocket and WASM, the owner's), the server's lab levers (compiled out of the default build,
kept for the gate's performance counts), `recycleAtBytes` (an iPhone), the next deletions D1 exposed (`endStream`,
`resume()`'s untested return), and the docs that describe the APIs (`ARCHITECTURE.md` §Messages lists 7 + 4 kinds against
today's 12 + 12; the client docs' corrections are on their own branch).

## For the owner, in plain words

Your viewer has two conversations inside it. The page talks to the view's thread through `View`: show this slice, play, pause,
make it lossless. The view's thread talks to the downloaders through messages: these are the slices I want, I got that one,
are you alive. Over the weeks both grew words nobody uses any more. Three experiments each deleted one group and ran the whole
test gate; a second session checked each. Two can go with nothing lost: the downloader's old "fill these" and "forget
everything" commands, and a way for the downloader's front end to start its own thread, which the viewer never used. Both
experiments found one hidden job the old code did by accident and kept it on purpose. On `View`, one method (`tick`) can go;
five others serve only the test that checks what the screen painted (one more, `valueAt`, serves nothing but its own test), so the proposal is to put them behind one lab door
rather than delete them, and to try that before deciding. The settings the page hands the downloader should be one named list
that refuses a typo, instead of an open bag. For the lossless frame, today's separate line (A) stays: the shared line (C) was
about twice as fast on clean simulated links but slower on a lossy one, and lossy wireless is the target. The native client's
protocol should be off unless asked for. None of this was timed, because none of it changes what a reader's page does; each
claim stands on the code read and the gate run on a cloud machine with headless Chromium.

**Your decisions**, one line each: (1) take D1's two deletions; (2) keep `recycleAtBytes` until an Apple device is checked (*closed 2026-12-25*: Safari on macOS stalls by frames, not
bytes, `docs/transport/evidence/safari-session.md`; removed at the owner's yes);
(3) a probe of D2's lab door; (4) the typed config of D3; (5) A for V0, C's trade-off after its mechanism is measured; (6) N2
for the native protocol, or N3.
