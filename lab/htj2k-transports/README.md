# htj2k-transports: the exact frames under loss, its fixture and runner

The run of [`docs/transport/evidence/exact-frames-under-loss.md`](../../docs/transport/evidence/exact-frames-under-loss.md)
(§5, §8, §9) on GitHub's `ubuntu-24.04` runners, `.github/workflows/htj2k-transports.yml`. Nothing here is a result.

| file | what |
| --- | --- |
| `fixture.sh OUT` | `dbts_b1`, 50 frames, HTJ2K lossless through the ingest (`ingest/tools.sh`'s coders, `lab/av1/tools/ingest_coded.py`): `OUT/series.sbnd` and `OUT/metadata.json` for the series-server, then `series_bin.py`; never committed |
| `series_bin.py OUT` | `OUT/series.bin`: every frame's envelope in frame order, `[4B BE 4 + codestream length][4B BE frame index][codestream]` (`docs/WIRE.md` §The envelope); `OUT/series.index.json`: `{"frameCount", "ranges": [[offset, length], …] by frame index, "digests": metadata.json's}` (XXH3-64 of the decoded samples). Refuses §9's sizes unmatched: they are codestream bytes (frames 0–15 34 277 351 B, frame 40 2 123 432 B; envelopes 128 and 8 B more) |
| `nginx.sh fetch` | the web image's nginx (`deploy/Containerfile`'s digest, 1.29.8, linux/amd64) unpacked from the registry into `.nginx/`, each blob checked, run through its own musl loader; prints `nginx -V` |
| `nginx.sh run`, `nginx.conf` | arm H2: `PORT CERT KEY SERIES RUN` given, serves `SERIES/series.bin` by range over HTTP/2 and TLS 1.3 only, `tcp_nodelay on`, `sendfile on` as the image's own config, CORS for a page on another origin, logs and pid in `RUN`, in the foreground; as root (a namespace's too) it runs as uid 1000 in a user namespace of its own, the caller's network namespace kept |
| `run.mjs --form F` | the driver (§8): under `unshare -rn`, a visit at a time; the five arms (`WT`, `WT'`, `WS`, `H2`, `H3`) in a Williams order (`lab/order.mjs`), each round's plain visits then its jump visits, 10 s idle between visits; a relay a visit (`link_impair.py --tun`, the form's §4 arguments, `--seed` from form, run, round, arm and kind, `--drop-log`), then `bbr` and `tcp_notsent_lowat` 16384 written in its server namespace and read back (refused: the run stops), then the series-server (`--websocket`, the `lab-get` path) or nginx on core 1, the relay on core 0, a fresh browser on 2–3; checks 1–5, `TIMEOUT` and `VOID` as §8 says; rows to `rows/FORM-RUN.jsonl` as they land |
| `page.html`, `page.js` | one visit through the release's downloader (`decode: false`, so a frame's stamp is its last byte and the jump goes as frame 4's lands): plain, frames 0–15 as the dial's opening ask; jump, the same and frame 40 asked when frame 4 lands; then every frame decoded by `client/decode/decoder.js` and checked against the series' XXH3-64 |
| `fetch-session.ts` | the HTTP arms' carrier behind the downloader's seam, the fill shape: a fill is one ranged `GET` of `series.bin` from its first owed byte to its last frame's end, an ask aborts it and `GET`s its frame's range, the next fill resumes from the first byte not received; each `GET`'s `nextHopProtocol` posted to the page; `&mutate=await-restored` is check 4's mutant |
| `checks.mjs` | §6's metrics (F, G with its 15 gaps, F0; J, JF) and §8's checks as functions of a row; `checks.test.mjs`, `fetch-session.test.ts` (`build.sh`, then `node dist/fetch-session.test.mjs`) |
| `summary.py OUTDIR ROWS…` | per form and metric, `aa_rule.py`'s input per run (`OUTDIR/FORM.METRIC.runR.aa.json`), its verdict at `--bar 0.05` with run 2 as `--confirm`, each arm's median ratio to WT, `TIMEOUT` and `VOID` counts, G99, the busiest core |
| `plan.json`, `plan.py` | what the workflow runs: `mode` `off`, `smoke` (each form, one round), `pilot` (each form, two rounds; writes the visit timeouts), `mutants` (each mutant on its `form` or the first; caught only when its check fires on every arm it names, the run going on past a fire), `counted` (each form × each run label, ten rounds, `timeouts` from the pilot); `page` the protocol's commit, written in every row |
| `runner-setup.sh SERIES` | `tcp_bbr` loaded, unprivileged user namespaces allowed, nginx fetched and checked: in `unshare -rn` on `bbr` with `tcp_notsent_lowat` 16384, bytes 0–99 of `series.bin` answered `206` over HTTP/2; then the versions, and the runner's Chrome (158, `/opt/google/chrome/google-chrome`; Playwright 1.56.1 installed without a browser) |

```bash
lab/htj2k-transports/fixture.sh lab/htj2k-transports/.series      # ~0.5 min past the coders' build and the fetch
lab/htj2k-transports/runner-setup.sh lab/htj2k-transports/.series  # on a runner: sudo
PORT=8443 CERT=… KEY=… SERIES=… RUN=… lab/htj2k-transports/nginx.sh run   # in the server's namespace
cargo build --release -p series-server --features lab-get && bash lab/htj2k-transports/build.sh
node lab/htj2k-transports/run.mjs --form b3-150 --pilot                      # two rounds; rows/b3-150-pilot.{jsonl,timeouts.json}
node lab/htj2k-transports/run.mjs --form b3-150 --run 1 --timeouts FILE     # ten counted rounds
node lab/htj2k-transports/run.mjs --form b3-40 --mutate NAME --rounds 1     # exits 0 only if NAME's check fired on every arm
python3 lab/htj2k-transports/summary.py OUT rows/b3-150-1.jsonl rows/b3-150-2.jsonl
```

Flags: `--rounds N`, `--arms A,B` (also `WT-window`, `WT-bound`, `WT-burst`: [`sent-bytes.md`](../../docs/transport/evidence/sent-bytes.md) §4), `--kinds plain,jump`, `--limit-ms` (the visit timeout without `--timeouts`, 180 000),
`--idle-ms`, `--series DIR`, `--server PATH`, `--chrome PATH` (default Playwright's Chromium), `--page COMMIT`
(default `97962bda9`), `--out FILE`. Mutants (`--mutate`), each with the check it must fire: `cubic` (the kernel's
default controller left; check 1; on a runner, where it is cubic), `ge-r-100` (check 2's run length), `one-direction-log`
(the driver drops the log's client→server lines; check 2's line count), `no-force-quic` (check 3), `await-restored`
(check 4), `digest` (frame 0's digest altered; check 5).

## Native arms

[`docs/transport/evidence/native-transport-arms.md`](../../docs/transport/evidence/native-transport-arms.md) (§5, §8):
the same visits from a native client of each protocol, `lab/native-arms` (`cargo build --release -p native-arms`), in
place of the browser, interleaved with the page's `WT` on the same runner; `.github/workflows/native-transport-arms.yml`
runs `native-plan.json`.

| arm | client | server |
| --- | --- | --- |
| `NQ`, `NQ'` (reference, A/A) | `--arm quic`: raw QUIC on `wt-pacs/1`, the FoD control stream, a uni a frame (`docs/WIRE.md` §The raw QUIC mapping) | the series-server with `--raw-quic` |
| `NQS` | `--arm quic-stop`: as `NQ`, and an ask first stops every media stream then open (`STOP_SENDING`), so what the fill had written is not sent; and any opened after it but the asked frame's, until the next fill; the remainder re-asked from its first frame not whole | as `NQ` |
| `NH3` | `--arm h3`: hyperium `h3` on quinn, the fill shape of `fetch-session.ts` | the `lab-get` path |
| `NH2` | `--arm h2`: the `h2` crate over tokio-rustls, `TCP_NODELAY`, the fill shape | nginx, as `H2` |
| `NWS` | `--arm ws`: tungstenite over tokio-rustls, `TCP_NODELAY`; FoD as text, envelopes as binary | `--websocket`, as `WS` |

Every native arm grants 6 MB a stream and 15 MB a connection (the HTTP/2 arm as its stream and connection windows),
pins the certificate by SHA-256, and re-asks the fill's remainder as its browser counterpart does: `NQ` and `NWS` on
frame 40's head, `NQS`, `NH3` and `NH2` on its last byte (the HTTP carrier hands a frame over only whole). A frame is
checked byte for byte against `series.bin` (the browser arms decode it and check its samples). The row adds `client`,
`clientCpuMs` (the client process's user and system time over the visit) and, on a plain visit, `CPU` (the client's
and the server's). `--mutate ask-after-fill` holds a native jump's ask until the fill is whole (check 4); `digest`
flips a byte of frame 0's expected bytes in the native client (check 5). `summary.py --ref NQ` reads `NQ` as the
reference and `NQ'` as its A/A.

**A row** (one JSON line a visit): `form run round arm kind prev seed pilot mutate page at`; `tcpSettings` read back;
`banner` (the series-server's `key=value` lines, or nginx's version); `browser` and `switches`; `busiestCore` `{visit,
median, max}` (the visit's busiest core, and the median and maximum of its one-second samples); `limitMs`, `timedOut`;
`dial` (epoch ms), and in ms from it `askAt`, `end`, `lastByte` by frame index; `failures`, `error`; the metrics `F0`
and `F G gaps` (plain) or `J JF` (jump); `exact` by frame index; `protocols` (each `GET`'s `nextHopProtocol`);
`tcpCongestion` (`ss -tin` in the server's namespace, TCP arms) and `upgrade` (WS); `relay` `{args, client->server,
server->client, guardP99, log}`, each way's tally and drop-log `lines runs meanRun maxRun`; `void` reasons, `crash`.
For `sent-bytes.md` §2 also: `relay.bytes` and `relay.unread` each way, `server` (`cpuMs`; with the telemetry build, the
closing path rows' `sentBytes sentPackets lostBytes lostPackets mtu`, the report's `frames` written, `cc` the controller
trace by mode), `tcp` (`ss`'s counters), `kernel` (the runner's), `sent` (`needed server resent unshown headers ratio
relayOffered relayCrossed`) and `B` (plain) or `BJ` (jump). Forms `c150-q400` (a 400 ms queue) and `c150-kernel`
(`lab/sent-bytes/kernel_link.py` in place of the relay).

**Where the build departs from §8's text.** A visit whose dial or `fetch` the link failed before every owed frame landed (the pilot saw a WebTransport opening handshake and every H3 `fetch` fail at 3 % bursty loss) is kept as `failed` and counted as a `TIMEOUT` at the limit, never `VOID` (§8: `VOID` is a machine fault only). A `TIMEOUT` jump visit whose ask never went takes J as the whole limit. Check 4 is read as: frame 40's last
byte before every fill frame owed at the ask but the one then in flight (an HTTP/2 or HTTP/3 `GET` of the rest may
share the link with frame 40 while that frame finishes). A frame not delivered in a visit that is neither `VOID` nor
`TIMEOUT` stops the run, as a failed check 5 does. Check 2's per-visit part (lines = the tally's `lost`, each way)
voids the visit; its pooled part runs at the end of any non-counted run and stops a pilot.
