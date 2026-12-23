state: done
started: 2026-12-23 16:31 UTC
heartbeat: 2026-12-23 16:39 UTC
by: 9y1unBAN
outputs: lab host at f893d7743 published (jobs 20261223-1632-deploy, -1633-health); net-check runs 51383427518, 51383917842 at claude/net-check 0be262093, 4e1d17b5c; no PR, nothing merged

## Resume

2026-12-23 16:37 UTC: 2026-12-23 16:37 UTC: VERDICT fit pushed (net-check 51383427518 0 of 4 failed); run 2 asked on claude/net-check. Next: read run 2, host.py free, Result, done
2026-12-23 16:35 UTC: 2026-12-23 16:35 UTC: health exit 0 (job 20261223-1633-health); net-check asked on claude/net-check 0be262093 (check.mjs and lab/viewer as at f893d7743). Next: read its run (gh api actions runs?branch=claude/net-check), push verdict, two more rounds, host.py free
2026-12-23 16:33 UTC: 2026-12-23 16:33 UTC: deploy f893d7743 published exit 0 (job 20261223-1632-deploy). Next: host.py run RELEASE-LAB-HOST health health --commit f893d7743, then net-check on claude/net-check
2026-12-23 16:31 UTC: 2026-12-23 16:31 UTC: host held; image run 51381151676 green at f893d7743; gate run 51381151680 in progress. Next: host.py run RELEASE-LAB-HOST deploy deploy.sh f893d77432e439190d79b935c7c9e20d022d752a published --commit f893d7743
2026-12-23 16:31 UTC: claimed. Next: the brief.

## Result

**Fit: `f893d77432e439190d79b935c7c9e20d022d752a`.** No fault of the product's found, so `0318beb2d` was not put back and no fix row is owed. Verdict pushed 16:38 UTC (`9ac702b2f`), before this text.
1. **Image** run 51381151676 green at this commit. **Gate** run 51381151680 still in progress at 16:41 UTC (not waited for, as the brief says).
2. **Deploy** on the lab host, `published` mode, holding the host 16:31 to 16:41 UTC: job `20261223-1632-deploy` exit 0, server and web healthy; **`health.sh`**, job `20261223-1633-health`, exit 0 (*measured*).
3. **Net-check from a GitHub runner**, the viewer check and its page hooks as at `f893d7743`, `usb_cine` htj2k, WebTransport (`ts`) and the WebSocket (`ws`), 2 rounds interleaved (ts ws, ws ts) per run: run 51383427518 (`claude/net-check` `0be262093`) and run 51383917842 (`4e1d17b5c`): **0 of 8 failed**, 64/64 exact and drawn each. First exact frame 1.58 to 2.40 s, fill 2.14 to 3.19 s (*measured*, two runs, not compared between arms). Rows: `docs/queue/RELEASE-LAB-HOST/net-check-*.txt`.
4. **Against `0318beb2d`, by effect (*read from the diffs and PR bodies*, not measured):** everything LAB-HOST-EARLIER listed for `d38be878b` (no wrong preview after a failed exactness check, a lost decode reported lost, cine left cleanly, network-change answers off unless configured), plus PR 741: after a drop the viewer dials again as soon as Chrome gives up (picture back about 1 s sooner after a 3 s cut, *from PR 741's body*); the WebSocket fallback on Wi-Fi's loss; a closed viewer makes no last connection attempt; a left page frees its place on the server; Safari repaints after losing its drawing context; stale `?view=` links open the one view, old `?preset=` aliases gone; UDP 443 transport present but off. PR 748 only lets the development image build. A reader should see nothing different on a steady link; after a drop, a quicker return.
5. **Known fault:** the Wi-Fi-loss fault (WIFI-LOSS-WEBSOCKET-FIX) is as the brief names it; not tested here, no network change was run.
6. **Left:** the host at `f893d7743` published (it was at `d38be878b`); the hold freed 16:41. Nothing merged, no PR, `claude/release-v0` and `main` untouched; no line doc changed (the output is this status file).
7. **Fixtures and limits:** one small host, one runner's path, headless Chromium with a software renderer, one 16 MiB series, 8 opens; nothing under load, no drop or network change tested, no Safari, no phone.

**For the owner, in plain words.** The release commit works on the lab host as it would ship: a browser on a GitHub machine opened the demo series over the fast path and over the WebSocket path, eight times in all, and every frame arrived exact and drawn. On a steady connection a reader should see no difference from what ran before; after a dropped connection, the picture should come back a little sooner. The full CI gate had not finished when this was written; check it before you deploy. Deploying elsewhere is yours.
