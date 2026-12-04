# Where the pair is checked

**The question:** the page checks that an AV1 view and its exact series are of one source (`checkPair`,
`client/viewer/pair.js`) while the session dials, and holds the first paint for it; the list runs the same check on every
row (`client/viewer/list.js`, `exactOf`). Where should that check sit, and what should it hold?

*2026-12-04, the queue's PAIR-CHECK-PLACE, read on `claude/release-2026-12-03` `328ddf081`. Read in code and in this
repository's documents; nothing timed. Each claim is labelled **read** (in the code or a document named), **theory** or
**not measured**. Fixtures: none; the claims are about code paths.*

## 1 · Why it is in the page

* **read** — It was put where the two metadata files first meet. The page is handed one series; only its metadata names
  the other (`exactSeries`), so the page was the first place both were in hand (`docs/proposals/design-fable.md` §2:
  "The page cannot ask for these earlier: the series' own metadata names the exact series").
* **read** — What it compares grew from red-team findings on the page: frame count, size and depth were the whole source
  check until 2026-11-11 (`docs/reviews/demo-redteam.md` 1), the controller paints an exact frame through the view's
  photometric and rescale, which nothing compared (2), and a pair without a digest for each frame offered a button that
  could only fail (4). `sourceFingerprint`, written by every ingest, closed 1 (`docs/queue/SOURCE-FINGERPRINT.md` on the
  ledger: "Threat: an accidental mispairing, not an adversary").
* **read** — It holds the first paint because it used to hold the dial. DIAL-BEFORE-PAIR (2026-11-24, `9e0c0bedf`) let the
  session dial while the pair is fetched, and kept "a refused pair still shows no picture, as today" by gating the first
  paint on it (`design-fable.md` §2). No later document asks whether the view needs that gate.

## 2 · What each wrong picture is, and what sees it

| the wrong picture | who sees it | the page's check | a check where the pair is stored |
| --- | --- | --- | --- |
| an exact frame of another source, under this name (the exact metadata is another source's) | the reader, as *Lossless* | refuses: `sourceFingerprint` | refuses it, never filed |
| an exact frame read through another series' photometric, rescale or per-frame rescale | the reader, as *Lossless* | refuses: `READ_AS` | refuses it |
| a view whose metadata names an exact series of another source | the reader, as the AV1 view of that study in the list | refuses; the list gives it its own row | refuses it |
| exact bytes that are not the frames their metadata describes | nobody: each frame's XXH3 fails, *Lossless check failed* | the per-frame digest, not `checkPair` | — |
| **a view under the wrong name**: `<id>.sbnd` is another series' bundle, `<id>.metadata.json` the right file | the reader, as this study's AV1 view | **does not see it**: both metadata files agree | **does not see it** if it compares metadata only |

**read** — The last row is the case neither check alone sees: both compare metadata files, and a view carries no frame
digests (`docs/client/evidence/integrity-model.md` §1), so nothing ties the coded frames served under an id to the
metadata served beside it. The wire has the hook (`?digest=`, `docs/WIRE.md` §Naming the series) but a v1 bundle carries
no digest, so a session naming one is refused, and the page sends none. **What does see it:** every bundle carries its
own metadata (`pack-series` writes the file it is given into the bundle, `common/series-bundle`), so where the bundle
and its metadata file are both in hand, the bundle's `sourceFingerprint`, `codec`, `lossy` and `exactSeries` can be
compared with the file's. Not the whole file: a level series' bundle carries twice its page's `frameCount`
(`scripts/level-series.mjs`).

**read** — The view alone claims nothing: it is labelled *AV1 view*, never *Lossless*, and painted through its own
metadata, so the view of a refused pair is still a right picture of its own series. Holding its paint protects no claim;
the *Lossless* button is what a mismatched pair would make false.

## 3 · The four places

| | wrong pictures let through | the first picture | goes out of the code |
| --- | --- | --- | --- |
| **(a) where the pair is stored** | a pair that reaches a host by another path: copied by hand into a served folder, named by `dev-server.py --exact-metadata`, older series | nothing waits | the page's check could go, but then those paths are unchecked |
| **(b) in the page, holding the *Lossless* button** | a view under the wrong name | nothing waits | the paint gate: `paintAfter` in the controller, `paired()` in the view and its worker, two controller tests |
| **(c) both** | none of §2's rows that a store sees; the hand-copied pair is still refused in the page | nothing waits | as (b) |
| **(d) as today** | as (b), and the view is blank until the check | waits when the pair is the last thing it waits for | nothing |

**theory** — Is the paint ever the last to wait for the pair? The pair is two fetches on the static host's connection,
started as soon as the series' metadata is in (one round trip, two if the browser opens a connection for them); the
first frame needs the dial (QUIC's handshake and the session's CONNECT, two round trips), an ask and its frame (one more,
and its bytes), then a decode. So on a clean link the pair is done two round trips before the first frame can be. It is
last only when the static host is slower than the series' server by that much: a lost TCP segment on the fetch (the
first retransmission waits a full retransmission timeout), or the fetches queued behind the page's preloads on an
HTTP/1.1 host's six connections.

**not measured** — The page stamps `boot.pair`, but `lab/viewer/start-summary.mjs` reads a fixed list of stamps that does
not hold it, and no run since 2026-11-24 has read it beside the first frame's. So how often (d) costs the first picture
is not known; (b) and (c) remove the cost whatever it is.

**read** — Where pairs are stored here: `ingest/coded-frames/ingest.py`'s `pair_metadata` and `ingest/from-parser` write a
view and its exact series from one source in one run (`pair_contract_test.py` holds that `checkPair` accepts what they
write); `scripts/demo-series.sh` ingests each series of a set in its own run into the folder a host serves
(`<id>.sbnd`, `<id>.metadata.json`); the receiver (`ingest/receiver`) stores bundles by DICOM UID, one package at a
time, and never reads `exactSeries`, so it files no pair: a view and its exact series reach it as two packages, and
nothing there has both in hand. The deploy's server image has no Node and no Python (`deploy/Containerfile`'s `server`
stage), so `pair.js` cannot run there.

## 4 · Verdict

**Recommended: (c), the owner's pair** (2026-12-03 22:45): a pair is refused where it is stored, and the page checks it
again before the *Lossless* button, not before the first picture. Its scope: the store's check runs where Node runs,
`scripts/demo-series.sh` (`scripts/pair-check.mjs`, the page's own `checkPair`, so one implementation), and adds the
bundle-against-metadata comparison that sees a view under the wrong name; the page's check stays for every path that
check does not cover. Nothing in §2 or §3 argues against it.

**What would refute it:** a wrong picture the view alone can show because its pair is unchecked, that is a field the
view is painted through that comes from the exact series' metadata (none today: `Controller` reads the exact frame
through the view's metadata, not the other way); or a host whose series are stored by a path that runs neither the
store's check nor the page's.

**Not covered:** a bundle swapped after it was stored (no check runs at serving time; `?digest=` with a v2 bundle is
the wire's answer), and a pair served by `scripts/demo-pair.sh` or `dev-server.py` flags, which the page alone checks.

## 5 · Built and checked (2026-12-04)

* **The store** — `scripts/pair-check.mjs DIR` runs the page's own `pairOf` and `checkPair` on every view of DIR and
  compares each bundle's `sourceFingerprint`, `codec`, `lossy` and `exactSeries` with its metadata file;
  `scripts/demo-series.sh` leaves out what it refuses, by name, and a view whose exact series went with it.
  `scripts/pair-check.test.mjs` (in the gate) holds each refusal; 13 mutants, each killed (*corrected 2026-12-04*: this read
  "11 mutants, each killed", but `NAMING` without `codec`, and without `exactSeries`, passed, as no case differed in that
  field alone; a case each now kills both).
* **The page** — the paint gate is gone (`Controller`'s `paintAfter`, the view's `paired()`); a refused pair is said on
  the status line, the view kept, no lossless button. `controller.test.mjs` holds that an optimal-quality frame is painted
  on arrival (killed by a 50 ms gate put back). `demo-check.mjs`'s held pair now claims a frame painted while the exact
  metadata is held, the button offered only after it, and a refused pair painted, its slider shown, no button.
* **Two faults the gate's removal left, fixed (2026-12-04)** — the pair's rejection was first handled after the dial, so a
  refusal that settled while the session dialled was an uncaught error in the console (the screen was right); it is now
  handled where the pair is fetched as well. And the phone's bar took its paired shape (`body.paired`, which keeps the
  *lossless* button's place) inside the removed gate, before the first paint; it is now set as the page starts, from the
  series' own metadata, whatever the check later says, so a check that settles after the first picture moves nothing.
  `demo-check.mjs` claims both: the place kept while the pair is held, and a pair refused at once leaves nothing uncaught.
* **measured, one run each** — `demo-check.mjs` on a synthetic pair (16 frames, 128×128, 8-bit grey, made from a
  pattern, not a patient series; its exact series, level series and Q 8 G 8 view through `lab/av1/tools/ingest_coded.py`
  as `demo-series.sh` makes them), headless Chromium, SwiftShader, loopback, 4-core cloud host, on `claude/pair-check-place`
  after the release's tip was merged in: every held-pair claim passes; with the early handler removed, the refused-at-once
  pass fails on `uncaught ["refused: exact series \"synth\" has 17 frames, not 16"]`; with the start's `paired` removed,
  the held pass fails on the place. Both passes fail the console rule on one 404, as below, not this change's. The
  `--phones` check of `check.mjs` passes on the merged tree (the gate's three-frame series, unpaired). Raw rows:
  `claude/work-ledger:docs/queue/PAIR-CHECK-PLACE-FIX/`.
* **measured, one run** — `demo-check.mjs` on `usb_cine` (64 breast ultrasound frames, 512×512, 8-bit; its Q 8 G 8 view
  from `demo-series.sh`), headless Chromium, SwiftShader, loopback, 4-core cloud host: both held-pair claims pass; the
  same check against the release's tip fails both (the gate there), and the old check passes there. Both trees fail the
  check's console rule on one 404 in each pass, the same on the release's tip, so not this change's. Nothing timed:
  how much sooner a first picture comes is not measured (§3). Raw rows: `claude/work-ledger:docs/queue/PAIR-CHECK-PLACE/`.
