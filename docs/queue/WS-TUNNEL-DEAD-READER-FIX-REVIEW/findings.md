# WS-TUNNEL-DEAD-READER-FIX-REVIEW: findings (2026-12-23, blind)

Reviewed: PR 781, `claude/ws-tunnel-dead-reader` a17b37ca1 (into `claude/release-v0` f893d7743); the measurement on
`claude/ws-tunnel-dead-reader-run` (§A5 at b7ac9e8f1 and 92f46476b, §7.T at e33aee614). The reviewer wrote none of it.

## What was checked

* **Pre-registered before the first counted row.** §A5 at b7ac9e8f1 (21:33:02) before the smoke (b0353c763); its
  after-smoke reading at 92f46476b (21:53:35) changes two readings and no prediction; the counted run 51446986333
  was created 21:53:41 on 0148c6274, a child of 92f46476b; every row carries `page: 92f46476b`, seed 553.
* **Rows are the artifact's.** `rows/tunnel/tunnel-clean.jsonl` is byte for byte `tunnel-clean.jsonl` of the run's
  artifact `rows tunnel clean` (id 17716642944), sha256 ef2a7eff…; 72 rows = 4 arms × 3 cells × 6 rounds, arms
  interleaved within each round in a different order.
* **§7.T recomputed** from the rows (last of 16 places, min–max over six rounds), every cell as printed:
  WS 30.23–31.25 / 11.68–13.05; WS-nginx 30.38–30.54 (tunnels 60.02–60.19) / 0 of 16 back, 16 tunnels open at 180 s;
  keep-alive 30.42–30.60 (59.998–60.30) / 11.73–12.52 (11.70–12.46); both levers 29.99–30.23 (29.95–30.19) /
  11.89–12.61 (11.83–12.47); idle: every client `survived: true`, 16 of 16 in all 24 visits. nginx's log: 96, 93, 96
  "client timed out … while proxying upgraded connection" (93 = 96 − the 2 + 1 sessions that finished first). The four
  saturated visits are the four named (rounds 1 and 3, 0-based), all `by: clients`, all mid-fill.
* **nginx source at its tags.** `src/http/ngx_http_upstream.c` fetched at `release-1.28.0` (function at line 3486, as
  quoted) and `release-1.24.0` (line 3423): `ngx_http_upstream_process_upgraded` is identical. Its timers, verbatim:
  `ngx_add_timer(upstream->write, u->conf->send_timeout);`, `ngx_add_timer(upstream->read, u->conf->read_timeout);`,
  `ngx_add_timer(downstream->write, clcf->send_timeout);`, each under `if (… ->active && !… ->ready)`; none on
  `downstream->read`. The theory holds and the measured cell agrees with it (T1–T5 hold as judged).
* **The fix's form.** The PR's listener line is the measured `keepalive` form's (`so_keepalive=20s:5s:2`; the rows'
  `nginx.listen`); the run's control arm (`before`, the lever removed) is the mutant and fails T3 in six of six.
  Nothing outside the brief changed (5 files: `deploy/nginx/entrypoint.sh` one token, four docs). Simpler form looked
  for: none simpler than one listener parameter with no server change; `send_timeout` rightly withdrawn (it moves only
  nginx's own hold, the rows show the place back at 30 s without it).
* **Gate.** As the fix row found, this container stops at the WASM prerequisite (no wasm-pack; nothing installed). The
  runnable steps pass on the fix tip: comment budget, links (the same 3 unresolved as the release), `web-files_test.sh`,
  `entrypoint_test.sh`; the line-doc size step on a scratch merge onto `claude/release-v0` f893d7743 passes
  (`docs/lines/transport.md` 12 227 of 12 288 bytes). `gate.log` beside this file.

## Blockers

None.

## Minors (doc wording or a test gap; none blocks; for the file's minors row)

* **m1. The page's connections close at 65 s, not 75 s.** The product's web image (`nginx:1.29-alpine-slim@sha256:c9366b8c…`,
  amd64 manifest 04a92789…, layer 82736a35…) ships `/etc/nginx/nginx.conf` with `keepalive_timeout  65;` (line 27)
  and `include /etc/nginx/conf.d/*.conf;` (line 31), where `entrypoint.sh` writes the server block, which sets none.
  75 s is nginx's compiled default. `deploy/README.md`'s new bullet and the PR body say 75 s. The cost stated holds:
  probes at 20, 40, 60 s idle, three either way (*theory*).
* **m2. What a live idle reader behind nginx now pays is unsaid.** Keep-alive probes the reader's side of the tunnel
  once per 20 s idle for the tunnel's life (up to `proxy_read_timeout 1h`): about 180 probes and their acknowledgements
  an idle hour, the same cadence the server's own keep-alive gives a direct reader (`docs/WIRE.md` §The WebSocket
  mapping: "after 20 s with nothing received"), so nothing new against the direct path; on a phone each may wake the
  radio (*theory*). The README names the page's connections only.
* **m3. WIRE.md's new sentence quotes the lab's offset as the time.** "11.7–12.5 s after the drop" holds only for the
  run's page, idle since frame 0 with the drop at 21.5 s; the bound a reader meets is about 30 s after the last byte
  (20 s idle + 2 × 5 s), as the README's bullet says. WIRE.md should say that, with the measured figure beside it.
* **m4. The PR names one conflict with #779; there are two.** A scratch merge of `claude/ws-dead-reader` after this one
  conflicts on `docs/WIRE.md` (named) and `docs/lines/transport.md` (not named); the line doc is 61 bytes under its
  limit, so the second to merge trims it.
* **m5. No product test pins the lever.** With `so_keepalive=20s:5s:2` removed from `entrypoint.sh`, `entrypoint_test.sh`
  and `web-files_test.sh` both pass (shown, `gate.log`); the only check that reads it, `readings.test.mjs`'s nginx
  forms, is on the run branch. One assertion on the rendered 443 listener in `entrypoint_test.sh` would hold it.

Ready to merge: `claude/ws-tunnel-dead-reader`, a17b37ca1 (PR 781), after #779 or with its WIRE.md and line-doc conflict
resolved as the PR says.
