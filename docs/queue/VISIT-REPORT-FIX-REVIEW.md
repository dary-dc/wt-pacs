state: done
started: 2026-12-03 19:46 UTC
heartbeat: 2026-12-03 19:54 UTC
by: 8cNrEoQq
outputs: this file; rows in docs/queue/VISIT-REPORT-FIX-REVIEW/ (check-d67b257dc.txt, check-mutant.txt, sustained-150.txt, tls-h2-probe.sh); docs/lines/client.md. PR 483 read at d67b257dc, not merged (the owner's word)
## Resume
Done. Nothing running. Reproduce: apt nginx, `cargo build --release -p series-server -p pack-series` on `claude/visit-report`, then
`PATH=$PATH:/usr/sbin NODE_PATH=$(npm root -g) node lab/visit-report/check.mjs > out` (kill nginx after: its orphan worker holds 8765);
the TLS + h2 probe: `docs/queue/VISIT-REPORT-FIX-REVIEW/tls-h2-probe.sh` (edit `R=` to the checkout), then curl as below.
## Result
**Verdict: B1 is closed at the receiver; no blocker.** Read at `d67b257dc` (diff from `90bc545fb`), blind: probes written before reading the fixer's check.
*Measured* (the PR's template with `VISIT_REPORT` on, nginx 1.24 where the image runs 1.29; on 8765 and on TLS with h2 as `entrypoint.sh` sets it, `listen ssl http2`
for 1.24): h2 keeps a report as HTTP/1.1 does; over 4 KiB is 413 with a length and chunked; `Origin` foreign, opaque, a suffix (`host.evil`) or a missing port is 403;
control bytes not kept. **Sustained, 150 posts a second apart, each from a new address: 45 kept in 144 s** = the burst of 30 + 6 a minute (`sustained-150.txt`), so
the worst case a day, 6 x 1440 x 8 228 B = **about 71 MB**, is right (*derived*, plus one burst of 30, 0.25 MB). The page, the release's default URL: `check.mjs`
33 + 1 ok here (a 913-byte line; sent once on leaving; the button saves with sending on and on a host without reports). Mutant: the Origin rule and the
host rate both undone, 7 checks fail (`check-mutant.txt`). `dev-server.test.py` 15 OK; comment budget ok. Gate not run: no docker daemon here either.
Not blockers: **N5** the nginx keep rule lets one trailing LF through (PCRE `$` matches before a final newline; `dev-server.py`'s `fullmatch` does not): one byte,
the bound holds; `\z` in place of `$` closes it. **N6** a body shaped `{"schema":1,...}` but not JSON is kept, and the README's read (`jq -r .report | jq .`)
stops at it, exit 5, the reports after it unprinted (*measured*); `jq -c '.report | fromjson? // empty'` reads past it. **N7** bytes 0x7F to 0xFF are kept raw (no
growth; a line may not be UTF-8). **N8** the cron cap keeps 10 000 lines once a day, so the file peaks near 83 + 71 = 154 MB before the run, not 83. **N9** the host's
6 a minute is shared: a stranger posting at it takes every slot and real reports get 429 (`sendBeacon` does not retry); a demo-scale loss of telemetry, not of disk.
Fixtures: one cloud container, nginx 1.24, headless Chromium, SwiftShader, loopback only (127.0.0.0/8 "addresses"), 24 synthetic grey-16 frames; no phone, no 1.29.
**For the owner, in plain words.** The fix holds: the server now takes only small reports, refuses ones posted by other websites, and keeps at most six a minute
for everyone together, so even someone pushing junk all day adds about 71 MB a day, which I measured by posting once a second for two and a half minutes and seeing
exactly the allowed number kept. It also works over the encrypted connection the real deploy uses. Three small loose ends, none a danger to the disk: a junk report
shaped like a real one can make the README's reading command stop early (a one-word change fixes it); the daily trim lets the file reach about 154 MB before it runs;
and a stranger posting at the limit would crowd out real reports. Owner decisions: none.
