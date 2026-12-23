state: done
started: 2026-12-23 16:42 UTC
heartbeat: 2026-12-23 16:57 UTC
by: 1RBmkbKQ
outputs: status file only; no branch, no PR, nothing merged

## Plan

Blind (§Reviews, measurement): RELEASE-LAB-HOST's status file read against its brief. Checked, simplest first:
(1) the verdict line pushed before the further rounds (commit order and times on the ledger);
(2) the image and gate runs at `f893d7743` read from the API, their conclusions now;
(3) the deploy and health answers under `docs/queue/RELEASE-LAB-HOST/` against the claims (exit codes, mode, commit);
(4) the two net-check runs read from the API (branch, commit, conclusion) and their rows recount: opens, failures,
exact/drawn counts, first-exact and fill ranges recomputed;
(5) the claims kept inside the fixtures; the effect list against `git log`/diff `0318beb2d..f893d7743`;
(6) the lock freed, nothing pushed to `claude/release-v0` or `main`, no host name or address in the outputs.
Ends "ready to merge: branch, commit" (here: nothing to merge; the verdict stands or not) or fix rows.

## Resume

2026-12-23 16:44 UTC: 16:44: effects vs 0318beb2d sourced (PR 741/748 bodies; WebSocket fallback commits 0620ec59d/0e309fc54/587a29812 came via 741); outputs hold no host name or address; lock freed 16:39. Findings so far minors only (times, runner ranges, Wi-Fi fault not described for the deployer). Next: wait for gate 51381151680 (gh api actions/runs/51381151680), then Result, done
2026-12-23 16:44 UTC: checks 1-4 done: verdict pushed before run 2 (9ac702b2f 16:37); image 51381151676 success, deployed digests af1b2cb5/297fe736 in its manifest job; deploy/health exit 0 at f893d7743; net-check 8 rows match run logs, ranges recompute; gate 51381151680 still in progress 16:48. Next: effects vs 0318beb2d, outputs scan, gate's end, Result, done
2026-12-23 16:42 UTC: claimed. Next: the brief.

## Result

**Verdict stands: `f893d77432e439190d79b935c7c9e20d022d752a` fit, as RELEASE-LAB-HOST found. No blocker, no fix row; nothing to merge (the row's output is its status file).** Blind: this session wrote none of it.
1. **Order:** the one-line verdict was pushed (`9ac702b2f`, 16:37:22 UTC) after round 1's rows and before run 2 was read (`40ead871e`, 16:39:40); the brief's order held.
2. **Image** run 51381151676 success at `f893d7743` (both platforms, manifest). The deployed digests (`af1b2cb5…`, `297fe736…`, deploy job's output) are the ones that run's manifest job published (*read from its log*). **Gate** run 51381151680: success, both parts green at 16:50:45 UTC (still running when RELEASE-LAB-HOST ended; that item now closed).
3. **Deploy and health:** `status.json` of 20261223-1632-deploy and -1633-health: exit 0, `deploy.sh` and `health.sh`, commit `f893d7743`, not timed out; both containers healthy.
4. **Net-check recomputed:** `claude/net-check` `0be262093` and `4e1d17b5c` carry `lab/viewer/` and `client/viewer/check.mjs` identical to `f893d7743` (`git diff` empty); both runs success; the 8 committed rows match the run logs line for line: 64/64 exact and drawn each, first exact 1.583–2.404 s, fill 2.141–3.191 s (*measured*, recomputed).
5. **Effects against `0318beb2d`:** each item traced to PR 741's or 748's body or to its commits (the WebSocket fallback is `0620ec59d`, `0e309fc54`, `587a29812`, in through 741); labelled *read*, not measured.
6. **Left as said:** HOST-LOCK freed 16:39 (`b424b8b11`); `claude/release-v0` and `main` untouched; no host name or address in the outputs.
7. **Minors** (no fix row, §Rules of this file): m1 the Result's clock times run 1 to 2 min late against the commits (verdict "16:38", freed "16:41"); m2 the first-exact and fill ranges are one runner's path to the host, a time the rules quote only between interleaved arms (it says so, but the ranges are better left as behaviour); m3 the Wi-Fi-loss fault is named, not described for the deployer: from WIFI-LOSS-WEBSOCKET-FIX's brief (*read*), on an Android emulator after Wi-Fi was lost the page moved to the WebSocket and could show a stale "Failed to fetch dynamically imported module" error on its status line, or, once on the WebSocket, not dial again after the next switch.
8. **Fixtures and limits:** as the row's: one small host, one runner's path, headless Chromium with a software renderer, one 16 MiB series, 8 opens; nothing under load, no drop or network change, no Safari, no phone. This review reran nothing on the host.

**For the owner, in plain words.** The check of the release commit was done properly and its numbers are what the machines recorded: the commit that ran on the lab host is the one you will deploy, built by CI, and a browser opened the demo series eight times over both paths with every frame exact and drawn. The full CI gate on it has since finished green, so the one open check in that report is closed. One known weakness ships with it: on a phone that loses Wi-Fi, the viewer (seen on an Android emulator) can show a stale error line, or stop reconnecting at the next network switch; its fix is in review.
