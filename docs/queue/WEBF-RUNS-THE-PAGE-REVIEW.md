state: done
started: 2026-12-26 18:06 UTC
heartbeat: 2026-12-26 18:12 UTC
by: 1Di9Ky8s
outputs: claude/work-ledger 9f1ab7954 (findings, fix rows); reviewed claude/webf-runs-the-page 3a6d489ce, PR 1013

## Plan

Decided: whether `docs/app/evidence/webf-runs-the-page.md` (`claude/webf-runs-the-page` 3a6d489ce, PR 1013, by UGs7d5iZ) holds, read blind.
1. Fetch `webf` 0.24.27 from pub.dev, check its sha256 against the page's prefix.
2. Every P1-P10 cell read again: the Dart lines cited, the names searched in `libwebf.so` and the iOS binaries, both phones.
3. The licence: `LICENSE`'s exception and README's lines quoted in full, compared verbatim.
4. §4's count recomputed from `engine-without-web-view/by-file.md` and the `client/` files' APIs (grep each file for the APIs §2 says are absent).
5. The trial cases checked against §2; the verdict against the brief's outcomes.
Ends "ready to merge: branch, commit" or fix rows (blockers only); minors in the status file. Nothing merged.

## Resume

2026-12-26 18:10 UTC: 18:10 UTC: webf 0.24.27 sha256 matches; P1-P10 cells hold by strings and Dart; found: viewer.js first throws at :59 (View.boot, new Worker), not :96; URL.canParse, replaceChildren, insertCell absent (dial-link, list, strip); licence quote omits two paragraphs. Next: findings.md, fix rows, done.
2026-12-26 18:06 UTC: claimed. Next: the brief.

## Result

Done, fix rows: two blockers, not ready to merge. Findings: `docs/queue/WEBF-RUNS-THE-PAGE-REVIEW/findings.md`; reviewed `claude/webf-runs-the-page` 3a6d489ce (PR 1013), nothing merged, no branch pushed.
* Fixture: webf 0.24.27 from pub.dev (sha256 783b528a…4618, the page's), Dart read, Android arm64 and iOS arm64 binaries' strings searched; the page's method, nothing run.
* Holds: every P1-P10 cell on both phones, the Dart lines cited, the licence's reading, §4's sums at its fixture (1 009, 1 254).
* B1: viewer.js first throws on `new Worker` at :59 (View.boot, view.js:25), not on `crypto` at :96; the trial's case 1 would read reversed.
* B2: `URL.canParse`, `replaceChildren`, `insertCell` are absent too; dial-link.js, list.js (the study list never draws) and strip.js counted as running do not. Recomputed: 959 / 1 004 lines at 230602b40, 965 / 1 010 at the tip (derived).
* Minors m1-m6: the exception's last two paragraphs unquoted (quoted in full in findings), a line cite, the count's commit, the bridge's PointerEvent class, the enterprise build's features, the "397" rule.
* Appended WEBF-RUNS-THE-PAGE-FIX and its review; WEBF-RUNS-THE-PAGE-TRIAL now also needs the fix review. Line doc not touched: the fix row owns the branch.
For the owner: the WebF study's conclusion stands and gets stronger: even fewer of our screens run there than it said, and the viewer fails one step earlier than it said. Two factual slips get a small text fix before the emulator trial runs. No decision needed.
