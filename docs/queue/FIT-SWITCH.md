state: started
started: 2026-12-02 02:06 UTC
heartbeat: 2026-12-02 02:33 UTC
by: THBMPNWc
outputs: claude/fit-switch 1fd90e633 (decoder build e80b4248a, htj2k.js 3e4b54a03, downloader and view e7a7fed70, page and dev host b9f8b3a24); a draft PR into claude/eval-release to come
## Resume

Pushed (claude/fit-switch, through 1fd90e633): the build's decodeLevel and quiet info stream; htj2k.js; the downloader's
join; controller and store by entry; `?delivery=` in pair.js and viewer.js; dev-server.py --level-*;
scripts/level-series.mjs (demo-series.sh runs it); client/viewer/level-check.mjs (in run_check.sh); client/README.md
§Deliveries; glossary; lab/resolution-preview/{quality.py,time.mjs,decode-bench.mjs}. Every new test mutated, each
mutant killed (log: docs/queue/FIT-SWITCH/mutants.log, to push).

Measured so far (this 4-core container): default path's whole-frame decode, branch / parent 0.990 [IQR 0.954-1.003],
dbts_b1 10 frames x 12, node (a tie). Quality on the canvases where L1 is used: dbts_b1 phone 1080x2100 PSNR median
46.1 dB, SSIM 0.990, e_N/sigma 2.67; desktop 1920x1080 b1 46.1 dB / 0.991 / 2.35, c1 46.4 dB / 0.994 / 1.68; a1
never at L1 on either; a1 and c1 fall back to exact on the phone.

Running now: `NODE_PATH=$(npm root -g) node lab/resolution-preview/time.mjs /tmp/claude-0/series ROWS --rounds 6`
(CLEAN and LTE, three volumes; series made by ingest_coded.py --codec htj2k and --lossy 8 8 [--depth-cut],
level-series.mjs; ingest/tools.sh built with meson from a venv; dockerd and iproute2 by hand). If this session dies:
re-make the series as above (about 15 min) and run it again; nothing else is owed but the PR and the line doc.
