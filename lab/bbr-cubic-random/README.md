# bbr-cubic-random

Queue row BBR-CUBIC-RANDOM: option 10 of [`docs/transport/bbr-cost.md`](../../docs/transport/bbr-cost.md), `cubic-classify`
([`lab/cc-classify`](../cc-classify/README.md)) against `bbr` and `cubic-restart`. The rule and the result are there,
§BBR-CUBIC-RANDOM.

```bash
# Step 1, the classifier (lab/loss-class's instrument, cells loss, deep18, j20)
cargo build --release -p series-server --features series-server/telemetry,series-server/lab-classify -p pack-series
(cd lab && cargo build --release -p window-harness)
for r in 0 1 2 3 4 5; do python3 lab/loss-class/run.py --first-round $r --cells loss,deep18,j20 \
  --ccs cubic-restart,cubic-classify --depth 48 --out rows.jsonl; done
python3 lab/bbr-cubic-random/classifier.py rows.jsonl [--mutate truth]
# Step 2, the crate's mutants
lab/bbr-cubic-random/mutants.sh
# Step 3, the arms on ranked streams
R=/scratch A=$(git rev-parse HEAD) bash lab/bbr-cubic-random/build-rig.sh
cd lab/ranked-deep-cause && CLS_BIN=$R/cls/target/release/series-server TREE=$R/client DIR=$R/demo-series \
  FORMS=LOSS,DEEP18,JIT20 CELLS=J1,J3,K,X ARMS=B,R,C RUNS=5 OUT=arms.jsonl NODE_PATH=$(npm root -g) node run.mjs
python3 lab/bbr-cubic-random/arms.py arms.jsonl
```

Rows of 2026-12-11 under `rows/` (gzipped), readings in `*-1211.txt`; `banners-1211.txt` is each arm's controller as its
server printed it.
