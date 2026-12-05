state: done
started: 2026-12-05 18:26 UTC
heartbeat: 2026-12-05 18:29 UTC
by: hzm3n63N
outputs: findings in this file; REVISIT-COST, EXACT-FAILED-BLOCKED, HELD-WRITES, NATIVE-OFF and each one's review appended to docs/queue-2026-11-30.md (rows below PHONE-TOUR-RECOVERED-REVIEW, briefs after its brief); docs/lines/client.md §Open 4; no code, no PR
## Resume
Done 2026-12-05 18:29 UTC. Nothing left to resume.

## Result

1. **Ranked by what a reader feels**: the re-decode past the memory window (REVISIT-COST), a frame checked false painted under
   `?delivery=exact` (EXACT-FAILED-BLOCKED), writes held until quiet (HELD-WRITES), the native path in the server and the build
   (NATIVE-OFF). Each row is one question with its review, not merged, for the release after; RELEASE-1207 does not wait for them.
2. **Premises corrected**: F1 adds no data a WebTransport session cannot already get (`--series` serves its series to any path): it is a
   second protocol surface, not an exposure. F4 is one tap from the list, not only a typed address. The writes' hold was timed on the
   page view, which is gone.
3. **No row**: the asynchronous writer (its phone writes kept up, *measured*; its read is measured on the way by REVISIT-COST) and the
   view worker's cloud fill (nothing left to choose since the page view's removal; FRAME-PACK-DEFAULT has the fill's real cost).
4. **No owner decision is needed**: F4's blocking and the native flag carry out rules already decided; the two measurements decide by
   adopt-when-no-regression. The owner may overrule NATIVE-OFF's default.
5. Fixtures and limits: read, not run (code at `abc59e2c7`); every number quoted from its file, three DBT volumes, one phone, one laptop,
   one cloud host; no ultrasound clip, no large series.

**For the owner, in plain words.** The second reading of PR 450 left seven loose ends; I sorted them by what someone reading a study
on a phone would notice. The one they notice most: the phone keeps only about 15 of `dbts_b1`'s 50 slices decoded in memory, so
scrolling back further re-decodes, about 0.05 to 0.17 s a slice and more when slices are coded in groups; nobody has timed that on a
phone, so a row times it and asks whether the memory budget or the group size, rather than a new store, is the cure. Second, the
"exact series" link on the list still shows a slice whose check failed (with a warning), which the design forbids; a small change
blocks it. Third, the cache waits for the download to finish before writing, a choice measured on a viewer we since removed; a row
re-times it and checks what a reader who leaves mid-download loses. Last, the server still answers the paused native client's
protocol; it reveals nothing extra, but it is code exposed for no user, so a flag turns it off by default.

## Findings

Read at `claude/release-2026-12-04` `abc59e2c7` (the release under review for `main`, PR 493), against `docs/reviews/pr-450.md` §3-§5 at
`c5b811b9b`. Nothing run: every number below is quoted from the file named beside it, with its label; *theory* and *derived* are mine
where no file is named. Ranked by what each changes for a reader of a phone on a lossy wireless link.

### 1 · The re-decode on every revisit (§4 item 4): a reader waits for it, and it is not timed on a phone

* **Mechanism.** The view holds the decoded frames that fit in 256 MiB (`controller.js` `memoryWindow`): for `dbts_b1`, 2560 x 3328 at
  two bytes a sample, 17.0 MB a frame, so **15 of 50** (*derived*). A step back past them reads the coded frame from the cache and decodes
  it again; at G = 8 a frame mid-group needs every frame before it in its group (up to 8 decodes, *derived*).
* **Matters for the target: yes, most of the seven.** It is the only one a reader feels on every scroll back. A phone decodes a view
  frame in 48 ms (round 2) to 173 ms (inside a fill) (*measured*, `docs/design/delivery.md` §2; two different measures, as
  PR-450-READ-REVIEW's M2 says), so 0.05-0.17 s a slice at G = 1 and up to ~1.4 s at G = 8 (*derived*). VIEW-FEEL saw freezes up to
  1.4 s on a warm phone at Q 8, cause not shown.
* **Measured already.** Decoded frames on disk do not pay on the phone (CACHE-INV-DECODED: writes 127 MB/s against ~358 needed,
  *measured* cell S); that alternative is closed for phones. Not measured: the revisit itself, end to end, on any device; the phone's
  cache read (P1). `docs/design/client.md` §4 *Open* lists it.
* **Premise questioned.** The fix may not be a store at all: the window's 256 MiB, the group length (G = 1 against 8 on revisit) and
  the order the want refills behind the reader are the levers a reader sees. The row times them; it builds nothing.
* **Row: REVISIT-COST** (protocol, cloud cell, phone command).

### 2 · F4, a frame checked false is painted under `?delivery=exact`: decided, not built, and one tap from the list

* **Mechanism.** `controller.js` `take` puts every frame; `screen.js` `markOf` marks one checked `false` *NOT EXACT — <reason>*. It is not
  kept on disk (`downloader.js` `keep` keeps only `exact === true` or `"unchecked"`), so a reload asks it again. Under the default
  delivery a failed exact slice is never painted (`showExact`).
* **Matters: rarely, but against a rule.** "Off by default" understates it: the list links *exact series* (`?delivery=exact`,
  `list.test.mjs`), one tap. How often (*theory*): the wire cannot cause it (QUIC's AEAD, `where-a-frame-can-be-corrupted.md` Q1);
  only a store changed at rest or a decoder's fault can, and asking again returns the same bytes for the first. When it happens the
  reader sees a picture known not to be the original, which the product's rule (the final image is bit-exact) and
  `docs/client/design.md` §Rules ("blocked, never painted") forbid.
* **Change, its cost.** Not stored for painting: the slice shows the cleared canvas with *NOT EXACT — <reason>, not shown*; no
  re-ask loop. A few lines in `take` and `markOf`, a test failing on the parent, mutants; `ARCHITECTURE.md` row 2 closed in place.
  Nothing to time: the path runs only on a failed check (a fill with none is untouched; the review confirms by reading).
* **Row: EXACT-FAILED-BLOCKED.**

### 3 · Writes held until quiet (§4 item 2): its reason was timed on a client that is gone

* **Mechanism.** `cache.js` `write` queues every frame's bytes behind `quiet()` (`downloader.js` `isQuiet`: nothing wanted
  but the keep part, no ask queued, decoders idle). Until then the bytes sit in `pending`, unbounded.
* **Cost (*derived*).** Memory: up to the series' coded bytes, 23 MB for `dbts_b1`'s view and 107 MB for its exact series, beside
  the 256 MiB window. A tab closed or frozen before quiet keeps nothing (*theory*), so on a slow link (`dbts_b1`'s 23 MB view at
  20 Mbit/s is ~9 s, *derived*) a reader who leaves mid-fill pays the whole download on the next open.
* **The premise.** The ×1.46 (write at each `done`) and ×1.09 (one at a time) were *measured* on the page view (gone), 200 frames of
  160 x 160, SwiftShader (`cache-plan.md` §11.15). The phone's coded writes kept up during a fill, writer idle 60-70 %, fill +41 ms
  (*measured*, cell S, writes not by the downloader). So holding may no longer pay; nobody has timed it on today's client.
* **Row: HELD-WRITES** (protocol and cloud cell; the phone command).

### 4 · F1 and F2, the paused native path in the deployed server and the default build

* **F1's premise corrected.** "Serves a raw session the whole `--series` store" is true but adds no data: under `--series`,
  `store_for` returns the one series for **any** WebTransport path too (`server.rs` `Series::One`). What `wt-pacs/1` adds is a second,
  internet-reachable protocol path (`serve_raw`, no HTTP/3 layer) that no shipped client uses: surface, not exposure. No reader sees it.
* **F2.** The image builds `-p series-server` only (`deploy/Containerfile`), so it compiles no native code; it copies the crate for
  the workspace to resolve. `default-members` makes a plain `cargo build`/`test` build it (no wgpu: `paint` and `window` are
  features); the gate's four native steps name `-p native-client` and are unchanged by it.
* **Change, its cost.** A server flag for `wt-pacs/1`, off by default (the native tests and `docs/native/`'s commands turn it on);
  `client/native` out of `default-members` (one line; a separate workspace would duplicate the `[patch]` of wtransport: not
  worth it). Nothing on the frame path: no timing owed, the review confirms by reading the diff.
* **Row: NATIVE-OFF.** Last: it changes nothing a reader sees.

### 5 · No row: the asynchronous OPFS writer (§4 item 5) and the view worker's fill on the cloud host (§4 item 6)

* **Async writer.** Its writes are the phone's measured case: `createWritable` coded frames kept up, 9.9 MB/s, one behind
  (*measured*, cell S). Its reads: 0.53 ms for a 0.52 MB synthetic frame, Chromium desktop (*measured*, `cache-io-thread.md` S1);
  on the phone unmeasured, but against a 48-173 ms decode a read would have to be ~100x slower to matter (*derived*). REVISIT-COST's
  split (read against decode) measures it on the way; a row of its own would answer nothing more.
* **View worker's fill.** ×1.26 slower than the page view on SwiftShader (*measured*); a tie on the round's phone and laptop
  (*measured*). The page view is removed, so there is nothing left to choose; FRAME-COPY found where the fill's time goes (the copy
  out of the decoder, 243 -> 136 ms a `dbts_b1` frame with the native pack, *measured*, cloud) and FRAME-PACK-DEFAULT is on it.

### Fixtures and limits

Read, not run: the code at `abc59e2c7`; the documents and status files named. The fixtures every number rests on: three DBT
volumes of one dataset (`dbts_b1` the largest, 50 frames), one premium phone and one laptop (round 2, 2026-12-01), one 4-vCPU cloud
host with software decode or SwiftShader. No lossless breast ultrasound clip, no large series, no Firefox or Safari timing, no lossy
link beyond the relay cells. Points F3 and F5 of the review are owned elsewhere (F3 documented as a limit; F5 by docs rows) and not
ranked here.
