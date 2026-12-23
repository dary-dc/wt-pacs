# ELEMENT-BUFFER-CONTROL-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/element-buffer-control` at `98ff8aa99` (PR 674, draft into
`claude/release-v0`), by §Reviews of `docs/queue-measure-2026-12-22.md`, 2026-12-23.

## What was checked, and how

* **Protocol before rows.** `92c9a357b` (§1: decision, outcomes A/B/C, P1–P6, protocol) is an ancestor of `e5a1a52b4` (rows);
  `git diff 92c9a357b 98ff8aa99` leaves §1 untouched (the first hunk is §2's heading). The author's Resume records the push at 22:14.
* **Rows are what the page says; numbers recomputed** from `lab/video-buffer/rows/2026-12-22.jsonl`: medians 307 770 / 307 796 /
  308 709 B (src-auto / src-metadata / MSE load), largest spread 63 B (src-auto), reloads 234 / 234 / 235 B with both requests 304;
  `remove(0,1)` → [1.28, 2.56], seek back `readyState` 1, no request; quota arm: refusal at fragment index 28 at [0, 8.96],
  front evictions [1.28, 10.56] … [8.64, 17.92], refusal at index 56, then [11.52, 20.6]; the three rounds' append sequences identical.
* **Sources verbatim.** Every quote of §2 found at its cited source on 2026-12-23: WHATWG HTML *Media elements* (5 quotes),
  MSE Editor's Draft 09 November 2026 (6), Chromium `multi_buffer_data_source.cc`, `multi_buffer.cc`, `url_index.cc`, `limits.h`,
  `source_buffer_stream.cc`, `demuxer_memory_limit*.{h,cc}` (constants and comments, some across line breaks), Firefox
  `StaticPrefList.yaml` and `TrackBuffersManager.cpp` (150/20 MiB), WebKit `SettingsBaseCocoa.mm` (165/304 MiB, the iOS comment).
* **Rerun** (measured, 2026-12-23; same fixtures and limits as the page: headless Chromium 159.0.8154.112 on loopback, aioquic 1.10.0,
  a 4-core cloud container, `usb_cine`/`usb_cine_long` fetched and checked against their pins, clips rebuilt by `clips.sh` with
  FFmpeg 6.1.1's SVT-AV1 to the page's exact byte sizes 294 080 / 294 996 / 2 279 346): seed 1, 3 rounds, the same arm order.
  Every row's `state`, `appends`, `file` and request list (path, range, status, bytes queued) equals the author's; UDP bytes
  within 100 B (medians 307 796 / 307 771 / 308 685; reloads 234). Rows: `rerun/2026-12-23-seed1.jsonl`.
* **Mutants** (the cell has no tests; each mutant changes the cell's result): (1) the quota arm without
  `--mse-video-buffer-size-limit-mb`: all 65 fragments appended, [0, 20.6], no eviction, no refusal — the eviction seen is the
  lever's (`rerun/mutant-no-quota-flag.jsonl`); (2) the server never matching `If-None-Match`: the reload costs 302 744 B and
  answers 200/206 — P3's 234 B discriminates (`rerun/mutant-no-etag-match.jsonl`). Both killed.
* **Scope of the change.** Only `docs/client/evidence/what-the-browser-keeps-for-a-video.md`, `docs/lines/codecs.md` and
  `lab/video-buffer/` (no `server/`, `client/`, `ingest/` change). `scripts/comment_budget.sh`: ok. `bash -n`, `node --check`,
  `py_compile` pass. Gate: stopped at its prerequisites here too (no `wasm-pack` in this container: the WASM client is not built;
  nothing installed), log `gate.log`; PR 674 has no CI run (its base has none). No queue, campaign or lever name in `docs/` beyond
  the line doc.
* **Arms at their best.** The plain `src` arms use a moov-first file, the MSE arms a fragment a group, both from the same frames; the
  server answers an open range whole as nginx does. No arm is handicapped for the questions asked.

## Blockers

None.

## Minor

* **m1. P2's cause is theory, written as fact in the plain words; its refutation is loopback-only in §4.** On loopback the whole
  0.29 MB arrives within milliseconds of the one open range, before any deferral could act; the page labels the cause (the
  stream's credit above the clip) **theory** in §3, but the plain words say "because the server sends the rest of the file faster
  than the browser stops reading" and §4's cell says "on a small clip saved nothing (P2)" with no "on loopback". Fix: scope both
  to loopback and keep the cause labelled theory; on a slow link the outcome is not measured.
* **m2. P4 and P5 are judged against criteria narrowed after the run.** As registered, P4 is refuted if "`buffered` differs from
  what was appended" (after `remove(0, 1)` it was [1.28, 2.56], not [1, 2.56]) and P5 if "an append is refused while ranges
  behind `currentTime` remain" ([8.64, 8.76) remained at the second refusal). The page writes "holds, rounded to key frames" and
  "holds as read … behind `currentTime`'s group". Both outcomes are what the sources predict — the MSE range-removal algorithm
  sets the removal end to the next random access point ("If this track buffer has a random access point timestamp that is
  greater than or equal to end, then update remove end timestamp to that random access point timestamp", MSE ED 09 November
  2026, read 2026-12-23) and Chromium never collects the group holding `currentTime` — but the page should say the predictions
  as written missed the group granularity, quote the removal step, and call them held at group granularity.
* **m3. WebKit's video quota.** §2.2 gives "304 MiB a `SourceBuffer`, 90 % of it for video". `SourceBuffer.cpp` gives every buffer the
  10 % audio share ("Allow a SourceBuffer to buffer as though it is audio-only even if it doesn't have any active tracks (yet).")
  and adds 90 % when it has video: a video-only buffer may hold the whole 304 / 165 MiB. It also returns the platform's
  `platformMaximumBufferSize()` first when non-zero, which was not read. The verdict's arithmetic is unchanged (it uses 15 MiB
  as the floor and 165 MiB as the iPhone figure).
* **m4. The result is not linked from the element's design page.** `docs/design/us-element-play.md` §4 *Open*, row "a failure while
  playing (`video.error`, an append refused)", still reads "evidence so far: none"; the cell now shows when Chromium refuses an
  append (headless, one series). CLAUDE.md *Keeping it true*: the result changes that line in the same commit.

## Nits

* **n1.** §5's "a frame shown is decoded from its group's key frame at each seek" carries no label (theory: not measured here).
* **n2.** The `--mse-video-buffer-size-limit-mb` switch is defined in `media/base/media_switches.cc` (`kMSEVideoBufferSizeLimitMb`)
  and read in `source_buffer_state.cc`; cite both.
* **n3.** `h3_server.py`'s `file.startswith(self.root)` admits a sibling directory sharing the root's prefix (`www2/`); loopback lab
  only, but `startswith(self.root + os.sep)` costs nothing.

## Verdict

No blocker. The rows reproduce exactly on a second container, every quote is at its source, both mutants are killed, and the
claim stays inside its fixtures save m1's wording. Not merged (the row's brief).

ready to merge: `claude/element-buffer-control`, `98ff8aa99` (PR 674), with m1–m4 for whoever merges or the line's next row.
