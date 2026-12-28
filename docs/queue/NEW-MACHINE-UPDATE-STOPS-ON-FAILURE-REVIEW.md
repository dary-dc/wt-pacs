state: done
started: 2026-12-28 02:56 UTC
heartbeat: 2026-12-28 03:10 UTC
by: HPvwaGJA
outputs: docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE-REVIEW/findings.md (6fcdbd56f); reviewed claude/new-machine-update-stops-on-failure fd5e9f917, PR 1088; review branches claude/new-machine-update-stops-on-failure-review-{old,new,mutant,order}

## Plan

Reviewed: PR 1088, `claude/new-machine-update-stops-on-failure` fd5e9f917, against its brief and PR 1087's form.
1. Read the diff: the `&&` block, the stand-in curl, the cell's checks (`untouched`, the second pass), nothing outside the brief.
2. The stand-in checked here: curl -f -o on a local 503, does the `-o` file stay untouched (exit 22)?
3. Rerun the failing cell alone, from branches of my own off fd5e9f917 (trigger set to each, matrix the one cell): old block (expect red, the
   three findings), new block (expect green), and a mutant of my own (the `&&` after the profile's curl dropped; expect red). Pushed together.
4. The raw rows to `docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE-REVIEW/`; recompute the evidence's claims (1 ms stop after exit 22,
   downtime 6.4 to 8.9 s) from the author's rows.
5. Simpler form looked for; ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-28 02:59 UTC: Pushed review branches off fd5e9f917, the download-fails cell alone: claude/new-machine-update-stops-on-failure-review-{old,new,mutant,order} (old block; new; curl's && dropped, predicted to survive by mv's missing .next; stops before downloads), runs 52213356654, 52213359655, 52213364244, 52213366806. Stand-in checked locally: curl 8.5.0 -f -o on a 503 exits 22, file untouched/not created. Next: read the runs, copy rows to docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE-REVIEW/, recompute the author's figures.
2026-12-28 02:56 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/new-machine-update-stops-on-failure, fd5e9f917 (PR 1088, not merged).
Rerun (*measured*, GitHub's ubuntu-24.04 runner, the download-fails cell alone: x86-64, ufw off, reports 1, no browser; four branches off fd5e9f917 pushed together):
old block (run 52213356654): red with all three findings. The stop came 0.09 ms after the 503, both containers were replaced, and typed again the renames and `docker run` were refused.
New block (run 52213359655): green, the machine as found.
Stops moved before the downloads (run 52213366806): red.
`&&` after curl dropped (run 52213364244): green. The mutant survives because `mv` of the missing `.next` stops the chain (m2, two guards, no fix).
The stand-in checked locally: curl 8.5.0 -f -o on a 503 exits 22 and leaves the file as it was.
Author's figures recomputed from their rows: downtime 6.4 to 8.9 s holds; "1 ms" is really 0.05 ms (m1, wording).
The scratch merge onto claude/release-v0 is clean, with no new link issue. With PR 1087, release.md is at exactly 12 288 bytes (m3). CI on fd5e9f917 is green.
Not run: a partial download, a failed docker pull, a real terminal (as the page says). No line doc changed: a review has no branch of its own.
Rows and findings: docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE-REVIEW/ (findings.md).
For the owner: I checked the fix to the new machine's update again on fresh machines. The old instructions still broke the site when a download failed. The new ones leave everything running and work when typed again. It can be merged.
