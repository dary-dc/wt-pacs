state: done
started: 2027-01-02 12:28 UTC
heartbeat: 2027-01-02 12:44 UTC
by: QPd5zDLm
outputs: docs/queue/BBR-OVER-A-SHORT-QUEUE-REVIEW/findings.md on claude/work-ledger; BBR-OVER-A-SHORT-QUEUE-FIX and its review appended
## Plan

Blind review (§Reviews of queue-measure-2026-12-22.md) of BBR-OVER-A-SHORT-QUEUE: page.md on the ledger, claude/bbr-bound-delivered 6c9a782fb4, PR 1117.
1. The brief's asks answered: window against R x m + B at r40 and r150, PR 1108's 2 R x m, cost by gesture and frame size, the simplest fix or why none; option (a) argued from data.
2. Sources: every quoted line of draft-04 and quinn checked against the text; the public queue figures traced to their source.
3. Numbers recomputed from the rows (drops.txt, model.tsv, steps.txt) with the row's scripts.
4. Code: the diff read against the brief (nothing outside it), server tests rerun, the new test fails on the parent, the 3 mutants redone, a simpler form looked for.
5. Ends "holds" or fix rows (each with its review) appended to queue-list-2026-12-30.md; not merged.

## Resume

2027-01-02 12:31 UTC: drops.txt, steps.txt recomputed from the trials' rows: identical; draft-04 and quinn-proto 0.11.19 quotes verbatim; model.tsv read: fix lowers r150 0-2 s use (n 0.718->0.677). Running: server tests in /tmp/fix, run.sh into scratchpad. Next: mutants, findings.md
2027-01-02 12:29 UTC: plan pushed; quotes of draft-04 checked verbatim. Next: server tests and mutants on claude/bbr-bound-delivered (worktree /tmp/fix), the model rerun (run.sh), drops/steps recomputed
2027-01-02 12:28 UTC: claimed. Next: the brief.

## Result

Done: **fix rows**. BBR-OVER-A-SHORT-QUEUE reviewed blind at `claude/bbr-bound-delivered` 6c9a782fb4 (PR 1117) and its ledger page; nothing merged, nothing run on a link.
Holds: `drops.txt` and `steps.txt` recomputed byte-identical from the two trials' rows; `run.sh` rerun from scratch, 664 rows identical to `model.tsv`; the draft-04 and quinn-proto 0.11.19 quotes verbatim; tests 8/8, M1–M3 redone and a new M4 killed; the diff stays in the brief and merges onto `claude/ordered-list-only`'s tip.
B1: the fix is said to cost nothing; its own model rows show r150's first 2 s use 0.718 → 0.677 with PR 1108 (≈ 80 ms of link time, derived) and r40's loss 5.0 → 11 % with the sampler that ships, against gains at r150 only, the link the page rules a tail.
m1: the draft's rule is Startup's; in ProbeBW the draft uses `RS.tx_in_flight` (§5.5.10.2, quoted). m2–m4: §2's ranges drop cells (today's SMALL, D, r40's late drops, the reader's cost −242 to +267 ms). m5: the line doc's trim drops two facts.
Pre-existing, owned elsewhere: `a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank` fails 3 of 5 on the parent too.
BBR-OVER-A-SHORT-QUEUE-FIX (words only) and its review appended: `docs/queue/BBR-OVER-A-SHORT-QUEUE-REVIEW/findings.md`.
Fixtures: the author's (Python relay, 20 Mbit/s tail drop, headless Chromium, one container; model at MTU 1 200, no random loss); this review reran scripts and tests in one cloud container, no gate, no relay, no phone.
For the owner: the rows and the simulation check out, but the change is not free: in the simulation it makes the slow far link's first two seconds a little slower, and with the bandwidth estimate we ship today it doubles the losses on the common 40 ms link. It only helps on the link we agreed is rare. Whether to keep it at all, or only together with PR 1108, is yours; the fix row corrects the write-up so it says this.
