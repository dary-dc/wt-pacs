state: done
started: 2026-12-27 02:14 UTC
heartbeat: 2026-12-27 02:34 UTC
by: 6nvznmcP
outputs: claude/first-picture-under-cubic-restart 401ba7709 (rows 704fd286c, 12cfec2f0); draft PR 1050; docs/queue/FIRST-PICTURE-UNDER-CUBIC-RESTART/page.md

## Resume

2026-12-27 02:25 UTC: cellular rows pushed; running wifi, same command with --link wifi --out lab/release-whole/rows/first-flight-wifi.jsonl (resumes); then page.md
2026-12-27 02:18 UTC: built in /tmp/fpw (series-server edf816bd5 tree, fixture 61 858 122 B); smoke 4 visits /tmp/fpw/smoke.jsonl not counted; running cellular: cd /tmp/fp && NODE_PATH=$(npm root -g) node lab/release-whole/run.mjs --arms $(cat /tmp/fpw/arms) --series /tmp/fpw/series --link cellular --rounds 5 --cells open,jump,scroll --seed first-picture-under-cubic-restart-2026-12-27 --out lab/release-whole/rows/first-flight-cellular.jsonl (resumes)
2026-12-27 02:17 UTC: protocol 24033bbdf5 on the ledger; tool 'arm flags' on claude/first-picture-under-cubic-restart; next: build (/tmp/fpw), fixture, cellular 5 rounds then wifi per protocol.md
2026-12-27 02:14 UTC: claimed. Next: the brief.

## Result

Done. Measured, protocol pushed first (`24033bbdf`). One `series-server` build of `claude/release-next` `edf816bd5` and four arms, each read off its row's banner: `cubic-restart` with a 12 000 B first flight (the default), 38 400, 240 000, and `bbr`. Cells open, jump and scroll; 5 rounds; cellular (103/19 Mbit/s, 46 ms) then Wi-Fi (218 Mbit/s, 10 ms). Rows on `claude/first-picture-under-cubic-restart` `704fd286c` and `12cfec2f0`, draft PR 1050 into `claude/release-next`; page `docs/queue/FIRST-PICTURE-UNDER-CUBIC-RESTART/page.md`.
Cellular, first picture of a fresh visit, medians: 12 000 gives 621 ms, 38 400 gives 541 (−78, 5/5 pairs), 240 000 gives 419 (−202, 5/5), `bbr` 474. 240 000 is also 58 ms faster than `bbr` (5/5). The jump visit and the scroll visit show the same within 10 ms.
240 000 keeps PR 959's gains. The jump is 305 ms against the default's 316 (`bbr` 739). Scroll steps shown in time: 63 of 63 (`bbr` 42).
Wi-Fi: every gap under 50 ms. 2 of 60 visits void there (the host near its edge); none of 60 on cellular.
Every frame exact. Bytes sent per byte needed: 1.06 to 1.09, and 1.13 to 1.20 in the jump cell, the same in every `cubic-restart` arm (*corrected 2026-12-27, RELAY-BYTES-BALANCE*: 1.02 and 1.09–1.13 were delivered bytes).
Predictions held, except 240 000's gain, 12 ms past its band.
Not measured: the pause and restart cells (after a silence `cubic-restart` restarts from the initial window), a queue shallower than 240 000 B, a phone. Limits: one 4-core cloud container, headless Chromium with software WebGL, a userspace relay, one synthetic series of 0.97 MB a frame.
The gate stops at its prerequisites here: no WASM client, and no tool was installed. CI did not run. The comment budget and the line-doc size were checked by hand.
For the owner, in plain words: on cellular a phone's first picture comes a fifth of a second sooner if the server starts with 240 000 bytes instead of 12 000. Nothing PR 959 improved gets worse. `--initial-window-bytes 240000` does it today without a build. One word asked: the initial window under `cubic-restart`, 240 000, 38 400 or 12 000. A default-change row would first measure the idle pause and a shallow queue.
