state: done
started: 2026-12-22 22:09 UTC
heartbeat: 2026-12-22 22:23 UTC
by: GqPsQfU2
outputs: claude/element-buffer-control, 98ff8aa99, PR 674

## Resume

2026-12-22 22:22 UTC: Page done 98ff8aa99 (rows e5a1a52b4, protocol 92c9a357b). Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/ELEMENT-BUFFER-CONTROL/gate.log, draft PR into claude/release-v0, ledger done
2026-12-22 22:14 UTC: Protocol pushed 92c9a357b (docs/client/evidence/what-the-browser-keeps-for-a-video.md §1). Next: lab/video-buffer/ (aioquic H3 server + playwright cell), usb_cine via fetch_data.sh to scratchpad, encode with ffmpeg svtav1, run 3 rounds, write §2 sources and §3 results
2026-12-22 22:10 UTC: Branch claude/element-buffer-control from release-v0 524e57ed0; fetching usb_cine via lab/av1/fetch_data.sh; next: sources (HTML media, MSE eviction, engine quotas), then the headless cell, page at docs/client/evidence/video-element-buffer.md
2026-12-22 22:09 UTC: claimed. Next: the brief.

## Result

Page `docs/client/evidence/what-the-browser-keeps-for-a-video.md` at `98ff8aa99` (protocol pushed first at `92c9a357b`; rows `lab/video-buffer/rows/2026-12-22.jsonl` at `e5a1a52b4`); cell `lab/video-buffer/`; draft PR 674 into `claude/release-v0`.
Sources (verbatim, read 2026-12-22): HTML leaves fetch and keep to the engine ("User agents may discard previously buffered data"); MSE evicts only at a quota, order left open, `QuotaExceededError` when nothing can go; quotas read: Chromium 150 MiB video (80/30/15 MiB on low-end Android), Firefox 150 MiB, WebKit 304 MiB macOS / 165 MiB iOS; Chromium pins a plain-`src` file under 25 MiB whole.
Measured (headless Chromium 159, loopback HTTP/3, aioquic; usb_cine coded here by SVT-AV1, 0.29 MB; 3 rounds, seeded order, identical): plain `src` fetched once and kept, seeks 0 B, a reload 234 B (304s); `preload=metadata` still cost the whole clip (P2 refuted); MSE kept what was appended, `remove()` ran to the next key frame; under a forced 1 MiB quota (usb_cine_long, 2.3 MB) Chromium evicted from the front behind `currentTime` and refused, loudly, once nothing lay behind.
Table: the page controls MSE's appends and removes and the bytes it holds; it only hints a plain `src` (`preload`, seeks); it cannot set quotas, pin, clear, or keep decoded frames (about 4 in Chromium's pipeline).
Verdict (scope: Chromium headless, one series, engines' code as read; Safari not run, its plain `src` not read): buffer control alone discards the element for neither a cine (a clip is 6 to 500 times under any quota) nor a scrolled stack (there the per-seek decode from a key frame decides, not the buffer).
No fix row: the element is shelved and no product code uses it. Gate not run here (stopped at prerequisites: WASM client not built in this container); CI does not run on this base; comment budget passes.
In plain words: with a plain link the browser decides what it downloads and keeps, and with our small clips it keeps the whole clip; when the page feeds the player itself, the page decides, and the browser only drops data once a large fixed budget is full, which it says aloud. The decoded picture is never ours to keep, so for scrolling a stack the question is the decode per frame, not the buffer.
