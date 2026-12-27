state: done
started: 2026-12-27 02:10 UTC
heartbeat: 2026-12-27 02:16 UTC
by: C4pn9xNF
outputs: claude/work-ledger, 6db78bf58 (table), b39231494 (line); no PR

## Resume

2026-12-27 02:11 UTC: Read findings, table.py, the 17 none keeps' status files; next: table.py condition rule (B1), owners for none keeps (B2), m1-m3 lines, rerun, rewrite table.md in /tmp/wt-ledger
2026-12-27 02:10 UTC: claimed. Next: the brief.

## Result

Done: `docs/queue/OPEN-PRS-AFTER-GATHER-13/table.md` rewritten in place on the ledger (6db78bf58); checks in `docs/queue/OPEN-PRS-AFTER-GATHER-13-FIX/checks.md`. Closes, deletes, merges nothing.
B1 (measured): `table.py` keeps a "close when/once/with X" in *Close now* only when each PR X names is merged (854, 861, by the API) or itself listed to close (632/654/664 together, 695 with 694), or X is the owner's word (400, 495 to 501); else *Keep* with that step. 739, 744, 775 now kept until #785 is decided. Mutant (the loop cut) puts them back.
B2: the seventeen "none" keeps each have a step and an owner, from their status files: 405, 408, 409, 436, 526 and 857 the owner (archive on the branch and close; 857 after 0-RTT in or out); 879/884 and 907/934 the owner's open question first; 880, 882, 897, 900, 925, 967, 982 a gather row the coordinator has not yet appended. Also: 13 carried keeps whose step named no one got an owner (388, 389, 505, 513, 522, 648, 702, 732, 754, 764, 767, 809, 856).
m1: the snapshot is now 406 PRs (02:15 UTC): six new (1043 to 1048) and eight moved each have a line. m2: the close note says 999 must be merged by a merge commit. m3: 886, 936 wait for a gather row the coordinator appends (none names them).
Beyond the brief's named lines, by the method's own rule (a step that has happened): RELEASE-GATHER-14 is done, so 998, 1020, 1025, 1026, 1029, 1030, 1032, 1034 to 1037 become "close once 1044 is merged"; STUDY-PAGES-GATHER carried only three pages (524, 794, 876), so the twelve others' step says it left them out.
Rerun: `anc.py` gives close now 54 ancestors of the release + 103 on a reason, 45 ancestors of gather 13 only. Lists 157 / 45 / 147 / 57, disjoint, 406.
Fixtures and limits: the GitHub REST API and git, read in one cloud container at 02:10 to 02:16 UTC; the shares are text matches; a carried verdict is not re-checked past its ancestry; "reviewed" is a status file's Result.
For the owner, in plain words: the list of PRs you can close with one word no longer includes three that are still waiting on an undecided change, and every PR to keep now says what it waits for and who moves it. Ten studies wait on a small gather row the coordinator has not written yet; six wait on your yes to archive them on their branches. Owner decision: archive and close 405, 408, 409, 436, 526 (and 857 if 0-RTT is out)?
