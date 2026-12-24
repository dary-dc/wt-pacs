# ingest/coded-frames — a series as coded frames, written and checked

The format of
[`docs/av1/payload-format.md`](../../docs/av1/payload-format.md), built end to end. `ingest.py` is the encode-and-check
core of HTJ2K and the lossy AV1 view: the product's DICOM ingest ([`../from-dicom`](../from-dicom/from_dicom.py), [`docs/FIXTURES.md`](../../docs/FIXTURES.md)
§From DICOM) codes through it, and the lab's command (`lab/av1/tools/ingest_coded.py`) takes a set as the lab fetches it. The lab imports the core
from here (`lab/av1/size.py` takes `exact` and `ivf_units`) and keeps no copy. Lossless AV1 is the lab's alone:
`lab/av1/tools/lossless.py` codes it through this core's tools and decoders, and the product refuses it by name. The client's half is
`client/decode/av1*.js` ([`client/README.md`](../../client/README.md)).

```bash
ingest/tools.sh                                                         # aomenc 3.15.1, dav1d 1.5.4, OpenJPH 0.31.0, the check's in-process decoders (decode.cpp)
client/decode/wasm/build/build.sh                                       # the decoder builds check.mjs loads
P=.venv/bin/python                                                      # numpy, xxhash: ingest/requirements.txt
$P lab/av1/tools/ingest_coded.py ingest/.build lab/av1/data/rf_fluoro OUT --representation optimized --preset good:6
target/release/pack-series --metadata OUT/metadata.json --frames OUT --output rf_fluoro.sbnd
node ingest/coded-frames/check.mjs OUT                                  # every payload through the client's reader
$P lab/av1/tools/make_golden.py ingest/.build                           # the client's golden payloads and probes
$P lab/av1/tools/make_golden.py ingest/.build --depth-cut               # the depth cut's WebCodecs fixture alone
$P lab/av1/tools/merge_test.py                                          # lossless AV1's split and its merge, every value: a gate step
$P ingest/coded-frames/lossless_refused_test.py                         # the product's ingest refuses lossless AV1 by name: the same step
$P lab/av1/tools/ingest_coded.py ingest/.build SET OUT --lossy 8 16 --exact-series NAME   # optimal quality, paired; D > 10 its depth cut
$P ingest/coded-frames/lossy_test.py ingest/.build                      # optimal quality's claims: the gate's step
$P ingest/coded-frames/pair_contract_test.py ingest/.build              # the product ingest's half of the pair, its known gaps named: the gate's step
scripts/demo-series.sh [OUT]                                            # three tomosynthesis series, exact and 18 optimal each, two 12-bit ones' cut at G 1 and 16
```

`BUILD` (`ingest/.build` above, `lab/.av1-build` where `lab/av1/tools/tools.sh` built it) holds the coders and
`payload/libdecode.so`; aomenc is asked for only when coding AV1.

**The lab's command** reads a set as `lab/av1/fetch_data.py` writes it and writes lossless `NNN.av1` payloads
(`lossless.py`), or with `--codec htj2k` the served `NNN.htj2k` codestreams (`ingest.py`) (OpenJPH, reversible, 5 decompositions, 64² blocks,
RPCL — [`docs/decode/README.md`](../../docs/decode/README.md) §Encoder settings; a signed series coded shifted and its SIZ marked signed), `NNN.sha256` (the source's checksums,
copied) and `metadata.json` (`"codec": "av1"` and the representation for AV1, and every frame's
`digests` from `frame_digest`, [`docs/FIXTURES.md`](../../docs/FIXTURES.md) §Frame digests). It writes nothing at all
unless every frame decodes back in-process (`decode.cpp`: dav1d and OpenJPH, no subprocess, no file):
each AV1 stream unit alone, at the depth it was coded at, merged as the client merges, and each HTJ2K
codestream as written, at its depth and signedness, by XXH3-64 against the samples as read (SHA-256 against the
checksum written when the source was fetched until the Rust ingest's phase 1, queue row INGESTRS1, 2026-10-12). Each frame is offset once. Refused before coding: RGB over 8 bits, grey over 14
bits after the offset unless `--split K` names the low bits coded apart (k ≤ 8, up to 16 bits, a top of
at most 12). Without it, optimized takes k by depth (`optimized_split`: 0 up to 9 bits, 3 at
13, 2 otherwise) and plain k = max(0, b − 12). `--preset` is `cpu0`, `good:N` or `allintra:N` (`lab/av1/bytes/README.md` §ENC names the fastest
within 2 % of cpu0's bytes per content); frames are coded in `--jobs` processes, each frame's
stream in an encoder run of its own, so the bytes do not depend on the worker count ([`lab/av1/exact/coded-frame`](../../lab/av1/exact/coded-frame/README.md) §One pipeline). RGB streams carry BT.709 primaries, the sRGB transfer and the identity matrix — AV1's RGB
signal; with the identity matrix alone Chromium's WebCodecs reports a BT.709 matrix, the 4:4:4
probes fail and every colour payload goes to dav1d-WASM.

**Optimal quality** (`--lossy Q G`, `ingest.py`'s `lossy`): lossy AV1 at cq-level Q, G frames a group, at the
source's depth, every frame decoded in-process from its group's keyframe; `metadata.json` carries `lossy` and
`exactSeries`, no `digests` ([`docs/av1/payload-format.md`](../../docs/av1/payload-format.md) §Optimal quality);
every series carries its source's `sourceFingerprint` (§Source fingerprint);
an unsigned D > 10 series is always coded as its 10-bit codes (§Depth cut), a signed one over 10 bits refused.
`decode.cpp`'s `av1_decode` shows the last picture of the units it is given, one unit or a group's first few.

**`pack-series`** takes `NNN.av1` when the metadata says `"codec": "av1"` and `NNN.htj2k` otherwise.

**`lab/av1/tools/make_golden.py`** writes eight synthetic 64×48 sources — 8, 9, 10, 12 and 14-bit grey, 11 and
13-bit signed, 8-bit RGB — with their checksums, and codes each as lossless AV1 in both representations
into `client/contract/av1/payloads/` (the client decodes the grey of 8 and 10 bits and refuses the rest by name);
and a 16×16 grey unit of 8 and of 10 bits into `client/decode/av1-probe.js`, with the FNV-1a of its samples,
checked against native dav1d before it is written.

What was measured on it — every payload exact on real series, the check's mutations, one pipeline for both
codecs — is [`lab/av1/exact/coded-frame`](../../lab/av1/exact/coded-frame/README.md).
