state: started
started: 2027-01-02 12:14 UTC
heartbeat: 2027-01-02 12:21 UTC
by: 2ME1zE55
outputs: (none yet)

## Plan
Decided: blind review of `LIST-SMALL-FRAMES/page.md` at `77f529c162` by §Reviews (queue-measure-2026-12-22.md); no run, as the row ran none. Output `docs/queue/LIST-SMALL-FRAMES-REVIEW/findings.md` here.
1. Rows: fetch both trials' jsonl at the commits named; rerun `rows.py` and `fit.py`, diff against `rows.txt`, `fit.txt`; recompute the §1 tables and the r150/r40 drop counts from the rows.
2. Model: at `claude/list-under-way-limit` `c07d784972` rerun unchanged (LIST-TWO-GAINS §6 figures), then with `model.patch`, `small.mjs`, `scan.mjs`; diff against `small-q0/q1.jsonl`, `scan.txt`.
3. Derived figures recomputed by hand (4F/(RTT+F/R), F < R×RTT/4, R×m+B, 100 F bounds).
4. Reads checked in code at the commits named (`downloader.js` ASK_DEPTH, `link.rs` fill_priority/open_uni, `server.rs:2935`, quinn piece freeing); the quiche quotes against the source.
5. Claims inside the fixtures; the grep of docs/app, native, client redone; the appended BBR row's brief checked against the page.
Ends "holds" or fix rows (and their reviews) appended to the queue file.
Checked by: every rerun's diff quoted in findings.md.

## Resume

2027-01-02 12:21 UTC: findings.md, review.py/txt pushed: holds, m1-m6. Next: append LIST-SMALL-FRAMES-FIX and -FIX-REVIEW rows, m4 note in BBR-OVER-A-SHORT-QUEUE's brief, then done.
2027-01-02 12:17 UTC: rows.py, fit.py rerun: identical. Reads and quiche quotes checked. Next: model rerun at c07d784972 (worktree /tmp/wt-model), then findings.md.
2027-01-02 12:15 UTC: plan pushed. Next: refetch trial rows, rerun rows.py/fit.py, model.
2027-01-02 12:14 UTC: claimed. Next: the brief.

## Result
