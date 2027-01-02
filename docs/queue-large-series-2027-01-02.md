# 2027-01-02: series of several GB

The product's target is large series, several GB each, and no series the viewer can open is near that (the largest is about 0.2 GB coded; `frames_250k_deep`, 8 GB, is bytes for the server's disk tests only). The owner, 01-02: it has to be taken into account, at least not to break, and to be optimized for; synthetic series stand in until real ones are found. It touches almost every part of
the project, so the map comes before any fix.

The rules of [`queue-measure-2026-12-22.md`](queue-measure-2026-12-22.md) §Rules of this file and the head of [`queue-list-2026-12-30.md`](queue-list-2026-12-30.md) (dates, a review's fixes) hold here. Nothing is merged and no default changes.

Closes 2027-01-31 23:59 UTC.

*Size has two axes, and they break different things:* many frames (an index, a list, a scroll bar, files in a store) and large frames (a decode, a transfer, memory). "Several GB" is the **coded** size that crosses the network; give the decoded size beside it. Every result says which series it used, where each is synthetic, and what a synthetic one cannot tell.

*A break found gets its fix row and review the same day*, by the row that found it, when the fix is clear and local; a structural one goes to LARGE-SERIES-PLAN. Everything else waits for that plan, so that nothing is optimized before the map says where the time goes.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| LARGE-SERIES-MAP | 01-01 00:00 | — | `docs/queue/LARGE-SERIES-MAP/page.md` on the ledger | 12-31 23:59 |
| LARGE-SERIES-VIEW-FIX | 01-01 00:00 | — | `claude/large-series-view-fix` from `claude/release-v0`, draft PR into it; `docs/queue/LARGE-SERIES-VIEW-FIX/page.md` on the ledger | 12-31 23:59 |
| LARGE-SERIES-VIEW-FIX-REVIEW | 01-01 00:00 | LARGE-SERIES-VIEW-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LARGE-SERIES-MAP-REVIEW | 01-01 00:00 | LARGE-SERIES-MAP done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LARGE-SERIES-MAP-FIX | 01-01 00:00 | LARGE-SERIES-MAP-REVIEW done | `docs/queue/LARGE-SERIES-MAP/page.md` corrected in place on the ledger | 12-31 23:59 |
| LARGE-SERIES-MAP-FIX-REVIEW | 01-01 00:00 | LARGE-SERIES-MAP-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LARGE-SERIES-FIXTURES | 01-01 00:00 | — | `docs/queue/LARGE-SERIES-FIXTURES/page.md` on the ledger; the generator on `claude/large-series-fixtures` from `claude/release-v0`, draft PR | 12-31 23:59 |
| LARGE-SERIES-FIXTURES-REVIEW | 01-01 00:00 | LARGE-SERIES-FIXTURES done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LARGE-SERIES-FIXTURES-FIX (appended by LARGE-SERIES-FIXTURES-REVIEW, 01-02) | 01-01 00:00 | — | `docs/queue/LARGE-SERIES-FIXTURES/page.md` corrected in place on the ledger; `claude/large-series-fixtures` (PR 1120) | 12-31 23:59 |
| LARGE-SERIES-FIXTURES-FIX-REVIEW (appended by LARGE-SERIES-FIXTURES-REVIEW, 01-02) | 01-01 00:00 | LARGE-SERIES-FIXTURES-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LARGE-SERIES-RUN | 01-01 00:00 | LARGE-SERIES-MAP-REVIEW done, LARGE-SERIES-MAP-FIX-REVIEW done, LARGE-SERIES-FIXTURES-REVIEW done, LARGE-SERIES-FIXTURES-FIX-REVIEW done | `docs/queue/LARGE-SERIES-RUN/page.md` on the ledger; rows and rig on `claude/large-series-run` from `claude/large-series-fixtures`, draft PR | 12-31 23:59 |
| LARGE-SERIES-RUN-REVIEW | 01-01 00:00 | LARGE-SERIES-RUN done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LARGE-SERIES-PLAN | 01-01 00:00 | LARGE-SERIES-RUN-REVIEW done | `docs/queue/LARGE-SERIES-PLAN/page.md` on the ledger | 12-31 23:59 |
| LARGE-SERIES-PLAN-REVIEW | 01-01 00:00 | LARGE-SERIES-PLAN done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |

## Briefs

### LARGE-SERIES-MAP

*Reading, specifications and arithmetic; no build, no run.* What happens to each part of the product when a series is 1, 4 and 10 GB coded, along both axes? (1) **The target:** which breast tomosynthesis, ultrasound and other series reach that size, with frame counts and frame sizes, from published sources (quoted); three or four
shapes to design for. (2) **Every part, in the order the bytes travel:** ingest (time, memory, temporary disk); the bundle and its index; the server (opening a series, index in memory, reads, page cache, many readers of different series); the messages (the list, the metadata's size); the transport (how long a fill lasts on
the study's links, sleep and network changes during it); the page (first picture, metadata parsing, the frames' bookkeeping, memory); the device's store (each browser's documented quota and eviction, quoted; number of files; what happens when it fills in the middle); decoding; the slider and the other views; telemetry. For each: the
term that grows, with what, the line of code, the predicted first size at which it breaks or the reader notices, and a label. (3) **What changes in kind, not only in size:** for example a fill that no reader waits for, so that what is asked first decides everything; a store that cannot hold one series; a memory copy that is always passed.
(4) The ten items most worth checking, in order, with the run that would settle each. What `docs/adr/disk-access.md` and others already measured at several GB on the server is cited, not repeated.

### LARGE-SERIES-VIEW-FIX

*Plan.* Decided: two clear, local breaks in `client/view/controller.js` found by LARGE-SERIES-MAP (its page §2 *The page*, §5).
(1) `wantOrder` with a direction is O(n²) in the groups: `ahead.shift()` and `behind.shift()` inside the loop (`:52-55`);
measured as a function, 173 ms at 50k frames and 4.2 s at 200k a call, against 49 ms with no direction. Simplest form: two
read indices into `ahead` and `behind` in place of `shift()`, the order unchanged frame for frame; nothing else moves.
(2) A decoded frame over 256 MiB gives `memoryWindow` 0 (`:81`), so the want is empty and nothing is shown. Simplest form:
the window is at least one frame. It removes the empty want; it adds no flag. Checked by: the existing order tests pass
unchanged; a new test that the order at n = 200k with a direction equals the old code's on a small n and runs under 100 ms
(mutated: restore `shift()` and see it fail on time, or break the order and see it fail on equality); a test that a
12000² 16-bit frame's opening want is `[0]`, mutated. `scripts/gate.sh --brief`. The line doc the controller belongs to
gets its date. No default changes; nothing merged.

### LARGE-SERIES-MAP-FIX (appended by LARGE-SERIES-MAP-REVIEW, 01-02)

*Plan.* Decided: the map's page corrected in place from `docs/queue/LARGE-SERIES-MAP-REVIEW/findings.md`; reading and
arithmetic only, no other file. (1) B1: §2 *The messages* and §4 item 9 say the list passes 64 KiB on the still order
(a jump, no direction yet: every frame its own range) at a window of ~4,100–4,700 frames, so F from 1 GB on its first
jump; the table of the findings cited, the directed case kept beside it; item 9's run becomes a jump to mid-series
on F at 1 GB, then a directed scroll. (2) m1–m5 as written there: item 1's 370k figure, the decode reference frame
named and the L decode verdict kept theory, g = 1 for the empty want, `format.rs:73-78` and the `as u32` order, the
copies counted per part. The mechanism of the list's fix is not chosen here: it stays a line for LARGE-SERIES-PLAN.
Checked by: each changed line points to code or the findings' script; nothing else in the page moves (a diff read).

### LARGE-SERIES-MAP-FIX-REVIEW (appended by LARGE-SERIES-MAP-REVIEW, 01-02)

Blind, §Reviews: `list-size.mjs` rerun at `eb9e5198e4`, each corrected figure recomputed, the diff holds only B1 and
m1–m5. Ends "holds" or fix rows.

### LARGE-SERIES-FIXTURES

*Options, then the build.* (1) **Real data first:** is there a public series of 1 GB or more coded, or close, with a licence we can use? `docs/FIXTURES.md` lists what was surveyed; search again for this question alone, and say what was searched. (2) **Synthetic, compared before one is built:** sizes only (bytes of the right length, a trivial decode: enough
for disk, messages, transport, store); decodable frames (real codestreams: needed for decode, memory and paint); a real public series repeated or varied so that frames differ; generated on the fly by the server against written to disk. For each: what it can and cannot show, the time and disk to make it, whether two frames may share bytes without
fooling a cache, a digest or a compressor. (3) **Build the least set that serves the map's questions:** one generator, deterministic from a seed, with frame count, frame size and its spread, and form as arguments; no generated bytes committed; `docs/FIXTURES.md` gains its section. It must run in a cloud container: say the container's disk and
memory, and the largest series it holds. Checked by: the product's ingest or packer accepts it, the server serves it, the viewer opens it, its digests verify.

### LARGE-SERIES-FIXTURES-FIX (appended by LARGE-SERIES-FIXTURES-REVIEW, 01-02)

*Plan.* From `docs/queue/LARGE-SERIES-FIXTURES-REVIEW/findings.md`. Decided: the generator stays as it is; the real-data answer is corrected.
(1) B1: fetch the whole-body CT named there (`nlm_visible_human_project`, series `1.2.826.0.1.3680043.8.498.10164859018672801577886717887326215870`,
3.4 GB stored, about 75 s at the page's fetch rate), quote its licence from the collection's own page, ingest it whole with
`ingest/from-dicom/from_dicom.py` (its time, peak memory and coded size measured), pack, serve, open on demand in the viewer check. Then
§1's table and verdict rewritten in place (the largest real series the ingest takes, its coded size measured), `docs/FIXTURES.md` §Large series'
first sentence and the line doc's *Waits for the owner* and *Owed runs* corrected on `claude/large-series-fixtures` (the series named for the
run's first size). If the ingest refuses the whole series, say by which rule and keep the 32-object figure as derived. (2) m1–m5 as written
there. No generated or fetched byte is committed. Checked by: the ingest's "every one exact" line on the whole series, the viewer check's line,
and a diff that moves only B1 and m1–m5.

### LARGE-SERIES-FIXTURES-FIX-REVIEW (appended by LARGE-SERIES-FIXTURES-REVIEW, 01-02)

Blind, §Reviews: the series' coded size recomputed from the fix's rows, the licence quote checked at its source, the ingest and the viewer
check rerun on a sample of the series, the diff holds only B1 and m1–m5. Ends "holds" or fix rows.

### LARGE-SERIES-RUN

*Question, one:* what breaks, and where does the reader first wait, when a series of 1, 4 and, if the container holds it, 10 GB goes through the whole product? Both versions: `claude/release-v0` and `claude/ordered-list-only`. **First that it works**, end to end: ingest, serve, open, scroll far, turn back, jump to the end, reload, a store that fills in the middle, a page with no store, two readers on two series.
Every step records time, peak memory on both sides, bytes on disk and errors. **Then the map's ten items**, each prediction beside its figure. Synthetic series, headless browser, no phone: say what that leaves open. Each break gets its fix row, or a line for the plan.

### LARGE-SERIES-PLAN

*Reading only.* From the map and the run: what has to change for series of several GB, in order of what a reader gains on common gestures, each with its mechanism, its simplest form, the line that owns it and its cost; what needs nothing; what only a phone or a real series can tell. Structural changes are proposed to the owner, not queued. Ends with one screen of plain words.
