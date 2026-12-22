# loopback-relay

The page in an app, emulated: `loopback-relay` listens for the page's WebSocket on loopback and relays each one onto its
own raw QUIC session to the server. `run.sh` times the product's page over it against the page's own WebTransport
session, both through `lab/scripts/link_impair.py`, in headless Chromium; `summarize.py` gives the verdict.
The protocol, the numbers and their limits: [`docs/native/evidence/relayed-page-cost.md`](../../docs/native/evidence/relayed-page-cost.md).

    lab/loopback-relay/run.sh OUT_DIR [ROUNDS] [RATE_KBIT:ONE_WAY_MS:LOSS_PERCENT ...]
    lab/loopback-relay/summarize.py OUT_DIR/rows.jsonl

Needs what `lab/harness/cellcheck.sh` needs (`README.md` §Quick start); no root.
