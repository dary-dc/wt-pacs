state: done
started: 2026-12-23 13:13 UTC
heartbeat: 2026-12-23 13:20 UTC
by: 2PN5hqDw
outputs: findings docs/queue/DEPLOY-FROM-ZERO-REVIEW/findings.md (ace08f6d8) on claude/work-ledger; PR 740 not merged; DEPLOY-FROM-ZERO-FIX and its review appended

## Plan

*Decides:* whether `docs/design/deploy-from-zero.md` (PR 740, `fcdca3a34`) answers its brief soundly, or which fix rows it needs. A reading reviewed; nothing built.
(1) The page against its brief's five parts, item by item: each present, traced, labelled measured, derived, source or theory.
(2) Its counts and quotes rechecked at `claude/deploy-from-zero` against `deploy/`, CI runs and the evidence it cites (sampled, then every number it rests a recommendation on).
(3) Advocates, each from the reviewer's own reading, not the page's: today's deployment; A one binary; B that binary under systemd; C one container; D two containers trimmed. Each states the best case for its option and where the page under-sells it (an arm below its best).
(4) The removals' proofs of non-use rechecked by grep.
Ends `done` with "ready to merge: claude/deploy-from-zero, <commit>" (not merged, by the row) or appends fix rows and their reviews.
Output: `docs/queue/DEPLOY-FROM-ZERO-REVIEW/findings.md` on `claude/work-ledger`.

## Resume

2026-12-23 13:15 UTC: page's 840-line sum, consumer.js:245, exact/WS proofs rechecked; wtransport 0.7.2 read: a GET is stopped in its driver (driver/mod.rs:608-614), A's open question settled; 4 advocate subagents (today, A, B, C+D) running; next: findings.md
2026-12-23 13:14 UTC: plan pushed dd97bb7c7; reading PR 740 at fcdca3a34 (worktree /tmp/dfz); advocates for today, A, B, C, D being run; next: findings.md in docs/queue/DEPLOY-FROM-ZERO-REVIEW/
2026-12-23 13:13 UTC: claimed. Next: the brief.

## Result

Blind review of PR 740 (`claude/deploy-from-zero` `fcdca3a34`), with advocates for today, A, B, C and D. Not ready to merge; nothing merged. Findings: `docs/queue/DEPLOY-FROM-ZERO-REVIEW/findings.md`. DEPLOY-FROM-ZERO-FIX and its review appended.
B1: A's one unknown is settled from source. Stock `wtransport` 0.7.2 resets any non-CONNECT request in its driver with H3_REQUEST_REJECTED (`driver/mod.rs:608-614`), so it cannot serve the page. A second HTTP/3 stack cannot sit beside it on one connection, and would mean replacing it. The cheap route the page misses is a second patch to the crate the repository already patches.
B2: B with today's nginx (two systemd units, no Docker, no product code, D's first-visit gains) gets one clause and is never weighed against D. The page also under-sells B: a static musl build worked (as the advocate reported, not rerun), and a systemd restarter could close H13.
M1: D's lines are about 770-790, not 700. Its added steps go uncounted: a UDP 443 rule, the HTTPS record, and no HTTP/3 check. M2: C needs no supervisor, so the set-aside reason is wrong although the verdict stands. M3: A's HTTP work is overstated (the client sends no Range, and the TCP listener exists), and the no-restart reload is credited to A alone when any option could have it.
The page's counts of today hold: the 840-line sum, the isolation guard and the proofs of non-use. There are seven minors on file and step counts.
For the owner, in plain words: the reading is careful about today. It leans toward a single server program without knowing whether the library underneath can serve ordinary web pages. It cannot as it stands, though a small change to it likely can. It also skips the simplest middle way: today's two programs run as plain services, without containers. The fix row adds both before you choose.
