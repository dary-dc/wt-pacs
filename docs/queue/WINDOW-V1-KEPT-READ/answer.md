# WINDOW-V1-KEPT-READ: why a frame read back from the cache was no faster than one asked of the link

*2026-12-03, queue 2026-11-30's row of the same name. The question, from `ask-model.md` §12.14 on
`claude/eval-release` (quoted): "Here the frame jumped to is read from the cache by V and asked of the wire by P, and
the cache's way is the slower by ~150–200 ms on LTE (measured, not diagnosed: OPFS read, the decode's start, or the
order)." Code read at `claude/eval-release` `8233112a7`; nothing in the product changed. Labels: **measured** (rows
here), **derived** (arithmetic on measured rows or code constants), **theory**.*

## 1 · The answer

There are two answers, one for each series.

* **`dbts_c1-q8-g8-cut`: the read is fast; the decode order is the cost** (measured). The jumped group's keyframe is in hand
  9 ms after the want (OPFS open ~4 ms, bytes ~3 ms, XXH3 0.06 ms), against 57 ms for P's wire. But the cache hands over
  the whole window at once: all 21 wanted frames are read within 12 ms. Then `pump` gives the three decoders three
  groups together: the jumped group 64–68 on one decoder, and groups 56 and 48 on the other two. On one 4-vCPU host,
  each frame of the jumped group then takes 103 ms to decode instead of P's 51. P gets the CPU to itself because the
  link paces its arrivals: the next group starts arriving only after ~200 ms. The jump takes 376 ms in V against 254
  ms in P (×1.48). Holding the cache in memory (M, no OPFS) changes little (336 ms, ×1.32). Decoding the jumped
  group alone first (H, a lab lever) gives **170 ms, ×0.67 of P**.
* **`dbts_b1-q8-g8`: the frame was never read from the cache** (measured). One second before the jump, the cache held
  frames 0–39 and nothing past them, in V and in M alike (`rows-b1-held-1203.jsonl`). The keep part stops at
  `KEEP_MS × goodput ÷ frame bytes` frames past the decode part. Its goodput is measured on arrivals that the
  decoders' ring paces, so it reads about 11 Mbit/s on a 50 Mbit/s link (derived), which is about 30 frames.
  Frames 48 and 49 were therefore asked of the wire in V too: 0 of 9 visits read them from the cache (M 1 of 9). §12.14's ×1.06 for
  `dbts_b1` compared two wire paths, not a cache read against a wire read. That is measured here, and §12.14's packet
  count already pointed to it.
* **LOSS's ×1.41 on `dbts_b1`** (derived from §12.14's own rows, not re-run): V had 11 567 packets at that cell
  against 16 275 for the whole series, so the keep part was still sending at 15 s. The jump waited behind it, as J1
  did: WINDOW-V1-COMMIT's mechanism, not the cache's.

## 2 · The path, from the code

The same steps in each arm (`claude/eval-release` `8233112a7`):

1. The slider → the view worker's controller → `store.want(order, decodeFirst)` → the downloader's `setWant`
   (`client/transport/downloader.js:308`). Measured: the want reaches the downloader 0.7–1.0 ms after the input in
   every arm.
2. `serveWant` (`:358`) first reads every wanted frame the cache holds: "`for (const i of order) fromCache(i, place++
   < cfg.askDepth ? "ask" : "fill");`". So **the whole window is read at once**. The first `askDepth` = 4 frames get
   ask priority and the rest fill priority. In a group of 8, the jumped frame 68 is the fifth frame of `order`
   (64, 65, 66, 67, 68): it rides at fill priority behind its own keyframe.
3. `read` (`:294`) → `cache.read` (`client/transport/cache.js`): `getFileHandle` → `getFile` → `arrayBuffer` → XXH3
   over the bytes → `inHand` → the ask or fill queue → `pump`.
4. `pump` (`:155`) → `decoderFor` (`:141`): "A keyframe to the least busy free decoder; any other frame only to the
   one that took the frame before it", up to `perDecoder` = 2 each, with `decoders` = min(3, cores) (`:26`). With
   every frame ready, the three decoders take three keyframes in the same millisecond. The jumped group's chain
   then runs on one decoder while the other two compete for the same cores.
5. The decoder worker → the view worker's store → paint → `shown`.

In P, steps 2 and 3 are wire asks or a run (`ask`, `arrived`). The frames arrive one at a time, 11–17 ms apart for
`dbts_c1`, and the next group's frames only after the jumped group's.

## 3 · The stages, measured

*Rows `rows-c1-lte-1203.jsonl` and `rows-b1-lte-1203.jsonl` by `kept-read.mjs`; summaries by `stages.py`. Each stage
is the median ms from the slider's input. Arms are interleaved in `lab/order.mjs`'s Williams order, 9 rounds, a fresh
headless Chromium a visit, on LTE as §12.14 (19 ms one way, 50 Mbit/s, 0.1 % loss, no blackout, `link_impair.py` on
its own core). All arms run one tree, `claude/eval-release` `8233112a7` with `stamps.patch`:*

* **P**: the default.
* **AA**: P again, the noise arm.
* **V**: `?window=v0`.
* **M**: V with OPFS refused, so the cache is in memory.
* **H**: V with `?headfirst=1`, where the want's first group is dispatched alone until it has decoded.

`dbts_c1-q8-g8-cut` (69 frames, 976 × 2513, 6.24 MB; jump 68 at 15 s; group 64–68):

| arm | n | jump | ×P [95 %] | keyframe in hand | its decode starts | 68 decoded | paint | ms a chain frame | rival decoder-ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P | 9 | 254 | — | 57 (wire) | 57 | 241 | 6 | 51 | 30 |
| AA | 9 | 225 | ×0.89 [0.81–1.09] | 55 | 55 | 221 | 6 | 46 | 0 |
| V | 8 | 376 | **×1.48 [1.33–1.81]** | 8 (OPFS) | 9 | 359 | 15 | 103 | 1 104 |
| M | 9 | 336 | ×1.32 [1.25–1.65] | 2 (memory) | 3 | 325 | 12 | 99 | 1 017 |
| H | 9 | 170 | **×0.67 [0.64–0.80]** | 9 (OPFS) | 10 | 160 | 10 | 41 | 0 |

The OPFS read of the keyframe (V, 9 visits) took ~4 ms to open, ~3 ms for the bytes and 0.06 ms for XXH3. All 21
reads were done by 12 ms. "Rival decoder-ms" sums the other groups' decode time that overlapped the jumped chain.
The time until the whole 21-frame window was decoded: P 710, V 516, M 512, H 582 ms. So H costs the rest of the
window ~66 ms against V and still finishes before P.

`dbts_b1-q8-g8` (50 frames, 23.2 MB; jump 49 at 15 s; group 48–49): P 496, AA 511 (×1.03 [0.96–1.14]), V 523 (×1.06
[1.00–1.10]), M 510 (×1.03), H 485 (×0.98 [0.93–1.02]). Every arm waits ~155–200 ms for the keyframe off the wire,
because the cache did not hold it (§1). Within that, H's chain runs with no rivals: 125 ms a frame against P's 161.
That is a tie on the jump.

The noise rule: the tolerance is the larger of 30 ms, 5 % and |AA − 1|. AA is ×0.89 on `dbts_c1`, so ±11 %. V's ×1.48
and H's ×0.67 are both outside it, and both intervals clear of 1. On `dbts_b1` everything is within ±5 % or 30 ms: a tie.

## 4 · What it changes in the design (`ask-model.md` §12, for WINDOW-V1-DESIGN)

1. **A held window needs a decode order, not just a read order.** Without one, the cache's speed turns into CPU
   contention. The lever measured here: dispatch the reader's group alone, then the rest (H: −84 ms against P, −206
   ms against V on `dbts_c1`, measured). A softer form, one decoder held back from fill keyframes while an ask chain
   is owed, was not measured. Either is a product change with its own timed row: the fill after a jump, the cine and
   the first picture (H took ~66 ms longer than V to decode the window).
2. **The keep part's G·T bound undercounts.** G is a run's goodput measured on arrivals paced by the decoders' ring
   (§12.13 named the risk), so on `dbts_b1` over LTE it reads ~11 Mbit/s (derived) and the keep part holds ~30 frames
   (10 s × G), not the series. Any v1 claim about "the series held" must first check the cache's holdings, as
   `rows-b1-held-1203.jsonl` does. Measuring G on the wire's own bytes, or bounding by bytes held rather than seconds
   of G, is the fix to weigh.
3. **With groups of one frame** (WINDOW-V1-GROUPS' recommendation for DBT views), the chain is one decode, but the
   rivalry stays. A window read back at once still puts three decoders on three frames, so the jumped frame's decode is
   about twice as slow (derived from the per-frame ratio above, not measured at G 1).
4. §12.14's sentence "reading a frame back from the cache was no faster than asking the link for it, on both series"
   holds for `dbts_c1` only. For `dbts_b1` it measured no cache read. It should be corrected in place where §12
   is next edited (WINDOW-V1-DESIGN).

## 5 · What would refute it

* H not faster than P on `dbts_c1` on another host, or on a phone. This host is CPU-bound: 3 decoders on 3 cores
  beside the page, SwiftShader and software decode. A device with spare cores, or hardware decode, would shrink the
  rivalry. The prediction is that the gain scales with decode time ÷ (cores free for decoders).
* A run where the cache holds the jumped group on `dbts_b1` (for example T raised, or a jump at a later time) that still shows
  V no faster than P.
* Decoders that do not slow each other: per-frame decode time with three groups at once equal to one group alone.

## 6 · Fixtures and limits

`dbts_c1-q8-g8-cut` and `dbts_b1-q8-g8` (the q8 g8 AV1 views, ingested here by `scripts/demo-series.sh`'s steps:
6 239 698 and 23 208 296 B, as §12.14's) with their exact series (70.7 and 107.4 MB) on the exact plane. J2 only, LTE
only, 9 rounds. One 4-vCPU cloud container, headless Chromium, SwiftShader, software dav1d, browser and servers on
cores 0–2, the relay on core 3. No phone, no Firefox, no real link, no ultrasound, no CLEAN or LOSS re-run. The 9-round
rows were taken before the cache's own write and drop stamps were added. The held-frames diagnostic
(`rows-b1-held-1203.jsonl`, 2 rounds of V and M) runs the final `stamps.patch`. The stamps add an array push a stage
in every arm alike. H is a lab lever, not a design: it ignores a generation change and was tested on this cell only.

## 7 · For the owner, in plain words

The question was why a slice read back from the phone's own storage did not appear faster than one fetched over the
network. On the smaller study the storage is fast: the slice is in hand in under a hundredth of a second, much sooner
than over the network. But storage hands over every nearby slice at once, so the viewer starts decoding three groups
of slices together, and the slice you asked for decodes at half speed because it shares the processor. Over the
network the slices trickle in, so the one you asked for decodes alone. Decoding your group first and the rest after
makes the jump about a third faster than today's viewer (170 against 254 ms on this machine). On the larger study,
the storage never had the slice: the download-ahead stops after about 30 slices, because its speed estimate is taken
while the decoders, not the network, set the pace. Both behaviours are fixable, and both are design inputs for the next
version of the window. Nothing in the product changed.
