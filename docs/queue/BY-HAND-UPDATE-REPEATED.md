state: done
started: 2026-12-28 01:42 UTC
heartbeat: 2026-12-28 02:10 UTC
by: vVkJCTEB
outputs: claude/by-hand-update-repeated 957833509, PR 1087; mutants claude/by-hand-update-repeated-mutant-order 80fe7c252, -mutant-page ae63c195e

## Plan

Decides: whether `deploy/BY-HAND.md` §Update can fail on a download and be typed again with the server untouched.
1. Show both faults with the block as it is: a new by-hand cell, `download-fails` (this page's set-up, no browser),
   whose first try at the raw host's profile download answers as curl does on a 503 (exit 22, file untouched:
   measured with curl 8.5.0 against a local 503); the block typed as a person would (`set +e`), then the server's
   state read (same container, same image, link, no `-previous`), then the whole block again.
2. The simplest form: the update one `&&` chain; the server image, `page` and the profile (to a `.next` file,
   moved into place) all before `docker stop`; `page` starting from nothing for its commit (its leftover container
   and folder removed), so a second run meets nothing it made. The page says a failure before the stop leaves the
   server as it was (run the block again, not the way back).
3. Run the whole matrix on it: green. Mutate (the profile download back after `docker stop`; `page` without its
   clean start): the new cell goes red. Raw rows in `docs/queue/BY-HAND-UPDATE-REPEATED/`.
4. §What the proof ran names the new cell and that the proof runs `SERVER_FLAGS` as each cell sets it
   (`--congestion bbr` in one; `bbr-bound` only in DEPLOY-BY-HAND-AGAIN's copy): wording fixed.
The workflow's trigger is pointed at this branch for the runs and restored in the last commit.

## Resume

2026-12-28 02:08 UTC: cf9b04a63 run 52205914949 all 11 green; mutants 80fe7c252, ae63c195e red; raw rows 74c716a4d; evidence and trigger restore committed; next: gate (running), draft PR into claude/release-v0, append fix rows (NEW-MACHINE update, the other site's one miss), done
2026-12-28 01:57 UTC: 98a243702 run 52204511224 showed both faults (raw rows 39e92dc8d on the ledger); cf9b04a63 pushed: the new block; next: read its by-hand run (all cells), then the mutants
2026-12-28 01:45 UTC: 98a243702 pushed: the download-fails cell on the old block (to show both faults); next: read its by-hand run, then the new block in deploy/BY-HAND.md
2026-12-28 01:42 UTC: claimed. Next: the brief.

## Result

**Done: draft PR 1087 into `claude/release-v0`, `claude/by-hand-update-repeated` `957833509`.** Evidence: `docs/design/deploy-from-zero/server-alone.md` §An update that fails on a download; raw rows `docs/queue/BY-HAND-UPDATE-REPEATED/` (`74c716a4d`).
1. *Measured*, both faults shown first (run 52204511224, the block as it was, new cell `download-fails`): after the failed profile download the block went on, stopped the server and started `NEW` under the old profile, and its check passed. Typed again, `docker cp` refused the folder's `wt` link, and the server was stopped and not restarted.
2. *Changed*: §Update is one `&&` command. The server image, `page` and the profile (to `.next`, then moved) all come before `docker stop`. `page` starts its commit's folder from nothing. The page says that a failure before the stop is fixed by typing the block again, not by the way back.
3. *Measured*, run 52205914949: all eleven cells green. The failed pass stopped at the download and left the server, link and profile as they were; typed again, it passed. 4.1–4.3 s from `docker stop` to `healthy`.
4. Mutants red: the download after `docker stop` (`80fe7c252`, run 52205985195); `page` without its clean start (`ae63c195e`, run 52205988907).
5. §What the proof ran names the new cell, and `SERVER_FLAGS` per cell, `bbr-bound` included (run 52201535650's copy).
6. Appended rows, each with its review: NEW-MACHINE-UPDATE-STOPS-ON-FAILURE (*read*: `NEW-MACHINE.md` §Update has the same fault class), and BY-HAND-OTHER-SITE-MISS-CAUSE (one `000` probe of 850 on the old run's `listen-http2-bbr` during the way back; it did not recur).
Limits: GitHub runners, loopback, one run each. The 503 comes from a shell-function stand-in for curl, matched to curl 8.5.0's behaviour measured locally. Gate: `scripts/gate.sh` cannot run here (no `wasm-pack`, `gate.log`). The comment budget, unset settings, line-doc size and link check were run by hand, all green apart from 3 pre-existing missing links. CI's gate did not run.
**For the owner:** before this change, if a download failed partway through a by-hand update, the server was restarted on the wrong security profile. Typing the update again then left it stopped. Now nothing stops until every download has worked, and a failed update can simply be typed again.
