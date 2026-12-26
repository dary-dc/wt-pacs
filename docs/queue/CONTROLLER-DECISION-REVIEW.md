state: done
started: 2026-12-26 03:07 UTC
heartbeat: 2026-12-26 03:12 UTC
by: dKU72ZHF
outputs: docs/queue/CONTROLLER-DECISION-REVIEW/findings.md on claude/work-ledger 4c9b8dd9b; PR 955 ready to merge at a00a8d076

## Plan

Reviews `docs/queue/CONTROLLER-DECISION/page.md` (ledger `4b061a6d6`) and PR 955 (`claude/controller-decision` `a00a8d076`), blind (by: DiXwutBA, not this session).
Decided: the review's verdict on the page's first line (the release's default) and on PR 955; nothing built or run.
Steps, simplest first: (1) every figure the first line and §3 rest on re-read at its cited page on its branch, and the 2481 run re-read at source (`gh api` on quinn's PR comments, else the page);
(2) the Mathis and fill arithmetic recomputed; (3) an advocate for each option of the first question (`bbr`, `bbr-bound`, quinn BBR + 3101/3102, `cubic-restart`, stock `cubic`, NewReno), each making its best case from the evidence on file, and the page checked against each case;
(4) PR 955's diff read: only `controllers.md` gains, quotes verbatim; (5) K1–K4 checked for a refuting prediction each and within no-phone reach.
Rules it out / blocks: a figure that does not recompute or a source misquoted that moves the first line; an option whose advocate's case the page does not answer.
Checked by: findings.md with each check's command or citation; ends "ready to merge: branch, commit" for PR 955 and the page's verdict, or fix rows appended to the queue file.

## Resume

2026-12-26 03:07 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, blind. Findings: `docs/queue/CONTROLLER-DECISION-REVIEW/findings.md` (ledger `4c9b8dd9b`).
Verdict: the first line stands, so the release should start with `cubic-restart` in place of `bbr`. No option's advocate beats it on the evidence on file: `bbr`, `bbr-bound`, quinn BBR + 3101/3102, stock `cubic`, NewReno.
PR 955: ready to merge: `claude/controller-decision`, `a00a8d076` (docs only, no blocker).
B1: the page's jump at 1 % random loss is ~3.1 s, not ~9.8 s. `controllers.md`'s 5.5 Mbit/s gives that (D); the page used 1.72.
B2: the page leaves out a measured cost. Ranked streams under Cubic made DEEP18's fill after a jump ×1.06–1.12 (`stream-shape.md` §Asks first), the reason ranked streams were adopted only with `bbr`. It must be named in "what gets worse" and added to K1.
m1–m4: 25.5 % is lost in the network, not at the queue; the run's other cells and caveats; `bbr-bound` is excluded by its lifetime filter; NewReno gets one line. m5 is for CONTROLLER-RELEASE-DEFAULT: the `--initial-window-bytes` row.
Re-read at source: the 2481 run (PR page and gist, through a page fetch) and draft-07's six quotes, all matching. The arithmetic was recomputed.
Fix rows appended: CONTROLLER-DECISION-FIX and its review. CONTROLLER-RELEASE-DEFAULT can start now and carries B1's figure and B2's cost.
Limits: theory and sources only; nothing run. The gate stops at its WASM prerequisite here; the link check is unchanged against PR 955's parent. CI did not run. The line doc lives on PR 955's branch, which is not this row's, so it is left to the fix row.
For the owner: the recommendation holds. A jump on a lossy network takes about 3 s under Cubic, not 10. Cubic also makes the download after a jump 6–12 % slower on a slow link with a very deep buffer, which the decision left out. Both are small beside BBR's doubled jump wait and bytes.
