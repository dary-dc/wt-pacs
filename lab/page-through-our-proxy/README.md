# The page through our proxy

The release's page in one Android `WebView` whose proxy override names [`../page-relay`](../page-relay/src/main.rs)'s
phone end on the emulator's loopback; that end carries each tunnel as one QUIC stream to the server's end, which opens
the web container's port 443 and nothing else. The protocol and the results:
[`docs/app/evidence/page-through-our-proxy.md`](../../docs/app/evidence/page-through-our-proxy.md).

```bash
lab/page-through-our-proxy/run.sh OUT        # a booted emulator; the variables are run.sh's head
python3 lab/page-through-our-proxy/visit.py read OUT/rows.jsonl
```

`ios.sh OUT` is the same on a macOS runner (RUNTIME=, SEED=): a `WKWebView` whose data store names the proxy, open visits only.
`.github/workflows/page-through-our-proxy.yml` does both on a push to `claude/page-through-our-proxy`. Behaviour only:
no time from an emulator is a phone's.
