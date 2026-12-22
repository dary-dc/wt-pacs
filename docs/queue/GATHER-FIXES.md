state: done
started: 2026-12-22 22:11 UTC
heartbeat: 2026-12-22 23:36 UTC
by: LEAW3y64
outputs: claude/release-gather-fixes 0131c725e, draft PR 679

## Resume

2026-12-22 23:10 UTC: CI gate on 0131c725e: every step to server tests passed; one timing test (an_ask_finishes_ahead_of_the_fill_queued_before_it, frame order under load) failed once on the runner, passes 4/4 full-suite and 6/6 alone here; failed job re-run once (run 51190757007). If it fails again: investigate against claude/release-v0.
2026-12-22 22:54 UTC: CI gate on 7694681e7 failed at the personal-path check (runner paths in 603/633 rows, 668's dark-first.txt, two emulator workflows): left at their reviewed commits in 0131c725e, pages pointing there (as 55da266aa did). Local checks through the repo/deploy/lab/server steps pass. Waiting on CI's gate on 0131c725e.
2026-12-22 22:41 UTC: CI gate on d03961fde failed at the line-doc size step (fail-fast) and the deploy job at lab/http3-get's manifest: fixed in 7694681e7 (Containerfile copies it; four line docs trimmed). Waiting on CI's gate on 7694681e7, PR 679 open.
2026-12-22 22:33 UTC: Draft PR 679 opened (claude/release-gather-fixes d03961fde into claude/release-v0). Waiting on CI gate run 51187133962; then ledger.py done.
2026-12-22 22:31 UTC: Tip d03961fde pushed: all merges, file sets of 603 633 657, a fix to 629's test for 637's drive (series-server tests pass in three feature sets), line docs. Local gate stops at its prerequisites (no WASM client build here; installing is not allowed): CI's gate on d03961fde is the check. Next: wait for CI's gate run on d03961fde, then the draft PR into claude/release-v0 and ledger.py done.
2026-12-22 22:28 UTC: All merges and file sets in at 7d564d6a4 (637 added: its fix review done 22:5x). 648 left out (a plan whose run needs server levers). Running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/GATHER-FIXES/gate.log; then line docs, draft PR, CI's gate on the push.
2026-12-22 22:26 UTC: Studies merged to d08360691: 615 631 651 655 waste-disk 656 661 626 628 (lab conflicts composed, tests pass, named in each merge). Next: 625 653 630; files of 603 633 648 657; line docs; gate --brief; draft PR.
2026-12-22 22:23 UTC: Product merges done to e41dee26a: + 640 642 666 670 638 641 665 635 668 647 (no web-base-check.yml). Code conflicts composed: serveKept (642 guard + 652 owed), fail() (636 wakeIfQuiet + 668 watch). Next: the studies (615 631 651 655 waste-disk 656 661 626 628 625 653 630; files from 603 633 648 657), line docs, gate --brief, draft PR.
2026-12-22 22:18 UTC: List pushed (ledger 059925fc3). Merged on claude/release-gather-fixes to fcb29dc54: 644 622 650 629 waste-decode 652 645 643 639 636 659 649 634 662 660 (conflicts named in each merge's message). Next: 640, 642/666/670, 638, 641, 647 (drop web-base-check.yml), 665, 635, 668; then the studies; then line docs, gate, draft PR into claude/release-v0.
2026-12-22 22:13 UTC: claude/release-gather-fixes from claude/release-v0 524e57ed0, PR 644 merged first (a5427fdc3). Classifying 46 candidates (scratch list); next: the list in docs/queue/GATHER-FIXES/list.md, then merges in stack order.
2026-12-22 22:12 UTC: Claimed 22:12. Next: the list of candidate PRs (reviews ending ready to merge, not in claude/release-v0) to docs/queue/GATHER-FIXES/list.md, then claude/release-gather-fixes from claude/release-v0, IMAGE-PUSH-RETRY first.
2026-12-22 22:11 UTC: claimed. Next: the brief.

## Result

Done: `claude/release-gather-fixes` `0131c725e`, draft PR 679 into `claude/release-v0`. CI's gate and deploy pass on it (run 51190757007; on the first attempt, the timing test `an_ask_finishes_ahead_of_the_fill_queued_before_it` failed once and passed when the job was re-run).
The list, with why each PR is in or out: `docs/queue/GATHER-FIXES/list.md`. Each merge is `--no-ff` at its reviewed commit, #644 first. Every conflict is named in its merge message.
In (product): 622, 650, 629, 652 (with waste-decode), 645, 643, 639, 636, 659, 649, 634, 662, 660, 640, 642, 666, 670, 638, 641, 647 (without its one-run check), 665, 635, 668, 637.
In (studies, documents and lab tools): 615, 631, 651, 655, waste-disk, 656, 661, 626, 628, 625, 653, 630. Taken as files, without their code: 603 and 633 (the server's lab-get path), and 657 (the compiler pin it did not adopt).
Out: 632, 654 and 664 (which stop on a jump), and 658 and 667, which hold that stop; 646 (its page did not adopt it; idleDecoderMs); 669 (the C ABI decoder); 663 (not ready); 648 (a plan whose runs need server levers).
Two code conflicts were composed. In serveKept, 642's guard sits beside 652's rule for frames awaiting their ack. fail() calls both 636's wake and 668's watch. The client tests pass.
Gather commits: 629's test passes a Planner, as 637's drive now takes. The image copies lab/http3-get, which 628 made a workspace member. Four line docs are trimmed under their size limit. Rows that record a runner's path stay at their reviewed commits, and each page that cites them points there.
Not run here: the full local gate. It stops at the WASM prerequisite, and installing is not allowed; CI's gate is the check.
For the owner, in plain words: every reviewed fix and study from the 12-22 queue is now in one branch that passes CI. Merging that one PR brings them into the release. Left out and waiting for you: which stop on a jump (and the two PRs built on it), the idle-decoder settings, and the C ABI decoder. #638 (no copy on a cache write) is in, but its page leaves you free to revert it.
