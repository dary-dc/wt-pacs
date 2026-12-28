state: done
started: 2026-12-28 02:15 UTC
heartbeat: 2026-12-28 02:53 UTC
by: eNUBQ4tC
outputs: claude/new-machine-update-stops-on-failure fd5e9f917, PR 1088

## Resume

2026-12-28 02:35 UTC: fd5e9f917: CI gate on c95432063 red only at check_links (a backticked ledger path), fixed. Waiting on CI for fd5e9f917, then ledger.py done.
2026-12-28 02:29 UTC: c95432063 pushed, draft PR 1088 into claude/release-v0; line doc done. Waiting on CI's gate for c95432063, then ledger.py done.
2026-12-28 02:26 UTC: 6daf5ace3: evidence section, trigger back to claude/new-machine; run 52209007592 green 4/4. Next: gate --quick --no-browser, line doc, draft PR into claude/release-v0, done.
2026-12-28 02:22 UTC: Runs: old block 52208305684 red (3 findings), new block 52208412909 green 4/4, mutant 52208416768 red; raw rows on the ledger. 46e6d3e4d names the new cell's artifact apart (it collided); its run is next. Then evidence section in docs/design/deploy-from-zero/new-machine.md, trigger back to claude/new-machine, line doc, gate, draft PR into claude/release-v0.
2026-12-28 02:17 UTC: Pushed: 5b812c0b2 (cell, old block), 0e038a1c6 (the && block); mutant branch claude/new-machine-update-stops-on-failure-mutant (mv's && dropped). Next: read the three new-machine runs (gh api actions/runs?branch=<branch>), copy raw rows to docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE/ on the ledger, evidence section, trigger back to claude/new-machine, gate, draft PR into claude/release-v0.
2026-12-28 02:17 UTC: 5b812c0b2 pushed on claude/new-machine-update-stops-on-failure: the download-fails cell, block unchanged (fault first). Next: read its new-machine run (gh api actions/runs?branch=...), then the && block in deploy/NEW-MACHINE.md §Update, run again, then a mutant branch claude/new-machine-update-stops-on-failure-mutant (trigger set to it), evidence in docs/design/deploy-from-zero/new-machine.md, trigger back to claude/new-machine.
2026-12-28 02:15 UTC: claimed. Next: the brief.

## Result

Done. `deploy/NEW-MACHINE.md` §Update now takes the form PR 1087 gave `BY-HAND.md`: one `&&` command, every download before the first `docker stop`, the profile to `.next` then moved, the two containers' stop and rename written out. Draft PR 1088 into `claude/release-v0`, tip `fd5e9f917`.
Proof: a fourth `new-machine.yml` cell whose first raw-host download fails as curl -f does on a 503 (PR 1087's stand-in), typed under `set +e`, then typed again.
*Measured* on GitHub's runners: old block (run 52208305684) red. The stop came 1 ms after curl's exit 22, both containers were replaced from the marked profile still on disk, and the check passed. Typed again, both containers stopped and nothing started. New block (runs 52208412909, 52209007592): 4/4 green, each machine as found. Mutant (`&&` after `mv` dropped, run 52208416768): red.
Evidence: `docs/design/deploy-from-zero/new-machine.md` §The update after a failed download. Raw rows in `docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE/`. The page's downtime range is now 6.4 to 8.9 s.
Not run: a partial download (what `.next` is for, theory), a failed `docker pull`, a real terminal.
Gate: the container stops at the WASM prerequisite. CI's gate on fd5e9f917 is green. With PR 1087, `docs/lines/release.md` is 12 288 bytes, exactly at its limit.
For the owner: when a download failed during an update typed by hand, the old instructions went on anyway. They took the site down and started the new version with the old security profile. Typed a second time, they left both parts stopped. Now the whole update is a single command, so a failed download stops it before anything is touched. It was shown to fail before the change and pass after it.
