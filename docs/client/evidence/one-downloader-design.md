# One downloader: why it did not come out simpler, and a design that does

2026-12-23, branch `claude/one-downloader-design` from `claude/one-connection-trial` at `d9e6158a4`. **Theory only:
nothing built or run.** Labels: **read** (code at `d9e6158a4`, file and line), **derived** (computed here from rows
another page measured, the arithmetic shown), **theory** (argued; every line count of code not yet written is theory).
It answers the count of [`one-connection-for-both-series.md`](one-connection-for-both-series.md) §Under the new goal
(cited *U:§*), which found one downloader removing about 30 lines and adding more. Words are the
[glossary](../../glossary.md)'s.

**The decision.** Whether a design exists that is simpler than today **in code and in parts at run time**, before any
trial runs on one that is not. Outcomes: one exists, so the trial runs on it (§5's step 3 under a lab key); or none
does, so two downloaders stay and the choice left is the pause's (U:§For the owner).

**Corrected 2026-12-24.** The page recommended **one bundle**: the exact frames appended to the view's file as entries
N..2N−1. The owner set that aside the next day ("at least we should have separate files", §6), so the recommendation is
now **the exact frames as further indexes of the view's session, read from their own file**, the two files named by
the manifest ingest already writes (§6). What changed is the owner's constraint, not a measurement: everything above
the store is the same in both, and §6 says what that costs and what stands. **The decision under separate files**
(theory, §6.1's count): one downloader is simpler than today at run time (one worker, one session, one admission place,
no second dial) and **not in code**, about +59 lines net against today where one bundle was about −3.

## The picture

```mermaid
flowchart LR
  subgraph today["Today: two of everything but the controller"]
    C1[controller] -->|want, ask i| D1[downloader 1<br/>AV1 decoders] -->|session 1: /view| S1[(view bundle<br/>0..N−1)]
    C1 -->|requestFrame i| D2[downloader 2<br/>1 OpenJPH decoder] -->|session 2: /exact| S2[(exact bundle<br/>0..N−1)]
  end
  subgraph one["One bundle: the exact frames as entries N..2N−1"]
    C2[controller] -->|want, ask i<br/>requestFrame N+i| D3[downloader<br/>AV1 decoders + 1 OpenJPH] -->|one session: /view| S3[(view bundle<br/>0..N−1 view, N..2N−1 exact)]
  end
```

The second picture is not new to the code: the **level series** is already one bundle of 2F entries, entry *i* a
frame's level prefix and entry F + *i* its rest (glossary; `scripts/level-series.mjs`), asked by index on one session
(`downloader.js:269-283`, `viewer.js:291`). One bundle gives the exact frames the same grammar: entry N + *i* is slice
*i*'s whole exact codestream.

## 1 · Why the count came out so (read)

The second downloader cost 30 lines because it is **a second instance**, not a second design: it reuses every line of
the first. Each layer is written for one series, and an instance is how a second series was added without touching any:

| layer | the one-series assumption | where (read) |
| --- | --- | --- |
| the downloader | module state, one series a module: one `cfg` with one `decoder`, `groupLength`, `digests`, `frameCount`; one `session`; one `cache`; every decoder spawned from that `cfg` | `downloader.js:18-101`, `:26`, `:21`, `:82`, `:793` |
| its index rules | every index is a view index: `isKey`, `wholeGroups` bounded by `cfg.frameCount`; an ask ends the run and the rest is asked again on its head | `:126-145`, `:499-526` |
| the session's URL | one series a session: the path names the series, `?digest=` its one bundle | `server.rs:218-229`; `docs/WIRE.md` §Naming the series |
| the server's loop | one planner sized by that store; one loop writing one frame at a time, each write awaited | `server.rs:506-519`; `link.rs:131-136` |
| the store | one file and one index | `frame_store.rs:27-29`; `read_path.rs:239,268` |
| the page | the exact series' metadata and transport file fetched and checked apart, a second downloader dialled | `viewer.js:77,104-111,330-339,360-378` |

So removing the instance deletes only the instance (30 lines: `viewer.js:360-378`, `view.js:82-90`,
`view-worker.js:99-102`), while every design that keeps two series apart inside one instance pays in each layer above.
That is the count's cause: **one series a session** (U:§1's C names the series on every message, and the server, the
envelope, `wire.ts`, the WASM and native clients learn it) and **one series a module** (the downloader's state made one a
series). The third assumption, **a store of one file**, is what made U:§1's E expensive: E pairs two files at the server's
open, so the store reads two files, the server checks the pair, and the pair needs a new digest. Four of E's nine
changes come from pairing at the server, not from serving two kinds of frame. And one part goes under no design: the
exact frame is HTJ2K and the view AV1, so the OpenJPH decoder stays.

**What the second downloader really costs is at run time**, not in code: a worker, a session and its QUIC connection,
a second admission place (8 pages an address instead of 16, `admission.rs:9`), a second dial and two fetches at load,
and two congestion controllers fighting over the press (U:§2). A design wins on simplicity by removing those without
spreading a second series through every layer.

## 2 · The design from zero

**What a client bringing *this frame, at this quality, now* must know.** The slice *i*; the quality (the view or exact);
for the view, its group (AV1 frames decode from their keyframe, `payload-format.md` §Optimal quality), for exact
nothing (each HTJ2K frame is whole); which decoder; the digest that makes it *lossless*; and that it goes before the fill.
**State:** one record a frame in flight, keyed by something every layer already keys on. **Messages:** an ask naming
the frame. **Order:** the asked frame before the fill. **The store and the wire:** bytes by key.

**The key is the index.** The consumer's waiters (`consumer.js:178-191`), the session's waiters and fill
(`frame-session.ts:241-283`), the downloader's records, the cache, the planner's served set and the store's index are
all keyed by one integer. A design that puts the quality *in the index* touches none of those; one that adds a second key
touches all of them.

Candidates, simplest at run time first:

* **One bundle (recommended 2026-12-23; set aside 2026-12-24 by the owner's separate files, §6).** Ingest writes the view's bundle with the exact frames appended as entries N..2N−1 (the
  metadata keeps `frameCount` N, as a level series does; it adds `exactFrom: N` and digests `[null × N, exact…]`). One
  URL, one `?digest=` (the bundle's own), one file: no pairing at the server. The page asks `requestFrame(N + i)` on the
  one downloader, which sends it **on a side path**: straight to the session and to one OpenJPH decoder, never into the
  want, the groups or the owed count, so none of the index rules of §1 learns a second kind. The server lets an ask
  `≥ N` go before the fill without ending it (`planner.rs:96-98` today ends it), so the client asks nothing again. And
  it **caps an open `to` at `exactFrom − 1`**: `docs/WIRE.md` §FoD messages reads `{}` as "the whole series" and
  `fill_range` an absent `to` as `frames − 1` (`planner.rs:155-158`, read), 2N in one bundle, so without the cap a `{}`
  sends N view frames and N exact ones, **5.6× sent for each byte needed** on `dbts_b1` ((0.46 + 2.11) ÷ 0.46,
  derived). Today's clients name both ends (`frame-session.ts:270,459`, `client/native/src/transport.rs:88`); the cap
  keeps `{}` meaning the view for any client. It is one line in the planner's `Command::Fill` arm, `to` defaulting to
  `exactFrom − 1` where the store has one (theory); a fill naming its `to` is not capped, and one opening at `from ≥ N`
  with no `to` is refused as out of range. Redefining `{}` in WIRE instead costs the same line (WIRE describes the
  planner) and is not cheaper.
* **Further indexes, paired at the server** (U:§1's E). The same index grammar over two files: §1's store, pair check
  and digest on top of one bundle's parts. Dominated by one bundle unless the exact bytes must not be stored twice
  (§3). *Corrected 2026-12-24:* with the exact frames in their own file this is the design, and neither the pair
  check at the server nor a new digest is needed: the page's pair check and each frame's digest already prove the
  pair (§6.2).
* **An index and a quality** (`request_frame {frame, quality}`). A field on the ask *and* on the media stream's head
  (the envelope names an index only, `link.rs:68`), so `wire.ts`, `common/fod`, the WASM and native clients, both
  waiters' keys and the cache's key change: **adds more than it removes**, and gives nothing one bundle does not.
* **The second downloader kept, its session pooled on the view's connection** (`allowPooling`; the W3C Candidate
  Recommendation Snapshot of 30 July 2026, §3.1: "There may be multiple WebTransport sessions on one connection, when
  pooling is enabled"). Keeps the 30 lines and would drop only the second connection. Out on a sourced hard constraint:
  Chromium has never pooled ("This adds support for WebTransport over HTTP/3 within a dedicated QUIC connection (no
  pooling supported)", Chromium commit `4d17a2f9`, 2021-04-08), and caniuse lists the parameter "160 - 162: Not
  supported" for Chrome and "159: Not supported" for Chrome for Android (read 2026-12-23).
* **The exact frame over HTTP** (a GET by index beside the session). Removes the instance, adds a server route, and
  keeps a second connection and flow: not simpler at run time. Out.
* **Sent once: the view a prefix of the exact frame** (as the level series' entry *i* is a prefix of entry F + *i*).
  Not open to this pair: the view is an AV1 codestream, no prefix of an HTJ2K one. The level delivery already is this
  design, at a lower resolution rather than a lower quality.

**Two choices inside one bundle**, each the owner's because each trades a delay or bytes the owner may accept against lines:

* **J1, a jump made just after the press.** The server writes one frame at a time and awaits each write
  (`link.rs:131-136`); a jump's stream opens only when the exact frame's write returns (B1 of the blind review of U:§Under the new goal, 2026-12-23).
  *Minimal:* accept it, the jump arriving after the exact frame, "the frames behind it later" in the owner's words.
  *Cured:* a rank band for asks `≥ N` (under the view's asks, over the fill) **and** a write that does not hold the
  loop, about 21 server lines (theory); the band alone does not cure it (B1).
* **The exact bytes on disk.** *Kept twice:* the exact bundle stays for `?delivery=exact` and as the level series'
  source. *Once:* the exact delivery asks N..2N−1 of the one bundle, the client mapping slice *i* to N + *i* as the
  controller already maps a level series' whole (`controller.js:306-308`); not counted here.

## 3 · Counted against today

Lines are source lines; tests apart. Removed lines are **read**; added lines are **theory**.

| | today | the pause kept | one bundle, minimal | one bundle, J1 cured | E, the exact frames in their own file (§6.1 (b)) | index and quality |
| --- | --- | --- | --- | --- | --- | --- |
| first line | — | adds 68 lines, removes 4, and the built session (read: m1's command below) | **removes about as much as it adds** | **adds about 18 more than it removes** | adds about 59 more than it removes | adds more than it removes |
| client removed | — | 0 | 53: the instance 30, `pairFetched` 14, its call sites 9 | 53 | 30: the instance; `pairFetched` and its call sites stay, for the digests | 30 |
| client added | — | 68 (4 removed) | about 28: the side path 20, its cache 5, the page's config 3; and changed, not counted, the controller's three uses of `exactClient` (`controller.js:396,404,423`) and its test fakes' shape | 28 | about 30: one bundle's 28 and `?exact=` on the dial 2 | 28 and a second key in both waiters and the cache |
| server added | — | 0 | about 10: `exactFrom` read at open, an ask `≥ N` keeps the fill, an open `to` capped at `exactFrom − 1` | about 31: and the band, and the write that does not hold the loop | about 59: one bundle cured's 31 and §6.1's 28 (36 under `--series`) | 31 and the quality parsed and sent on each stream |
| ingest added | — | 0 | about 12: the exact frames appended, two fields | 12 | 0 | 0 |
| net | 0 | +64 | **about −3** | **about +18** | **about +59** (+67 under `--series`) | one bundle's, cured, and the field on every layer |
| message kinds (wire; worker) | 5; unchanged | 5; + `pause` | 5; unchanged | 5; unchanged | 5; unchanged | 5 with a new field; unchanged |
| downloader workers | 2 | 2 | **1** | **1** | 1 | 1 |
| sessions = QUIC connections | 2 | 2 | **1** | **1** | 1 | 1 |
| admission places a page | 2 (8 pages) | 2 | **1 (16 pages)** | **1** | 1 | 1 |
| decoders | AV1 pool + 1 OpenJPH | the same | the same | the same | the same | the same |
| at load, besides the view's | the exact series' metadata and transport file fetched, a second dial | the same | **none** | none | the same as today but the second dial: the exact metadata (its digests) and transport file (its name) | none |
| caches | 2 (256 MiB each in memory where OPFS refuses) | 2 | 1, shared: an exact frame displaces 4.6 view frames; where OPFS refuses, memory stops storing at 256 MiB (`cache.js:32`), about 120 presses (256 MiB ÷ 2.11 MB, derived), after which view frames go uncached and a revisit sends them again; two budgets under one key space keep today's | 1 | 1 | 1 |
| state the server holds | a planner a session | the same | + N | + N, a band counter | + N, a band counter, a second store | + a quality an ask |
| tests that go | — | — | `view.test.mjs`'s `connectExact` case; 14 controller fakes of `exactClient` changed | the same | the same | the same |

*Corrected 2026-12-24:* the E column counted, on 12-23, a store over two files with a server pair check and an ingest
pair digest, and gave no number; it is now form (b) of §6.1, counted there, without the two checks §6.2 shows are not needed.

The minimal one bundle is the only candidate that removes a worker, a session, an admission place, a dial and two
fetches **and** does not grow the code; curing J1 costs it about 21 lines. Its new tests (theory): an ask `≥ N` keeps
the fill and is not asked again; it reaches the OpenJPH decoder and is checked against digest `N + i`; a lost one is
failed `lost` and the controller asks it again (`controller.js:448-455`, as today); **a `{}` fill on a one-bundle series
ends at N−1** (the planner's test, mutated by dropping the cap: it then serves to 2N−1), named for the trial's page; with
the cure, a view ask written while an exact frame's write waits goes first. Each mutated.

The pause's count, by `git diff --numstat 524e57ed0 d9e6158a4 -- client server` with tests, `dist/` and
`manifest.sha256` left out: +68 −4 (consumer 5, downloader 28/2, frame-session 21/2, controller 13, view-worker 1; read).

**Over the WebSocket** (theory): one ordered stream, so an exact frame waits for what the server already wrote to the
socket; today's second socket avoids that. The minimal design accepts it on the fallback; two sockets to one URL (U:§3)
would cost the instance back.

## 4 · What a reader gains or pays

Fixtures: `dbts_b1`, its frame 0 at 2 113 277 B exact, a view frame about 0.46 MB (2.11 MB ÷ 4.6, U:§2); the times are
**derived** from one container's measured rows (U:§2, the blind review's B1), a mechanism's numbers, never a reader's
wait.

| | the exact frame's wait | J1 | the first picture | bytes on the link for each byte needed, a press (the exact frame alone; with the slice's own view frame, up to 1.22× in every row, below) |
| --- | --- | --- | --- | --- |
| today | the floor + 0.14-1.68 s (two flows fight) | shares the link with it, on its own session | — | **1.00×** |
| the pause kept | the floor + 0.09-0.46 s | the reference | today's | **2.99-3.18×** ((2.11 + 4.2-4.6 MB sent twice) ÷ 2.11) |
| E as first drafted (an ask ends the fill, the rest asked again) | as the pause | +0.09 to +0.84 s | today's | up to **3.98×** ((2.11 + 6.29 MB, the receiver's 6 MiB) ÷ 2.11, theory) |
| **one bundle, minimal** | as the pause, plus at most one fill frame's write, 41-204 ms (B1's bound) | **+0.09 to +0.84 s** over the pause: it follows the exact frame | today's or sooner: one dial, two fetches fewer (theory) | **1.00×** |
| **one bundle, J1 cured** | as the pause | at most the exact bytes in flight, 20-125 ms (theory) | the same | **1.00×** |

The floor is 232-1 027 ms across CLEAN to DEEP18, most of it the frame's own bytes over the rate (U:§2); no ordering
moves it. In every design a press made before the fill reached the slice also receives that slice's view frame, which
the exact frame then replaces: at most **1.22×** ((2.11 + 0.46) ÷ 2.11, theory). On disk, one bundle with the exact
bundle kept stores **1.82×** an optimal-quality pair's bytes on `dbts_b1` ((0.46 + 2 × 2.11) ÷ (0.46 + 2.11), derived);
served from one bundle, 1.00×.

## 5 · From today to one bundle, the release working after each step

1. **The server first**: an open `to` capped at `exactFrom − 1`, so a `{}` keeps meaning the view once a bundle holds
   more; an ask `≥ exactFrom` goes before the fill without ending it (with the cure: its band and the write that does
   not hold the loop). No store has `exactFrom` yet: nothing changes.
2. **Ingest** appends the exact frames to the view's bundle with `exactFrom` and the offset digests; the fixtures are
   re-ingested. *Corrected 2026-12-24:* with the exact frames in their own file this step goes; the server opens the
   two files the manifest names (§6.4). Today's clients name both ends of every fill (`frame-session.ts:459`) and the server caps a `{}`, so
   they ask only 0..N−1 and still dial the exact series apart: nothing changes for a reader.
3. **The client, under a lab key**: the downloader's side path, the page's `exact` config, the controller asking
   `client.requestFrame(N + i)` where the metadata has `exactFrom`. The trial runs here, against today and the pause.
4. **The product**, if the trial and the owner say so: the key's default flipped; then the instance, `pairFetched` and
   their tests removed; `docs/WIRE.md` (the ask `≥ N`; §FoD messages' `to` → the last frame below `exactFrom`; §The
   envelope's "the series' metadata names the codec" → by index range, `exactFrom`), `docs/client/design.md` §Rules ("the controller asks the
   exact series' downloader itself") rewritten.

## 6 · The exact frames in their own file (2026-12-24)

*The owner, 2026-12-24 (the coordinating session's words):* not one custom file holding optimal and exact frames; the
team has agreed standard containers, such as MP4 for AV1 and MXF for HTJ2K; following the standard completely is not
practical now, "but I think at least we should have separate files". The goal stays: one session and one downloader for
the reader. **Theory and read**; code read at `claude/one-downloader-trial` `84c71627d` (E as built, PR 771), cited
`file:line` there; every added line count is theory.

### 6.1 · Three forms, simplest first

Above the store all three are E as built: the open fill capped at N − 1, an ask `≥ N` keeping the fill, the band, the
write out of the loop, the downloader's side path, the controller's `N + i`
([`exact-frames-as-further-indexes.md`](exact-frames-as-further-indexes.md) §What was built). They differ in which two
files a session reads and who names them.

| | (a) the operator pairs | (b) the manifest pairs (**recommended**) | (c) MP4 and MXF stored |
| --- | --- | --- | --- |
| what pairs the files | `--exact-series PATH` beside `--series`; under `--root` a sibling name, `<Series>.exact.sbnd` in `series_path` | the view's metadata's `exactSeries`, which ingest already writes (`lab/av1/tools/ingest_coded.py:61`, `ingest/from-parser/same.py:69`) and the page already reads (`pair.js:5-20`); the session's URL carries the exact series' path as `?exact=`, from the exact transport file the page already fetches (`viewer.js:330-339`) | as (b), each file a standard container |
| server added | about 30: the second store at open (6), the pipeline reading entry `≥ N` from it at `i − N` through a reader of its own (12, `pipeline.rs:121`), `N` from the view's store instead of the lab lever and the planner's count N + M (4), the flag or the sibling rule (8) | about 28 under `--root`: as (a) with `?exact=` parsed as a series name and found as the view is (`server.rs:220`, `series_tree.rs:125`) in place of the flag or rule. Under `--series` the URL is not read (`server.rs:219-229`, read), so the exact file is named by (a)'s `--exact-series PATH`, about 36; there `?exact=` is not read, as the path is not, and with no flag the session serves the view and refuses each ask `≥ N` | (b)'s 28, and each container's index parsed at open: MP4 about 100 (`lab/container-bench/src/parse.rs:93-192`), MXF about 110 (`:428-542`) |
| ingest added | the sibling name written beside the manifest's: a second statement of the pair | **0** | the MP4 writer for AV1 and the MXF writer for HTJ2K (the lab's own packer did both; FFmpeg could not pack the AV1, `docs/disk-layout/containers.md` §Verdict) |
| client added | 0 | 2: `?exact=` on the dial | 2 |
| deploying a series | the two files and the flag or name | under `--root` (`EVERY_SERIES=1`, which `deploy/host-setup.sh:58` writes): the two files ingest writes today, nothing new; the `pair` profile's second server on 4434 (`deploy/README.md` §An optimal-quality series) goes once the second downloader does. Under `--series` (`deploy/server-start.sh` without `EVERY_SERIES`, the lab harnesses' servers): the flag, as (a) | the two containers, re-ingested |
| what proves the pair | §6.2 | §6.2 | §6.2; neither container has a field for the frames' digests or the fingerprint, which stay in the metadata (`containers.md` §Verdict, read) |
| an exact file missing | the view served; the planner counts N and refuses an ask `≥ N` as out of range (`planner.rs:163`, no new line); the page's fetch of the exact metadata fails first, so the lossless button never shows (`viewer.js:333-335`, `:450`) | the same | the same |
| an exact file replaced | a session keeps the store it opened (the tree holds it while one reads, `series_tree.rs:146-169`); a new session opens the new file; a page holding the old metadata gets digests that do not match, so no frame is called *lossless* (§6.2) | the same | the same |
| when a file becomes standard | the store's open for that file only: `FrameStore::with_index` already takes another container's table (`frame_store.rs:53`) | the same | done |

**(b) is recommended.** Under `--root` it adds no ingest line, no deploy step and no naming rule, because the pair is
already named once, by ingest, in the manifest, and read once, by the page; under `--series` it needs (a)'s flag. (a)
states the same pair a second time (a flag or a name), which can disagree with the manifest. (c) is (b) plus the
containers' parsers and writers; the verdict of 2026-10-13, *proposed* on measured rows, kept the `.sbnd`
(`containers.md` §Verdict: no container met all four rules). For the view's file MP4 tied the `.sbnd` on cold open
(159 µs against 168, line 511) and on bytes, failing only the round trip, the tool not packing the AV1 (line 545): so
there (c)'s cost is the packer and the parser, not the open. For the exact file MXF as the lab wrote it opened cold in
14.7 ms at N = 335 against the `.sbnd`'s 0.16 ms (line 519; *measured* on one host, five series). The owner says
following the standard completely is not practical now. Under (b) the move to a standard container
later is one file's open, with nothing above the store changed; under one bundle it would first undo the bundle.

**Counted against E as built and one bundle** (theory; E's own count read from its page):

| | one bundle (E as built) | (b) the manifest pairs |
| --- | --- | --- |
| server, above E's parts | 0 (the lab lever `--exact-from` names N) | about +28 (N read from the view's store, the lever removed); +36 under `--series` |
| ingest | about +12 (the append) | 0 |
| bytes on disk, a pair | 1.00× served from one bundle; 1.82× with the exact bundle kept (§4, derived) | **1.00×**: the two files ingest writes today |
| the send window under `--send-window-follows-cwnd` | sized by the exact frame (§Fixtures) | sized by the view's store, as today (`server.rs:155-157`) |
| at load, at run time | one dial, one session | the same, the second file opened at the session's start |

**Counted against today** (in §3's terms: removed lines read, added lines theory; E's parts are one bundle cured's 28
client and 31 server lines, §3, and `pairFetched` stays under every form, for the digests, §6.4):

| | today | (a) the operator pairs | (b) the manifest pairs | (c) MP4 and MXF stored |
| --- | --- | --- | --- | --- |
| client removed | — | 30, the instance | 30 | 30 |
| client added | — | 28 | 30: 28 and `?exact=` 2 | 30 |
| server added | — | about 61: 31 and 30 | about 59: 31 and 28; 67 under `--series` | about 269: 59 and the parsers' 210 |
| ingest added | — | the sibling name under `--root`, not counted | 0 | the MP4 and MXF writers, not counted |
| **net** | 0 | **about +59**, and the sibling name | **about +59**; +67 under `--series` | **about +269**, and the writers |
| downloader workers | 2 | 1 | 1 | 1 |
| sessions = QUIC connections | 2 | 1 | 1 | 1 |
| admission places a page | 2 (8 pages) | 1 (16 pages) | 1 (16 pages) | 1 (16 pages) |
| fetches at load, besides the view's | the exact metadata and transport file; a second dial | the same two; no second dial | the same two; no second dial | the same two; no second dial |

So against one bundle minimal's about −3 and cured's +18 (§3), separate files cost about 60 lines more than today
(theory). E as built counted more than its estimate (client +39 −2, server +94 −20 of which about 20 the trial's
readings, read on its page), so from the built count (b) comes to about +91 (derived: client 37 + 2 − 30, server 54 + 28).
**The page's decision, under separate files:** one downloader is simpler than today at run time and not in code.

### 6.2 · What proves the two files are one series

**Read.** The page already checks the pair before the lossless button shows (`pair.js:25-38`): the exact series is
HTJ2K, has the view's frame count, size, bits and sign, is read the same way, carries the **same 16-hex
`sourceFingerprint`** (XXH3-64 over the source's frame digests, `ingest.py:360`), and has an xxh3-64 digest for each
frame. Each exact frame decoded is then hashed against its digest (`decoder.js:32-42`), and *lossless* is shown only
on a frame that came from the exact series **and** whose digest matched (`controller.js:385`). So the source
fingerprint the brief asks about is already the proof, and the clinical rule rests on each frame's digest, which a
wrong, stale or replaced file fails. **Theory:** the server needs neither the pair check nor the pair digest that the
12-23 count gave E (§3); a server that joins a wrong pair costs the reader the lossless label on those frames, never
a false one. The tests owed: a session with `?exact=` naming another series' file shows no frame *lossless*; one
naming a missing file still serves the view and refuses each ask `≥ N`; each mutated.

### 6.3 · What built or measured for E depends on one file

**Read** (`exact-frames-as-further-indexes.md` §What was built, §The recount on the fixed build): only the store. The
bundle is written by `28c873d82:lab/one-bundle/one-bundle.mjs` and N given by the lab lever; the planner, the ranks, the
write out of the loop, the wire and the client "see the same indexes" in either form. So every part built stands,
with its tests, and so does every reading of the recount: E passes on DEEP18, LTE and CLEAN, LOSS not decided.
**Theory**, what two files could move: the second file opened at the session's start (under 1 ms, the E page's own
term, and REL already opens two), and an exact ask read through its own reader rather than the view's ring (both files
in the page cache in every run). Neither is expected beyond the container's resolution; the build's row checks it
with E's one bundle against the two files, interleaved, on CLEAN and LOSS, the press and the first picture, the
protocol pushed before its first counted visit.

### 6.4 · Where optimal and exact are told apart

| | today, the release (two downloaders) | after (b) |
| --- | --- | --- |
| ingest | two files and `exactSeries` (`ingest_coded.py:61`) | unchanged |
| the page | `pairOf` and `checkPair` (`pair.js:5-38`); `pairFetched`, `connectExact` (`viewer.js:330`, `:359-378`) | `pairOf` and `checkPair` unchanged; `connectExact` gone; `?exact=` on the one dial |
| the controller | `exactClient`, a second client; `#exactFrames` and the label (`controller.js:128-133`, `:385`) | `exactClient` maps slice *i* to `N + i` of the one client (`view-worker.js:131-135`); the label unchanged |
| the downloader | a second instance | one side path: an ask `≥ N` (`downloader.js:787-800`) |
| the decoder | by route, AV1 or HTJ2K (`controller.js:15`) | unchanged |
| the server | nothing: two series | one rule, **an entry `≥ N` is exact**, N the view file's frame count: the pipeline picks the file, the planner caps the open fill and keeps it, the link ranks the band (`planner.rs:85`, `:119`; `link.rs:143-157`) |

**One place?** One rule each side, from one fact (N): the server from the view's file, the client from the view's
metadata. They cannot be one place, being two processes; the client's rule is set once (`exactOn`'s `from`) and the
server's once, at the session's open. The codecs stay apart in the decoder, since an AV1 frame and an HTJ2K frame need
two decoders. The clinical rule is not moved: *lossless* only on a frame of the exact series whose digest matched.

### 6.5 · The build

Small over E as built: about 28 server lines (36 under `--series`) and 2 client lines, no ingest; against today about
+59 net (§6.1). The lab's one-bundle script and its lever are then unused. Its row is appended to the work ledger **held** for the owner; the release is unchanged.

## Fixtures and limits

Theory only. Code read at `d9e6158a4`, and for §6 at `84c71627d`; the lab lever `--send-window-follows-cwnd` sizes the send window by the
store's largest frame (`server.rs:155-157,210`), on one bundle an exact frame's 2 × 2.11 MB instead of 2 × 0.46 MB, so
a trial using it gives its arms different windows and its page says so; the release at `f893d7743` has the same two downloaders and no pause. Every
added line count is an estimate from the parts named, to be counted by the build. Times and bytes derived from
`dbts_b1` rows measured in one container with the link relay and headless Chromium (U:§2, §Results), not a phone.

## For the owner

*Rewritten 2026-12-24.* On 12-23 this page told you one downloader could be had at about even lines by writing the
lossless frames into the view's own file. You asked instead for the lossless frames to stay in their own file, so that
is no longer the recommendation.

The two files stay as ingest writes them today. Ingest also writes, in the view's description, the name of its
lossless series, and the page already reads that name to fetch the lossless series' description and check it. The
change is to put that name on the one connection as well. The server then opens both files for that connection. It
serves the view's frames as frames 0 to N−1, and the lossless file's frame *i* as frame N + i. Everything the trial
built and measured on the one-file stand-in sits above that point and stays as it is: E passed on three of the four
links and is not decided on the lossy one. The change itself is about 28 server lines and 2 page lines, but the trial's
own parts are not today's either: counted against today, one downloader with separate files adds about 60 lines more
than it removes (about 90 from what the trial actually built), where the single file was about even. What it saves is
at run time: one worker, one connection and one admission place a page, and the second dial. Nothing changes in ingest.
On a server that serves every series no deploy step is new, and the second server on port 4434 can go once the second
downloader goes; a server started for one series needs a flag naming the lossless file.

No new check is needed to prove the two files belong together. The page already compares their sources'
fingerprints, and it calls a frame *lossless* only when that frame's own checksum matches. A wrong or replaced file
therefore loses the label and never gets it falsely. MP4 and MXF would add about 210 lines of parsers plus their
writers, and the October measurement kept our own file format. With separate files, though, switching one file to a
standard container later changes only how that one file is opened.

The build is queued and held for you. Nothing was built or run for this section.
