state: done
started: 2026-12-23 05:10 UTC
heartbeat: 2026-12-23 06:16 UTC
by: 4nJQXWzB
outputs: claude/short-drops b9f2cc826, PR 715

## Resume

2026-12-23 06:15 UTC: results+verdict+§3 pushed; next: gate --quick --no-browser, append viewer-across-drops row to the queue file, PR into claude/apple-network-change, done
2026-12-23 06:09 UTC: 4 of 6 jobs' rows pushed; macos-15 chrome/firefox running in run 51258222926; next: their rows, then §2 results/verdict, §3, line doc, PR
2026-12-23 05:59 UTC: rows of 4 jobs of run 51258222926 pushed in lab/short-drops/rows/; macos-15 chrome+firefox still running; next: add them, write results
2026-12-23 05:45 UTC: counted run 51258222926 on CI at 91658dd4e (4 jobs running, 2 queued); rows' reader lab/short-drops/summary.py pushed fb80fabed; next: download artifacts to lab/short-drops/rows/<runner>-<browser>/, summary.py, write results/verdict/§3, line doc, PR
2026-12-23 05:39 UTC: 06:20 counted run 51258222926 91658dd4e on CI at 91658dd4e (every cell); next: when done, download artifacts into lab/short-drops/rows/<runner>-<browser>/, read, write §2 results/verdict, §3, line doc, PR
2026-12-23 05:31 UTC: 06:08 setup run 2 on CI at 1d4d978cd (Firefox's cut via data attributes); next: read it, then set the counted run line (drop '--cuts none --rounds 1') in .github/workflows/short-drops.yml and push
2026-12-23 05:30 UTC: 05:52 setup run 51255107350 on CI (cut none, 1 round); next: read it, fix the rig, set the counted run line in .github/workflows/short-drops.yml and push
2026-12-23 05:19 UTC: 05:40 page pre-registered + rig pushed at claude/short-drops f91cccf2e; setup run (cut none, 1 round, 6 jobs) on CI; next: read it (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/short-drops), fix the rig, then set the workflow's run line to the counted run (drop '--cuts none --rounds 1') and push
2026-12-23 05:13 UTC: 05:30 claimed; reading engine sources (Chromium 377fd61, quiche 75bf985, Firefox df822cb) for the page's predictions; branch claude/short-drops from claude/apple-network-change 6529c618a not yet pushed; next: page docs/transport/evidence/short-drops.md, pushed before any counted run
2026-12-23 05:10 UTC: claimed. Next: the brief.

## Result

Page `docs/transport/evidence/short-drops.md` pre-registered at `f91cccf2e`. Counted run 51258222926 at `91658dd4e`: 6 jobs (Safari 27.2, Chrome 159, Firefox 162 on macos-15 and macos-26), 378 rows, none void. Rows are in `lab/short-drops/rows/`.
§1 (sources, quoted): on mobile, 23% of phones had a failure in 8 months and 70.8% of failures lasted under 30 s. Packets lost with the address kept is the bulk of the time lost. Nothing reported splits Wi-Fi drops by kind.
Measured, behaviour only: Chrome and Safari end WebTransport at the first send into a removed address, 12 of 12 each. Chrome also ends a quiet session at its 15 s keep-alive, 6 of 6. Firefox rides a removed address, sends and all, 12 of 12.
No browser ended anything on 3 s of dropped packets with the address kept, 108 of 108. The WebSocket behaved the same in all three browsers. Chrome's fetch retried inside its stack over 3 s. Safari's fetch stayed on HTTP/2.
§3: no hold of asks, since no browser signalled the loss (online/offline fired in 0 of 378 rows). What the reader waits on is the downloader's re-dial, not yet measured: row VIEWER-ACROSS-DROPS and its review appended (aaf3d3e07).
Transport design's Safari line extended; line doc updated. Draft PR #715 into claude/apple-network-change.
Gate not run: this container lacks the WASM client build that its prerequisites step requires. No product code changed; comment budget and line-doc size checked by hand.
