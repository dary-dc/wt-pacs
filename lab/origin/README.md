# Which pages may dial

`probe.cjs` starts `series-server` with the WebSocket on, serves an empty page on 127.0.0.1:8799, and from headless
Chromium opens a WebTransport session and a WebSocket to `127.0.0.1:PORT` from that page and from the same page
reached as `localhost:8799`. It prints what each page saw and the server's refusals. The rule and the results:
[`docs/WIRE.md`](../../docs/WIRE.md) §Which pages may dial.

```bash
cargo build -p series-server
NODE_PATH=$(npm root -g) node lab/origin/probe.cjs "$PWD" 44434                          # the default
NODE_PATH=$(npm root -g) node lab/origin/probe.cjs "$PWD" 44435 http://localhost:8799    # a list
```
