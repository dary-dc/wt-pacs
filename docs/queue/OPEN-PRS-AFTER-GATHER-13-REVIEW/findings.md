# OPEN-PRS-AFTER-GATHER-13-REVIEW: findings

Blind review (§Reviews) of `docs/queue/OPEN-PRS-AFTER-GATHER-13/table.md` and its scripts, 2026-12-27. The reviewer wrote
none of it. Measured by git and the REST API in this container; nothing closed, deleted or merged.

## Rerun (measured)

* `anc.py` (here, written for this review, not `cmp.py`): `git merge-base --is-ancestor` of each listed head (the sha in
  `open.json`) against `f85ee6319` and `2c2fc1849`. All 45 of *Close once 999 is merged* are ancestors of `f85ee6319` and
  not of `release-v0`; 43 are into `claude/release-v0`, 950 and 955 into `claude/controllers-by-spec`, as the table says.
  Of *Close now*, 54 heads are ancestors of `release-v0`; the other 106 close on a reason (carried or new), read below.
* The four lists are disjoint and cover the 400 PRs of `open.json` exactly (160 + 45 + 138 + 57).
* The two new *replaced* verdicts hold: 694's carried next was "merge #861; close 694" and 861 is merged into
  `claude/release-v0`; 949 is marked superseded by 945 in `RECONNECT-KEEPS-DEAD-WIFI-REVIEW`, and 945 is kept.
* The fifteen study pages: each path exists at the head named (397's is the directory; `git checkout <head> -- dir`
  only adds, so the release's own `docs/decode/mobile/device-model.md`, absent at 397's head, stays), none is in
  `f85ee6319`, each base name is cited there.
* Since the snapshot (00:35): PRs 1043 to 1046 opened; the heads of 1016 to 1019, 1023, 1029, 1040, 1041 moved.

## Blockers

**B1. Three PRs in *Close now* wait on an undecided PR.** 739, 744 and 775 carry the next step "close when #785 is
decided"; 785 is open and waits on the controller choice T1 (its own row in the table). 703, with the same condition
("with #785 after T1"), is in *Keep*. Cause: `table.py` files a PR in *Close now* when its next step starts with "close",
so a condition after the word is dropped. The paste-ready list would close three PRs before the step their earlier
verdict named. (Nothing is lost by it, the branches stay; but the list does not say what its earlier tables decided.)

**B2. Seventeen PRs in *Keep* have neither next step nor owner** ("none"): 405, 408, 409, 436, 526, 857, 879, 880, 882,
884, 897, 900, 907, 925, 934, 967, 982. The brief asks "keep, with the next step and its owner". Twelve are reviewed
studies not cited by the release (857 to 982; checked: none of their pages' names occurs in `f85ee6319` outside
`docs/queue*`). Six studies of the same class ("study, kept on its branch": 214, 265, 403, 654, 664, 733) are in
*Close now*; the class does not decide the list, the carried next step's wording does.

## Minors

* m1. The four PRs opened since the snapshot and the eight moved are not in the table (outside its 00:35 scope).
* m2. *Close once 999 is merged* holds only if 999 is merged by a merge commit; a squash or rebase marks none merged.
* m3. 886 and 936 ("forgotten", ready) go to "the next gather (coordinator)", but RELEASE-GATHER-14's brief does not
  name them: no row holds them.

Ends with fix rows: OPEN-PRS-AFTER-GATHER-13-FIX and its review. Not ready to merge (a ledger table: nothing to merge).
