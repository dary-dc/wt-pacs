state: done
started: 2026-12-01T13:15Z
heartbeat: 2026-12-02T02:40Z
by: e505cb1a
outputs: claude/phone-run-2 daa20567d (the phone's rows), a733fb701 (cell D's rows and read.txt), 44b7a8de3 (round_read.py under the owner's m1, read-guard-tie.txt), 4b7f4566d (lab/devices/README.md, docs/lines/client.md §Devices)
## Resume
Decided 2026-12-02 02:40 UTC by the coordinator under Amendment 2 ("one view is picked for Friday", by the
evidence): **the view worker, phone and desktop**, as both reads give it. The page view is removed by
SIMPLIFY-BUILD-VIEW, its last commit tagged `view/page-last`. The owner may overrule on Thursday.
Round 2 ran 2026-12-01/02 by round-2.md §The owner's commands, from a local worktree; the laptop's tool differences
(adb, Node and openssl in podman, Chrome as a Flatpak, the firewall by hand) in lab/devices/README.md §The round.
Done: every step 0-6, the rows and both reads pushed. Blocked on the owner's word: the decision is the owner's
(row marked the owner's). When the owner gives it, set state done with the view chosen; SIMPLIFY-BUILD-VIEW waits on it.
## Result
* Phone: 122 of 122 loads ok (cells 3, W, M, S); desktop cell D: 64 of 64 ok, painted on the GPU. Android killed
  cell M's renderer twice (after loads 99 and 102, the phone 9.3 and 7.7 GB into swap); restarted with --from, no
  load lost, loads 100-103 on fresh renderers.
* read.txt (the rule as written): busy cine worker better on the phone (worker - page -6 frames of 100, [-9, -6])
  and the desktop (-5.5, [-6, -4]); every other judged measure a tie but two guards not decided (the phone's first
  picture; cell W's fill, recorded only). Both devices worker: the view worker, for both.
* read-guard-tie.txt (the owner's m1, a guard the worker wins a tie): the same verdict; cell M's memory in full,
  every pair worker - page -2.1 to -3.9 GB (worker loads ran first on each renderer, so this can miss a worker cost).
* Cell S: coded kept up (9.9 MB/s, 1 frame behind at the fill's end); decoded did not (127 MB/s, 40 behind, 4.2 s
  drain, fill +186 ms on none), as predicted.
* Found, not fixed: firstPicture counts from the navigation, which after a relaunch includes round.py holding /next
  for the gap, so the phone's page median reads 10.5 s; timed as round 1 did it is 638 ms, +0.8 [-12.7, 18.9], a tie.
* In plain words: with the page's thread kept busy, the page view drops about 6 cine frames in 100 and the view
  worker none, on the phone and the laptop alike; everything else is the same within the margins set before the run.
* For the owner: the view. The read gives the view worker, for both.
