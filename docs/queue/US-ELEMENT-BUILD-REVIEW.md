# US-ELEMENT-BUILD-REVIEW

state: done
started: 2026-12-08 23:45 UTC
heartbeat: 2026-12-09 00:11 UTC
by: YaDDPVBQ
outputs: claude/us-element-play 29c6c4aed (the blocker's fix: client/view/view-worker.js, client/view/element.js,
  lab/element/paths/README.md, docs/design/us-element-play.md section 6), 9538069d3 (docs/lines/codecs.md); findings here; the
  review's checks in docs/queue/US-ELEMENT-BUILD-REVIEW/. Reviewed: claude/us-element-play at 9015766b7 against its base 56d5d12ec
  and protocol C (claude/us-element:docs/design/us-element.md section 7.4 at 130618eaf). No PR, nothing merged.

## Resume
Done. Next: the phone's cells as the line says (docs/lines/codecs.md); S2's reader split (F2 below) before S2 counts.

## Findings

**Blocker B1, fixed in place (29c6c4aed).** Measure 1 is not alike: protocol C puts E's `MediaSource`, `sourceopen` and init segment
inside the first picture ("E's MediaSource, sourceopen and init segment inside; O's decoder creation and configure() inside"), but
the build made E's `ElementSource` (its `MediaSource`, the handle posted, `sourceopen`, the init segment appended) at the view
worker's `start`, before the page's connect sets `issuedAt`, while our decoder is made after it. The fix makes the source at the
connect, from the module imported at start. **Measured** (interleaved ABBA, 6 rounds, each 2 runs a side, `race.mjs --arms E` on
`rules.mjs`'s synthetic ramp, 160 x 120, 24 frames at 10 a second, Q 8 G 8 4:2:0; headless Chromium, software, SwiftShader, this
4-core cloud host, P 16.7 ms): E's first picture median 123.2 ms before (81-131), 127.3 ms after (104-139), n 12 each: +4 ms, inside
one P here, so the dry run's first-picture rows stand as function checks. The phone's cost of this setup is not known; the fix makes
the definition the registered one. `rules.mjs` green after; no test pins the timing (the interleaved run is the evidence).

**F2, owed before cell S2 counts (not a blocker for the build).** E's revisits are paints from our store, not seeks: a paused
`show(i)` first asks the worker to `cover(i, null)`, which paints slice i at once if the store holds its luma from an earlier visit
(`holdView`), and the harness's end is that `shown`. In the dry run E's back steps read a median of 16-17 ms on 7 of 10 runs (one P,
as ours) and forward 33-50 ms (*derived* from `dry-2026-12-08-read.tsv`); every back step and, on the short clips, every jump lands on
a visited slice. The reader should report E's moves split into first visits (the element's seek) and revisits (our store), since the
protocol's predictions for E are about its seek. The design's section 6 now says so; the reader is unchanged.

**F3 (nit, disclosure).** `--grey8 420` lossless now writes BT.709 (`GREY420` in `encoder_args`): **measured**, 20 of 20 payloads
differ from the base, decoded digests identical. It is not the default (`400`) and no product series uses it, but the committed golden
`client/contract/av1/payloads/grey420/g8` and the `g8f` probe unit were made without it, so `make_golden.py` no longer reproduces
them, and the earlier 4:2:0 grey measurements were of the form without a colour description. Section 6 names the lossy form only.

**F4 (nit).** Every `--lossy` series' metadata gains `sequenceHeader` (one key; payloads identical, *measured*); read only by
`element.js`. Named in section 6.

**F5 (nit, a bias named in the README after the fix).** The element's page modules (`element.js`, `element-page.js`, `fmp4.js`) load
before the connect, with the page, so E's module load is not timed; ours preloads its codec modules the same way.

**Checked and holding.** The switch off: the page's new paths are each guarded on the element (read); no element module fetched
(`list.test.mjs`, `rules.mjs`); `acceleration` reaches the decoder only through `?opts=`, a lab parameter the product host refuses.
The harness: one page, one runner, the same calls and ends for every arm (`?paths=1`), each arm twice a round mirrored, a fresh
browser a run; measure 2's anchor (M3) removes the constant offset between `expectedDisplayTime` and our rendering-step time.

## The checks

* **Gate, fresh clone** (`git clone --branch claude/us-element-play`, `ingest/tools.sh` with meson and ninja from pip,
  `client/transport/wasm/build.sh`, `fetch_openjph.sh`, `fetch_xxh3.sh`, PYTHON a venv from `ingest/requirements.txt`),
  `scripts/gate.sh --quick`: at 9015766b7 run 1 stopped at the finger check's `FAIL 50: back to slices, 16 px up moved 48 to 48`,
  `docs/queue/GATE-FLAKES.md` item 5's flake (the check alone passed 3 of 3; the diff does not touch it); run 2 green, 61 steps,
  the element's step included; at 29c6c4aed green, 61 steps. Skipped in each: the dependency audit, the cross-codec arm and Firefox,
  the stacks end to end, the native painter and window (no Mesa, no Xvfb), nginx's check, the decoders' rebuild and the absence
  checks (`--quick`). Logs: `gate-run1-9015766b7.log`, `gate-run2-9015766b7.log`.
* **Byte check** (`bytecheck.py`, `bytecheck.txt`): synthetic sets only (20 frames of 64 x 48, 8- and 10-bit); no real fixture.
* **First picture, tip against fix** (`first-run.sh`, `mkseries.mjs`, `first-tip.jsonl`, `first-fix.jsonl`, `first-summary.txt`):
  one synthetic series, E arm alone, this host; claims nothing about a phone.

## For the owner

The new switch that lets the browser's own video player play an ultrasound clip was checked three ways. First, with the switch
off, nothing you use changes: we coded the same test images with the old and new code and got the same bytes; the only difference
is one extra line in the series' description that only the new path reads. Second, the full test suite passes on a fresh copy.
Third, the race between the two players was checked to measure both the same way. It did not quite: the video player's set-up
started before the stopwatch, while ours started after it. That is fixed now. On this test computer it moved the video player's
first-picture time by about 4 ms (123 to 127 ms), less than one screen refresh, so the earlier test numbers stand. One more thing
to know before the phone run: when you step back to a frame you already saw, the new path redraws it from our own memory rather
than asking the video player again, so those steps look as fast as ours. The phone results should keep those apart. Nothing
needs a decision from you.
