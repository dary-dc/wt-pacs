# Features probe

One page that uses each of the viewer's needs left **not known** by
[`docs/app/evidence/features-by-route.md`](../../../docs/app/evidence/features-by-route.md) §6 and reports a row; the
protocol and what each cell is expected to show are in
[`features-by-route/probe.md`](../../../docs/app/evidence/features-by-route/probe.md). Behaviour only.

| file | what |
| --- | --- |
| `features.html`, `features.js`, `features-worker.js` | the page; `?route=&round=&token=&phase=write\|read&report=<server>&wt=<url>&hash=<base64>[&cases=a,b]` |
| `page.sh DIR` | the page's files, with the client's AV1 modules the worker imports |
| `certs.sh DIR` | a throwaway CA and a P-256 leaf of 10 days, its SHA-256 for `serverCertificateHashes` |
| `serve.py` | the page over https (`/iso/`, `/coop/` isolated), `POST /row`, `POST /beacon/<t>`, `GET /seen/<t>` |
| `wt_server.py` | WebTransport (aioquic 1.2.0): a u64 N asked on a stream, N bytes of i mod 251 back; `--max-sessions` adds wtransport's SETTINGS_WEBTRANSPORT_MAX_SESSIONS |
| `ios-webtransport.sh RUNTIME` | the page's WebTransport against both aioquic servers and `series-server` (the product's client), I-app, I-net, Safari (probe.md §Protocol 2) |
| `ios-paint-steps.sh RUNTIME`, `paint-steps.js` | the product's viewer (beats applied) in WKWebView, I-app and I-net, and the simulator's Safari, the page running `held_asks.py`'s `500ms` and `after-restore` itself (probe.md §Protocol 4) |
| `ios-common.sh` | sourced by the two iOS drivers: the app's build, a simulator, one load and its row |
| `android.sh`, `ios.sh`, `desktop.sh` | each route's load and relaunch, three rounds, on an emulator, simulators, the runner's Chrome |
| `image-webview.sh TAG FILE AAPT`, `super_partitions.py` | the WebView an Android SDK x86_64 system image ships, read from its `system.img` without booting (`probe/old-webview/`) |
| `verdict.py` | a line per route and cell, and whether the rounds agree |

The same page is the phone sitting's app cell: open `features.html` from the app shell probe (Android: its URL field;
iOS: `--url`) with `report` set to a reachable `serve.py`; one load is one row.

Run on a desktop (Chromium, aioquic installed):

```bash
D=/tmp/fp; lab/devices/features-probe/certs.sh $D/c && lab/devices/features-probe/page.sh $D/page && : > $D/rows.jsonl
python3 lab/devices/features-probe/serve.py $D/page $D/c/leaf.pem $D/c/leaf.key 8443 $D/rows.jsonl &
python3 lab/devices/features-probe/wt_server.py $D/c/leaf.pem $D/c/leaf.key 8444 &
lab/devices/features-probe/desktop.sh google-chrome $D "$(cat $D/c/hash.txt)" && lab/devices/features-probe/verdict.py $D/rows.jsonl
```
