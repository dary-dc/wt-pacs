# COPIES-SOCKET-TO-SCREEN-REVIEW: findings on PR 931 (`claude/copies-socket-to-screen` b68f3234c)

Blind review, §Reviews of `docs/queue-measure-2026-12-22.md`, 2026-12-26. Reviewer wrote none of the work.

## Checked, and holding

* **Page before the run.** Protocol `8a67d1a43` committed 21:21:21 UTC; the setup run 51849803788 (at `a798d2190`) failed at
  its mutant step, so its counted step never ran; the counted run 51851180616 started 21:33:22 at `922998be9`, whose
  diff against `a798d2190` is the mutant alone (`copy-short` to `copy-shifted`, bench.js one line, README and run.mjs
  comments). No arm, threshold or prediction moved.
* **Rows are what the page says.** Recomputed with my own script from `rows.jsonl`: 280 frames, 5 rounds × 56, every
  (round, index) once; 280 `exact`, 280 `copyExact`, 56 of 56 `uploadExact` in round 0; coded sum 67 812 443 B (mean
  1 210 936.5), decoded 4 076 940 B. Every s/GiB figure and ratio in §Results equals `table.md` and `read.py`'s output.
  Pricing every arm per coded byte frame by frame (rather than the page's mean 3.37 factor): `copy-out` 14.9 % of the
  decode (page 14.6), `upload` 3.3 % (3.1), the rest within 0.1 point; the paired per-frame (copy-out − copy-kept) /
  decode median is 11.7 % (page 12 %). Mutant files: `copy-shifted` 56/56 off digest, copy and read-back;
  `upload-offset` 56/56 read-backs wrong, digests right — as the page says.
* **Code.** `read_test.py` passes; three mutants of `read.py` each fail it (all arms priced by coded bytes; mean of the
  rounds' medians in place of the median; a digest miss not counted inexact). The bench's product calls match
  `client/decode/htj2k.js:57,71-72`, `decoder.js:27`, `xxh3.js:23`, `frame-buffer.js` (an `ArrayBuffer` outside the
  lab's shared setting). The workflow: own file, push to its branch only, `contents: read`, actions pinned by commit, no
  secret. Nothing outside the brief changed (lab dir, the page and its rows, `docs/app/README.md` one line,
  `docs/lines/app.md`).
* **Sources spot-checked.** `WebAssembly/website` `features.json` at `3d28b947a988`: multiMemory Chrome 120, Firefox
  125, Safari none — as quoted. The memory-control `Overview.md` quote at `62fac131de7e` is verbatim. Client line
  citations of §1 rows 5, 6, 7, 9, 11–15 read at `aa62b4f8d`: as stated. Engine lines (Chromium, ANGLE, WebKit) not
  re-read here.
* **Gate.** `scripts/gate.sh --quick --brief` stops at prerequisites (`client/transport/wasm/pkg` missing; `wasm-pack`
  not in this container, not installed). By hand on b68f3234c: comment budget ok; links 3 unresolved, the same 3 as on
  `claude/app-docs-gather` (pre-existing); line docs within 12 288 B (`app.md` 6 336); no personal path; lab absent ok.
  CI's gate did not run (the PR is into `claude/app-docs-gather`). The bench was not rerun: its figures are recomputed
  from the committed rows only.

## Blocker

* **B1 — the verdict leaves out half of its own pre-registered rule.** §The decision: a copy shows when "its price a
  coded GiB delivered is at least 5 % of the decode's on the same runner, **or it is on the wait for a frame painted at
  once**". The verdict and P5 weigh only the 5 % half. Read against the code, rows 6 (the cache's `slice`,
  `downloader.js:230`, before the post to the decoder), 9 (D), 12 (the copy out) and 13 (the hash's 16 KiB copies,
  inside `checked` before the picture is posted) are each on the wait for a frame painted at once, and rows 6 and 13 are
  marked removable by us. By the rule as written they show and "its removal is queued, by its gain"; the page says
  "none shows" and closes the hunt. *Fix, in place, no new run:* evaluate the second clause for every row from the rows
  already committed (per frame on this runner, in ms of the wait beside the decode's 10.6 ms median), say which pass
  it, and for each that passes and is removable by us either queue its removal by its gain or state, labelled, why not;
  the rule itself is not rewritten after the run. If the verdict's "none shows" changes, the page's `docs/app/README.md`
  line and the line doc change with it.

## Minors (wording; gathered with B1's fix)

* **m1** §3 omits the memory-control proposal's own sub-proposal for exactly the page's-WebTransport case:
  "BYOB (and friends) for WebAssembly.Memory" (`proposals/memory-control/byob.md` at `62fac131de7e`): "This would enable
  various Web APIs like `fetch`, `Blob`, and OPFS to write directly into WebAssembly memory without intermediate
  copies" (`Overview.md`), on **shared** memories only. Add it as a row (standing with its parent, Phase 1; engines
  none; would take D away for the page's WebTransport, with a shared decoder memory), beside the probe's refusal.
* **m2** Verdict, "Where they go is the messages and the threads": reached by elimination across two runners, it is
  *theory*; label it.
* **m3** Defects: the remedy named is the fixed ring of frame slots (choice (c)); since then the owner ruled a fixed-size
  ring out and FRAME-BUFFER-REUSE's question took it (`frame-memory-ownership.md`, on its branch). Point there instead
  of to the ring as the waiting remedy, here and in the Result's plain words.
* **m4** "In plain words": "copied about ten times" — give the count per route from §1's table (the page's own
  WebTransport on Android and the shared memory differ).
* **m5** §Verdict, "Uploading straight from the decoder's memory ... costs the same": of what was timed (row 16 and the
  staging, by the page's own theory), not the texture's write; carry the scope into the sentence.
* **m6** `bench.js` imports `built` and `instantiate` from the same module in two lines: one.

Not ready to merge. Fix row COPIES-SOCKET-TO-SCREEN-FIX and its review appended to the queue file.
