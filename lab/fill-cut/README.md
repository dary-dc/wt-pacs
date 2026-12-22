# fill-cut

What a cut costs the frame in flight, and what a resume by offset would save of it. The protocol, the rows and
the verdict are [`docs/transport/evidence/fill-cut-cost.md`](../../docs/transport/evidence/fill-cut-cost.md).

```bash
lab/fill-cut/cells.sh rows.jsonl ROUNDS SEED [10M-40,10M-80,50M-40,50M-80]
python3 lab/fill-cut/summary.py rows.jsonl
```

`cells.sh` packs a four-frame series of random bytes (frame 0 the warm frame, then 30 000, 262 144 and
1 000 000 B), starts the server and the static host, and runs [`plan.py`](plan.py)'s tries through
[`run.mjs`](run.mjs): one `link_impair.py` relay and one fresh browser context per try, each row appended to
`rows.jsonl` as it lands, so a rerun with the same seed resumes. `client/dev-transport.json` is put back after.

The page's worker is [`worker.js`](worker.js): [`count.js`](count.js), then the product's downloader unchanged.
`count.js` posts each `WebTransport` dial and each read of an incoming unidirectional stream, with the dial it
belongs to and the time; the page ([`page.js`](page.js)) asks the warm frame, then the measured one, and calls
the relay's `cut` once the measured frame's reads pass the try's fraction of its wire bytes.

Chromium is launched with `--no-proxy-server`: a container's `HTTPS_PROXY` otherwise fails every dial with
"Opening handshake failed."
