# E-LOSS-J1-TAIL-TRACE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/one-downloader-trial` at `a7a7cad43` (draft PR 771, into
`claude/one-connection-trial`), against `docs/queue/E-LOSS-J1-TAIL-TRACE-REVIEW/findings.md` and the reviewed `c355f10b1`.
Nothing rerun: every figure below is derived from the committed rows. `press.py` rerun on the two rows files gives the
committed `rows/press.txt` line for line (`press-recomputed.txt` beside this file).

## Closed against the findings

* **B1 closed.** `recount-1224.jsonl`, LOSS XJ, split at 1.2 s (derived here): E 48, 29 at 0.623-0.980 s, 19 at
  1.230-2.225 s; PRS 48 of 48 at 0.674-1.160 s. The page carries these in §The recount's result, §E's LOSS J1 tail traced's
  *Why* and §For the owner, each marked *corrected 2026-12-24* with what it first read. "No later on the lossy one" is now
  "not decided (0.02 s sooner than the pause, between 0.07 s sooner and 0.12 s later)": `recount-1224-rule.txt` line 11,
  `LOSS xMs vs PR: ... Δ -20 [-70, 116]`. No old tail figure ("a third", "1.4-1.8") is left outside the correction notes.
* **M1 closed.** From `press.txt` (derived here): the 16 E and ES visits with J1 over 1.2 s, the two late-ask visits aside
  (E check round 7, no press read; ES check round 10, cwnd at the press 0.12 MB), have a cwnd at the exact frame's write of
  0.441-0.978 MB; the 17 others 0.319-0.450 MB; at the jump 0.963-1.474 times the press's; 19-277 lost between. PRS's 14
  visits losing over 400 on the view connection: cwnd at the jump 0.490-1.106 MB. All as the page states; the theory clause
  is labelled. The old sentence is quoted as corrected, in place.
* **M2 closed.** PRS's counts are named as its view connection's in §The trace's result and §The check's result; its exact
  connection: at most 40 lost over the jump, cwnd 0.247 MB in every PRS visit (`press.txt`).
* **m1 closed** (both headings without row names); **n1 closed** (one clause).

## Nothing else changed

`git diff c355f10b1 a7a7cad43`: the page (56 lines), `docs/lines/transport.md` (one line), `lab/one-bundle/README.md`
(one line for `press.py`), `press.py`, `rows/press.txt`. No product code, no run. `design.md`'s line does not move and is
untouched. Merged onto `claude/one-connection-trial` in a scratch tree: the known `transport.md` conflict (the branch's line
taken), line docs at most 12 283 bytes (within 12 288); comment budget ok; no personal path; `check_links.py` 3 unresolved,
the same 3 on `claude/one-connection-trial` alone (`docs/av1/queue.md`, `docs/cloud-queue.md` twice), none from this branch.
The full gate not run (docs and one lab script).

## Minors (for the row that gathers them; no fix row)

* m1. "About twice what the path holds" (the verdict) and "up to about twice" (§For the owner, new in this fix) understate
  the rows: the cwnd at the jump under `bbr` reaches 1.16 MB (E) and 1.11 MB (PRS), about 2.9 times the path's 0.4 MB
  (derived from `press.txt`). "Up to about three times" would be true.
* n1. §The check's result says "E's 6" bursts where it means E's visits over 1.2 s (6, the late-ask visit aside); E's check
  visits losing over 380 are 7, which is what the verdict's "16 of 23" counts.

## Verdict

B1, M1, M2 closed; each corrected figure recomputed from the rows and found as written; nothing outside the brief changed.
One minor and one nit, both wording. Not merged here (the row says "not merged").

ready to merge: claude/one-downloader-trial, a7a7cad43

Fixtures and limits: as the page's: one 4-vCPU cloud container, headless Chromium, software decode, the link relay's LOSS
form, `dbts_b1`, 12 uncounted visits an arm a run (the recount's 48 counted); container times between interleaved arms,
never a reader's wait; no phone. This review reran no visit.
