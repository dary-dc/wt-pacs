state: done
started: 2026-12-26 17:24 UTC
heartbeat: 2026-12-26 17:29 UTC
by: JP6Fwgge
outputs: findings in docs/queue/APP-PIECES-OF-WORK-REVIEW/findings.md; PR 1005 not merged; fix rows appended

## Plan

Decided: a blind review of PR 1005 (`claude/app-pieces-of-work` 4c7e3ec9c) against the brief; nothing merged.
1. The page's drawing of today's client: each thread and worker, each module's state, each message both ways, checked
   against `client/` at `origin/claude/release-v0`'s tip (grep of `new Worker`, `postMessage`, message `kind`/`type` tags).
2. B's pieces checked against `client/native/src` and `under-page-whole.md` (each module named, each channel present).
3. A piece or a channel missing or wrong is a blocker: append a fix row and its review. Wording only: a minor.
4. m1 to m5 of PR 997 checked closed; the corrected table in `features-native-routes.md` read.
5. Line-doc size step on a scratch merge into `claude/app-docs-gather`.
Ends "ready to merge: branch, commit" or the fix rows; findings in `docs/queue/APP-PIECES-OF-WORK-REVIEW/findings.md`.

## Resume

2026-12-26 17:27 UTC: 17:50 read done: blockers B1 (§0 page↔downloader, wake triggers, close missing; A's app-session.ts not at release tip), B2 (B's cine moves to the page's timer), B3 (B's store/cache/plan/sessions not those whole.rs uses); scratch merge clean, app.md 12288 B; next: findings.md, append fix row + review, done blocked-not: done with fix rows
2026-12-26 17:24 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; three blockers, their fix row and review appended (APP-PIECES-OF-WORK-FIX, -FIX-REVIEW); HOW-THE-APP-IS-STACKED and APP-ROUTES-JOINED re-pointed to the fix's review. Findings: `docs/queue/APP-PIECES-OF-WORK-REVIEW/findings.md`.
Reviewed PR 1005 (`claude/app-pieces-of-work` 4c7e3ec9c on `claude/app-docs-gather` 863b412e6), blind, read only, against `client/` at `claude/release-v0` 2c2fc1849 and B's trial at d42b8d2a0.
B1: §0 misses the page ↔ downloader channel (the page starts and dials the downloader and hands its port to the view worker), the wake path (`pageshow`/`freeze`/`resume`/visible → `trigger` → `check`) and a dozen messages each way; A's `app-session.ts` exists at 863b412e6, not at the release's tip, so A's link session is new, not kept.
B2: B's cine runs on the page's main thread in the trial (`setInterval`, one `show` a period across the bridge), not in the Rust.
B3: B's trial uses no `client/native` `Store`, cache, plan or `view.rs` `sessions`: a slot for every slice with no budget, one decoder, an in-order fill. Those pieces are new to join, not replaced.
Minors m1 (two messages left out of B's lists), m2 (the client's commit) in the findings.
Standing: PR 997's m1 to m5 closed; the corrected table holds; B's message counts match `under-page-whole.md`; the scratch merge is clean; `docs/lines/app.md` is at its 12 288-byte limit. Gate not run (docs only); CI did not run. The line doc is left to the fix row (no output branch here).
In plain words, for the owner: the page's conclusion (A keeps one viewer, B makes a second) is not shaken, but the drawing it rests on leaves out how today's page starts its download and wakes from sleep, and it credits B's trial with storage and planning parts it never used. B is, if anything, a little more work than the page says. The fix is a correction of the page, not a new study.
