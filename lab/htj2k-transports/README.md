# htj2k-transports: the exact frames under loss, its fixture and runner

The run of [`docs/transport/evidence/exact-frames-under-loss.md`](../../docs/transport/evidence/exact-frames-under-loss.md)
(§5, §8, §9) on GitHub's `ubuntu-24.04` runners, `.github/workflows/htj2k-transports.yml`. Nothing here is a result.

| file | what |
| --- | --- |
| `fixture.sh OUT` | `dbts_b1`, 50 frames, HTJ2K lossless through the ingest (`ingest/tools.sh`'s coders, `lab/av1/tools/ingest_coded.py`): `OUT/series.sbnd` and `OUT/metadata.json` for the series-server, then `series_bin.py`; never committed |
| `series_bin.py OUT` | `OUT/series.bin`: every frame's envelope in frame order, `[4B BE 4 + codestream length][4B BE frame index][codestream]` (`docs/WIRE.md` §The envelope); `OUT/series.index.json`: `{"frameCount", "ranges": [[offset, length], …] by frame index, "digests": metadata.json's}` (XXH3-64 of the decoded samples). Refuses §9's sizes unmatched: they are codestream bytes (frames 0–15 34 277 351 B, frame 40 2 123 432 B; envelopes 128 and 8 B more) |
| `nginx.sh fetch` | the web image's nginx (`deploy/Containerfile`'s digest, 1.29.8, linux/amd64) unpacked from the registry into `.nginx/`, each blob checked, run through its own musl loader; prints `nginx -V` |
| `nginx.sh run`, `nginx.conf` | arm H2: `PORT CERT KEY SERIES RUN` given, serves `SERIES/series.bin` by range over HTTP/2 and TLS 1.3 only, `tcp_nodelay on`, `sendfile on` as the image's own config, CORS for a page on another origin, logs and pid in `RUN`, in the foreground; as root (a namespace's too) it runs as uid 1000 in a user namespace of its own, the caller's network namespace kept |
| `runner-setup.sh SERIES` | `tcp_bbr` loaded, unprivileged user namespaces allowed, nginx fetched and checked: in `unshare -rn` on `bbr` with `tcp_notsent_lowat` 16384, bytes 0–99 of `series.bin` answered `206` over HTTP/2; then the versions, and the runner's Chrome (158, `/opt/google/chrome/google-chrome`; Playwright 1.56.1 installed without a browser) |

```bash
lab/htj2k-transports/fixture.sh lab/htj2k-transports/.series      # ~0.5 min past the coders' build and the fetch
lab/htj2k-transports/runner-setup.sh lab/htj2k-transports/.series  # on a runner: sudo
PORT=8443 CERT=… KEY=… SERIES=… RUN=… lab/htj2k-transports/nginx.sh run   # in the server's namespace
```
