state: done
started: 2026-12-23 04:56 UTC
heartbeat: 2026-12-23 05:03 UTC
by: 3PB5pwxJ
outputs: claude/work-ledger docs/queue/APP-OPTIONS-REVIEW/findings.md; fix rows APP-OPTIONS-FIX(-REVIEW); PR 707 not merged

## Plan

Decided: a blind review of APP-OPTIONS (claude/app-options b819f90fe, PR 707) against its brief (five plan parts, the one table, the owner's choices), CLAUDE.md and the queue's standing rules; not merged.
Check, simplest first: (1) every brief part present and in order; (2) sources: a sample of quotes matched against the fetched pages, each eliminating or deciding claim checked in full; theory, derived, measured labelled; (3) the module line counts recomputed at 67bb35c3d; (4) the October claims' holds/re-open/moot marks read against their pages, the October plan unedited but one pointer; (5) three advocates (web view, React Native, full Rust), each a subagent that wrote none of it, argue their option is below its best on the page; (6) the trials the page fixes read against APP-TRIAL-REACT-NATIVE and APP-TRIAL-NO-SOCKET; (7) gate's link and line-doc size steps on the branch merged onto its target in a scratch tree.
Output: docs/queue/APP-OPTIONS-REVIEW/findings.md on this branch; blockers append their fix row and its review to the queue file; ends "ready to merge: branch, commit" or the fix rows.

## Resume

2026-12-23 04:59 UTC: 2026-12-23 05:12 UTC: own checks done (module counts hold, O37-O45 quotes hold, links/line-doc size/comment budget green, candidate: B1 the 1.6-2.7 s bar is a lab page's stand-in given as the browser's wait); three advocates running; next: findings.md on claude/work-ledger, fix rows if blockers
2026-12-23 04:57 UTC: 2026-12-23 05:02 UTC: plan pushed; page read (claude/app-options b819f90fe, worktree /tmp/wt-app); next: three advocate subagents (web view, React Native, full Rust) + own checks of sources, module counts, October marks; findings to docs/queue/APP-OPTIONS-REVIEW/findings.md
2026-12-23 04:56 UTC: claimed. Next: the brief.

## Result

Blind review of claude/app-options b819f90fe (PR 707). Advocates for the web view, React Native and full Rust each fetched their sources; nothing built or run. Not merged.
Four blockers. Fix rows APP-OPTIONS-FIX and APP-OPTIONS-FIX-REVIEW appended. Findings: docs/queue/APP-OPTIONS-REVIEW/findings.md.
B1: the "browser's wait" of 1.6-2.7 s (§1 and owner choice 1) is a lab page asking one frame at a time. That is a stand-in, which the queue's rules forbid quoting as the reader's wait.
B2: missing option, the shipped client unchanged in the web view over its own WebTransport, re-dialling. WebTransport has no flag in Blink, and WebKit trunk enables it by default (theory from source). The Trusted Web Activity is also dropped.
B3: Slint's iOS "tech-preview" dates from 2025; its current guide names iOS plainly. What client/native keeps is undercounted (the plan, a winit window), and full Rust gets no goal and no trial.
B4: trial 2 runs downloader.js "as it is" while saying frames never enter JS; downloader.js carries the bytes. "As they are" needs Metro's transpile.
Majors M1-M7: the repo's own local-link-cost.md shows the Android scheme body streams; the O4/O5 contradiction is overstated; copies are not counted like for like; the measured quinn migration evidence is not cited; Expo's streaming fetch, Worklets worker runtimes and JSI ArrayBuffer are missed; the stores row is wrong for the no-web-view columns. Ten minors.
Checks: §3 counts recomputed and they hold (2 484 and 3 368). Sampled quotes match, except one word in O10. Links, line-doc size and comment budget are green on the merged tree. O31, O34 and O35 not verifiable (GitHub refused by proxy). The line doc on claude/app-options is left to the fix row, since a review does not push that branch.
In plain words: the survey's structure and arithmetic are sound, but it leaves out the cheapest app (today's viewer in the phone's web view, reconnecting as the browser does). It also quotes a test page's worst case as the browser's wait, rates the all-Rust route on a stale status and an undercount, and gives the React Native trial a self-contradicting spec. Each is fixed in place; nothing is ruled out.
Owner: whether the APP-TRIAL-* rows, due from 05:00, should wait for APP-OPTIONS-FIX-REVIEW. As written, they start from this review.
