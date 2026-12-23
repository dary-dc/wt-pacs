state: blocked
started: 2026-12-23 15:32 UTC
heartbeat: 2026-12-23 15:37 UTC
by: JDsLttt7
outputs: claude/work-ledger 2172093a2 (findings, NATIVE-FIRST-VERSION-FIX appended); PR 753 not merged

## Plan

Blind review (§Reviews) of `claude/native-first-version` 389b418df (PR 753), theory only, against NATIVE-FIRST-VERSION's six-part plan.
1. Every quoted source checked verbatim at its URL or repo pin (Android, Apple, quinn, the repo's own docs); a misquote is a blocker.
2. Every derived number recomputed from the rows and formulas it cites (§2 waits, the depth of *nearby*, ΔX); a wrong number that moves a verdict is a blocker.
3. Claims stay inside fixtures; theory/derived/measured labelled; plan items (1)–(6) each present.
4. §5 trial pre-registration: decision, cells, predictions, refutations testable on the emulator; no phone time claimed.
5. Nothing outside the brief changed (diff limited to docs/native, docs/lines/native.md); gate's line-doc size step run on a scratch merge onto claude/release-v0.
Ends "ready to merge: branch, commit" or appends -FIX and -FIX-REVIEW rows; findings in `docs/queue/NATIVE-FIRST-VERSION-REVIEW/findings.md`.

## Resume

2026-12-23 15:35 UTC: Quotes (web, repo, quinn 0.11.11 rebind:243) and §2/§4 arithmetic checked; candidate blocker: §5's MBB arm blocks its pace asks during the dial (run.rs move_or_redial) and B-dead ignores the handshake PTO (~1.0 s, quinn-proto 0.11.19). Next: design.md diff, line-doc size on scratch merge, findings.md
2026-12-23 15:33 UTC: Plan pushed; reading 389b418df's page docs/native/evidence/first-version.md against its sources. Next: quotes, recomputation, findings to docs/queue/NATIVE-FIRST-VERSION-REVIEW/findings.md
2026-12-23 15:32 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/native-first-version` 389b418df (draft PR 753). Theory only; nothing was built or run. Not merged.
Every quote holds. The Android and Apple pages were fetched 12-23, the repo's sources read at 389b418df, and quinn 0.11.11's `rebind` is at endpoint.rs:243. The waits, the depth of *nearby* and ΔX were recomputed from SD at 5b6df4623 and from CD. The diff touches only the docs. A scratch merge onto release-v0 987a442d2 is clean, and its line-doc step passes.
B1 (blocker, §5): the trial cannot read P4 as written. The switch client's make-before-break awaits its dial inside the loop that sends the paced asks (run.rs), and §5's build list does not name a fix. B-dead's prediction also ignores quinn's handshake PTO: about 1.0 s, so the new connection is ready near 3.0 s, after the old path's 2 s life (theory).
M1: P4's B-jump gap is about 0.3 s by §2's own table, not one handshake. M2: the switch's phase in the reading cells is not seeded.
Minors m1 to m6: a line number, the quinn pin, onAvailable labelled measured, an unsourced onLosing claim, an undefined `D_rt`, the Instant quote.
NATIVE-FIRST-VERSION-FIX and its review are appended. The trial now waits on the fix review (claude/work-ledger 2172093a2). Findings: docs/queue/NATIVE-FIRST-VERSION-REVIEW/findings.md.
For the owner: the plan holds. The app reconnects, and the old connection finishes its work when it can. But the test written for it would have measured a limit of the test program, and a retry timer the page left out, instead of the design. A short fix to the test's text comes first, and nothing has been run yet.
