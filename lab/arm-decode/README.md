# arm-decode

Exact HTJ2K decoding on Arm: OpenJPH as the app builds it, the same with its WebAssembly kernels over SIMDe, and the
product's WebAssembly in Node. The question, the protocol and the results:
[`docs/decode/evidence/arm-native-simd.md`](../../docs/decode/evidence/arm-native-simd.md).

```bash
ingest/tools.sh                                               # the coders, into ingest/.build
OUT=/tmp/data lab/av1/fetch_data.sh mr_ispy1 us_liver dbt12_ea1141
for s in mr_ispy1 us_liver dbt12_ea1141; do
  lab/av1/.venv/bin/python lab/av1/tools/ingest_coded.py ingest/.build /tmp/data/$s /tmp/frames/$s --codec htj2k
done
CC=clang CXX=clang++ lab/arm-decode/build.sh /tmp/built       # today/bench and simde/bench; BREAK=1 breaks one kernel
python3 -I lab/arm-decode/run.py /tmp/built /tmp/frames /tmp/out   # a1, a2 (the A/A pair), b, c; exit 1 on any inexact frame
python3 -I lab/arm-decode/summary.py /tmp/out
```

`.github/workflows/arm-decode.yml` runs the same on `ubuntu-24.04-arm` and `macos-15` on a push to
`claude/arm-decode-simd` that touches this directory outside `raw/`; its artifacts are copied into `raw/<runner>/`.
