state: started
started: 2026-12-28 01:42 UTC
heartbeat: 2026-12-28 02:08 UTC
by: vVkJCTEB
outputs: claude/by-hand-update-repeated cf9b04a631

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
