state: done
started: 2026-11-30 18:05 UTC
heartbeat: 2026-12-01 00:45 UTC
by: RymxwMDY
outputs: claude/phone-run-2 at 1718fdf9 (from 15d7260e; merge of claude/eval-release 66abb939); round-2.md
  §Round 2 on 2026-12-01; lab/devices round-view.js, desktop_adb.sh, round_read.py, round_size.py; logs in
  docs/queue/PHONE-ROUND-2-READY/; no PR
## Resume
Done. Next row: PHONE-ROUND-2-READY-REVIEW (blind), then VIEW-DECISION (the owner's, local, 2026-12-01).
## Result
claude/phone-run-2 1718fdf9: round-2.md §Round 2 on 2026-12-01 holds the cells, the rule and the commands.
(1) eval-release merged (66abb939): the round runs the release's views; beyond it only PR 378's re-ask and lab seams.
(2) R-B1 closed: cell M's steps from the frames a fill holds; at budgets 19 and 6 of 20 every load holds 16, ok.
(3) Cell D: cell 3 on the laptop's Chrome, a fresh profile per load (desktop_adb.sh). (6) 32 pairs for 3 and D, 16
for W (drags during the fill), sized from round 1's spread; every load times the view's own thread per phase.
(4) The rule, before the run: each measure's worker − page interval against a smallest difference that matters;
round_read.py applies it (round 1 reproduced). (5) --round2, --desktop dry runs hold every claim; gate passes but the
decoders' rebuild (Docker Hub 429). (7) Commands from any state to pushed rows and the read; about 2 h 30 min.
Limits: synthetic pair, headless Chromium, no phone, no GPU; the phone taking a synthetic drag is untried.
Owner, before the run: yes to the rule (16.7 ms; 1 frame in 100; the guards a tenth of round 1's page median, an
assumption; a full tie keeps the page view, the default).
For the owner: the 2026-12-01 run is ready. The phone runs 104 loads untouched (about 75 minutes), then the laptop runs
the same comparison in its own Chrome (about 55 minutes); one script then prints which view the numbers pick, by a
rule fixed today: a difference under one screen refresh, or one dropped frame in a hundred, is a tie, and a tie
everywhere keeps today's default view.
