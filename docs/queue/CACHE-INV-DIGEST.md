state: done
started: 2026-12-02 21:26 UTC
heartbeat: 2026-12-02 21:29 UTC
by: 3WgBmRRJ
outputs: findings in this file (`claude/work-ledger`); `docs/lines/client.md` §Open 4 on this branch; no code, no PR
## Resume
Done. Read at `claude/eval-release` `d5def12b7` (code, `cache-plan.md` §11, `integrity-model.md`,
`where-a-frame-can-be-corrupted.md`) and `claude/reviews-2026-11-28:docs/decisions/frame-integrity.md` §2 item 5, §3.4.
One cell run (hash speed, below). Nothing left.

## Result

1. **Today's keep rule** (decode did not fail; the client's own XXH3 beside the stored bytes) guards the copy at rest
   on the device only: it certifies the bytes as they arrived.
2. **The ingest's coded-bytes digest** (`frame-integrity` item 5) guards everything from the ingest's write to the
   keep: the server's store, a flip while served, our receive code; and it names a re-ingested view.
3. **Why it matters now (theory)**: a frame damaged on arrival used to be wrong once; a cache that never fetches a
   kept frame again keeps it wrong on that device for good. "Decode did not fail" is not shown to catch it (no AV1
   fault cell); under `?window=v0` (off) frames are kept before any decode.
4. **Cost**: ingest one hash a frame; ~19 B of JSON a frame, ~1 KB for `dbts_b1` (**derived**); on the client no extra
   hash at keep, 0.042 ms a 0.46 MB frame if hashed before decode (**measured**, x86 Node, §3).
5. **Recommendation**: This release keeps today's rule (no format change three days out, rate unknown); later the
   ingest writes coded digests for every series, the client compares them where `cache.js` already hashes, the
   trailer goes, the identity takes the list. Hashing before decode and a re-ask stay the owner's call.

## Findings

### 1 · What each guards, step by step

The steps are `integrity-model.md` §2's (on `claude/eval-release`). *Keep rule* is today's: decode did not fail,
the stored bytes' XXH3 written by the client. *Ingest digest* is `frame-integrity` item 5, compared at keep and on
read. Each "yes" means a kept view frame with that fault is not used; **theory** throughout, nothing faulted on purpose.

| # | step, fault | keep rule | ingest digest |
| ---: | --- | --- | --- |
| 3 | ingest: the encoder codes a wrong frame | no | no: it hashes the wrong bytes (the reconstruction digest, PR 368, is the check that sees it) |
| 4 | server's store: bytes change at rest | only if the decode fails | **yes** |
| 6 | server: a flip while read or framed | only if the decode fails | **yes** |
| 7 | wire | excluded by QUIC's AEAD (RFC 9001 §5.3, §5.5, quoted in `where-a-frame-can-be-corrupted.md` Q1) | excluded |
| 8 | receive: bytes shifted, cut short, filed under another index | only if the decode fails; a whole frame under another index decodes | **yes**: the digest is per index |
| 8a | the client's copy (`rec.bytes.slice()` at dispatch) held until the write | no | **yes** |
| 9 | the decoder returns wrong samples on right bytes | not kept wrong: the bytes are right; the picture was wrong once | the same |
| 4' | the device's store: a kept file changes at rest or is torn | **yes** | **yes** |
| — | a view re-ingested with the same metadata | **no** (`cache-plan.md` §11.6 item 5's stated limit) | **yes**, once the digests enter the identity |

Sources for the rates, quoted in `integrity-model.md` §3 and §10: row 4, "0.86 % of nearline and 0.065 % of
enterprise disks developed a checksum mismatch in 41 months" (FAST'08); row 6, "a few mercurial cores per several
thousand machines"; rows 8 and 8a, **unknown**, a defect of our own code, which this release's downloader changes
(PRs 468, 471, 472, 473) touch. Faults cluster: "within the same disk are not independent events and they show high
spatial and temporal locality" (FAST'08, abstract), so a store that damages one frame tends to damage more.

### 2 · What the cache changes (theory)

The view is shown unchecked when it arrives (the owner's word of 2026-11-23, `frame-integrity` §1), so an
arrival fault is seen once either way. Today that is where it ends: the frame is fetched again on the next visit.
The cache's rule N1 (`cache-plan.md` §11.3, "never asked of the wire again while the tab lives, nor across tabs and
visits while the store holds it") and its no-eviction answer (§11.11 question 5) make the damaged bytes the frame,
on that device, with nothing in the product that would ever replace them. The keep rule's "decode did not fail" is
the only filter, and how often a damaged AV1 frame fails its decode is **not measured** here (`integrity-model.md` §3
row 10's measured cells are a hang and OpenJPH's truncation, no AV1 frame). Under `?window=v0` the keep part
writes frames before any decode (`downloader.js` `keepAhead`); only a kept keyframe that later fails is dropped
(`uncached`).

### 3 · Cost

| where | what | number | label |
| --- | --- | --- | --- |
| ingest | one XXH3-64 over each coded frame | `dbts_b1-q8-g8`'s view is 23 208 296 B (`cache-plan.md` §11.2): under 0.1 s at 1 GB/s or more, beside an AV1 encode not timed here | **derived** |
| bytes | 16 hex digits and JSON punctuation a frame in `metadata.json` | ~19 B a frame, ~1 KB for 50 frames, fetched once a series | **derived** |
| client, compared at keep | the hash `cache.js` `store` already takes for its trailer | none extra; the trailer's 8 B a file could go | **derived** from the code |
| client, before every decode | one hash a 0.46 MB view frame | 0.042 ms (median of 5 runs of 2 000; min 0.040, max 0.046; 11 GB/s); a 17 MB buffer 1.92 ms (8.9 GB/s) | **measured**, below |
| client, on a phone | the same | not measured; against a 133–135 ms software decode a frame on the round's phone (`cache-plan.md` §11.2, **measured** there), even a 10× slower hash is under 0.5 % | **theory** |

The cell: the product's `client/decode/wasm/built/xxh3/xxh3.wasm` (SIMD128, `vector` 4) through
`client/decode/xxh3.js`'s 16 KiB chunking, instantiated directly in Node 22.23.5; one 2.1 GHz Xeon core of a 4-vCPU
cloud container; synthetic bytes, warm in cache, 20 warm-up hashes. Fixture limits: no frame of a real series, no
browser, no phone, no cold read from OPFS.

### 4 · Recommendation, and what would change it

* **This release**: today's rule stands (`cache-plan.md` §11.11 question 3, the owner's "use the recs for now"). The
  ingest digest is a change to the stored format and to every fixture's `metadata.json` (structural, CLAUDE.md:
  propose first), and it guards a fault whose rate is unknown; three days before a demo on fixtures we wrote, that
  trade is not worth it.
* **Later** (the row this investigation was for): one design row, then one build. The ingest (and a one-off
  script over existing bundles: the coded files are already on disk, no re-encode) writes `codedDigests` for
  every series, view and exact; the client compares at keep, where `cache.js` already hashes, and on read against
  the metadata, so the trailer goes; the identity takes the digest list. For an exact series it adds location only
  (its sample digest already proves the kept bytes); for the view it is the only upstream guard a hardware decode
  can have (`frame-integrity` §3.4).
* **Not recommended now**: hashing before every decode (cheap, 0.042 ms, but it is the fault bench's cell 2's call);
  one re-ask on a mismatch (widens amendment 22 by one case, `frame-integrity` §7).
* **Would change it**: an AV1 fault cell showing damaged frames fail their decode nearly always (then the keep rule
  already filters most of it); a safety report counting arrival faults on real devices; the reconstruction digest
  (PR 368) adopted for software decodes, which sees row 3 and row 9 but not a hardware decode.

Fixtures and limits: one cell above; everything else read in code (`claude/eval-release` `d5def12b7`) and in the
repository's own pages, whose sources are quoted there, not fetched again. No fault was injected; no AV1 decoder was
fed damaged bytes; no phone, no browser, no Firefox or WebKit. The largest fixture, `dbts_b1` (107 MB exact, 50
frames of 2560×3328), sets the byte figures; a multi-gigabyte series scales them linearly (**derived**).

### 5 · For the owner, in plain words

The cache keeps each picture's compressed bytes so a frame is never downloaded twice. Today, when it keeps a frame
of the fast AV1 view, it writes a fingerprint of those bytes next to them, so if the phone's storage later damages
the file, the cache notices and downloads it again. What that fingerprint cannot know is whether the bytes were
right when they arrived. Before the cache, a frame that arrived damaged (rare: a bad disk on the server, a glitch
while it was sent out, or a bug in our own receiving code) was simply fetched fresh next time. With a cache that never
re-downloads, that damaged frame would stay on that device for good. The fix is cheap: the server-side ingest
already reads every compressed frame once, so it can write each frame's fingerprint into the series' description
(about 19 bytes a frame, 1 KB for our largest test series); the phone compares against it with the hash it already
computes, at no extra cost. It catches damage anywhere between our ingest and the phone's storage; it cannot catch a
decoder drawing right bytes wrongly, which only a check of the decoded picture can. Recommendation: not for this release,
since it changes the stored format three days out for a rare fault; first thing after it, for every series.
