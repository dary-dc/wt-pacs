# lab/av1/bytes/view-420 — a DBT view as 4:2:0 with neutral chroma beside 4:0:0

The form a phone's AV1 hardware decoder takes, against today's view, at the view's own settings: bytes, PSNR, SSIM and
e_N ÷ σ of the luma against the source, and the 4:2:0 chroma read back against 512. Results and their limits:
[`../../../../docs/decode/hardware.md`](../../../../docs/decode/hardware.md) §20.4.

```bash
ingest/tools.sh                                         # into ingest/.build: aomenc 3.15.1, dav1d 1.5.4 (pip: meson, scipy, xxhash)
lab/av1/fetch_data.sh dbts_b1
python3 lab/av1/bytes/view-420/view420.py ingest/.build lab/av1/data/dbts_b1 OUT 8 8 1             # Q 8, G 8 and G 1: ~6 min, 4 cores
python3 lab/av1/bytes/view-420/view420.py --mutate ingest/.build lab/av1/data/dbts_b1 OUT-mutate 8 8  # chroma fed off neutral: every frame flagged
```
