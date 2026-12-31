state: done
started: 2026-12-31 02:39 UTC
heartbeat: 2026-12-31 02:42 UTC
by: mv1hhgtb
outputs: claude/work-ledger, a01b340d48 (findings), client line; no PR

## Plan

Decided: a blind review of LIST-IN-THEORY-FIX (by 3xNgMjS1; this session wrote none of it). Reading and arithmetic only; ORDERED-LIST-TRIAL's rows not opened.
(1) Diff `docs/queue/LIST-IN-THEORY/` from the fix's parent to its last commit (7c3607cbb1..e691da8476 and its parent): every hunk traced to B1, B2 or m1–m5 of `LIST-IN-THEORY-REVIEW/findings.md`; anything else is a finding.
(2) Each finding checked closed against its source (the findings' text, the spec `LIST-DESIGN/page.md`, the formulas of §1–§5), each changed figure recomputed by hand.
(3) `regions.py` rerun, its output diffed against the pushed `regions.txt`; one mutant of the m1 and m2 changes to see the table move.
Ends "holds" or blocked for the owner, with findings in `docs/queue/LIST-IN-THEORY-FIX-REVIEW/findings.md`.

## Resume

2026-12-31 02:41 UTC: 2026-12-31 02:41 UTC: diff read, regions.py rerun identical, two mutants move it; found M1 (L/t_r ceiling ignored by 'every link'). Next: findings.md in docs/queue/LIST-IN-THEORY-FIX-REVIEW/, then done
2026-12-31 02:39 UTC: claimed. Next: the brief.

## Result

Holds. Blind review of LIST-IN-THEORY-FIX (773264df0f, 7c3607cbb1, 8c24fcf0ae): B1, B2 and m1–m5 closed against their sources; every page hunk is one of them, §8 or the dated note; nothing else changed. ORDERED-LIST-TRIAL's rows and the model pages not opened.
B1: §7 quotes spec §9 verbatim, says the design fails it by theory on the jump from rest while the window fills, (F/2 + L) ÷ R on every link, the finish rule costed against the baseline A9 corrects; the choice put to the owner. B2: W = 10 MB derived from "no more memory than today"; 351 Mbit/s at 200 ms, 14 vs 18 GB, P5 0 at 10 MB, recomputed.
regions.py rerun (-I): identical to regions.txt; mutants reverting m1 and m2 change 33 and 15 lines. §8's arithmetic recomputed, all right.
M1 (minor, introduced by B2's text): "as fast as today on every link" at 10 MB forgets the page's own L ÷ t_r ceiling, 524 Mbit/s (t_r = 1 ms assumed): opening fill of 15 × 2 MB at 1 000 Mbit/s, 10–50 ms, the list 0.47–0.51 s against today's 0.25–0.33 s (derived). W = 10 MB still stands; corrected proposed line 3 in the findings. n1: §3's Cubic row summary omits a few cells (wording). No fix row: the brief ends holds or blocked.
Fixtures and limits: the page's own (5–1 000 Mbit/s, 10–200 ms, 50 KB–5 MB, a ≤ 25 ms, t_r 1 ms assumed, D = 15, no loss, no disk or decode).
For the owner: the fix does what the review asked. The page now says plainly that by the theory the list fails your test on one gesture (a jump while the screen fills costs about half a picture, 0.43 s for 2 MB on 20 Mbit/s) and leaves you the choice: accept it and write it into the test, or let the newest wish overtake the picture being sent. It picks today's 10 MB for W because that costs no more memory than today. Every number checks. One sentence overreaches: on a gigabit short link the list's 64 KB-per-millisecond refill caps it near 524 Mbit/s, so it is not as fast as today there; the spec already says that case needs reading ahead or a larger L.
Owner decision (from the page, unchanged): keep finishing and amend §9, or let the newest list's first frame pass; and whether a W under 10 MB is worth a shorter Cubic queue.
