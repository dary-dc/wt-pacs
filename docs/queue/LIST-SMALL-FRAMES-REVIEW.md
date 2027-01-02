state: done
started: 2027-01-02 12:14 UTC
heartbeat: 2027-01-02 12:21 UTC
by: 2ME1zE55
outputs: claude/work-ledger docs/queue/LIST-SMALL-FRAMES-REVIEW/, no PR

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

Done: fix rows. `docs/queue/LIST-SMALL-FRAMES-REVIEW/findings.md` on the ledger, with its own `review.py` → `review.txt`. This was a blind review of `LIST-SMALL-FRAMES/page.md` at `77f529c162`. No run.
Reruns: `rows.py`, `fit.py`, the unchanged model (r40 T 139, S 162; r150 T 236, S 264) and the patched model (`small-q0/q1.jsonl`, `scan.txt`) all match the page byte for byte. Its tables, overflow counts (585 of 585; 40 of 59), reads, quiche quotes and derived figures also hold.
Verdict: the conclusions hold. L, W and the 64 KiB pieces need nothing for small frames, the list's gain is every frame viewable, and the r150 list jump waits on the relay's drops. The rows' timed `drops` show an episode spanning the jump in 60 of 60 r150 SMALL visits.
Minors: m1, r40 today's rest is 36 ms, not 4–13. m2, today is within 15 %, not 10 %. m3, the idle bound is F < R × RTT ÷ 3, not ÷ 4 (125 KB at r150), in the proposed spec line too. m4, the r150 end-of-visit C is under 621 KB for L2 and L6, so the premise fails for them and is carried into BBR-OVER-A-SHORT-QUEUE's brief (a dated note was added there). m5, today's frames ahead exceed its window on four links, not only r40. m6, `frame-store-owner.md` l. 75 still says askDepth 4 is "Not timed". There are also nits.
Actions: LIST-SMALL-FRAMES-FIX and LIST-SMALL-FRAMES-FIX-REVIEW are appended. No row waits on LIST-SMALL-FRAMES. There is no line doc, because the row has no output branch.
For the owner: the small-images page is right that the design needs no change. Some figures and one explanation on the way were off, and a follow-up row corrects them in place.
