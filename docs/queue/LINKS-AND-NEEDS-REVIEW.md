state: done
started: 2026-12-26 01:49 UTC
heartbeat: 2026-12-26 01:55 UTC
by: PCYVR77S
outputs: docs/queue/LINKS-AND-NEEDS-REVIEW/findings.md on claude/work-ledger 3c793c2fb; reviewed claude/links-and-needs f8fd30ad0, PR 950, not merged

## Plan
Decided by the brief (blind, §Reviews) and LINKS-AND-NEEDS' brief: review `docs/transport/links-and-needs.md` and its in-place edits on `claude/links-and-needs` f8fd30ad0 (PR 950, into `claude/controllers-by-spec`); nothing timed, no product change.
1. Diff the branch against its base 4810db5c8: nothing outside the brief changed; extend-not-repeat and correct-in-place kept.
2. Every quotation and figure against its source (re-fetch, SHA-256 against the page's pins); year and limits stated; (S)/(D)/(M)/theory labels right.
3. Every derived figure redone from the page's inputs (persistent-congestion period, VPN 1.056x, handover arithmetic, the needs' quantities from the product's fixtures).
4. Coverage against the brief: (1) every link and field, "not known" where unread; (2) seven needs as quantities; (3) threat table, six controllers by spec, CUBIC on wireless apart with short-queue and window-bound; least set; the measurement-only facts; plain prose.
5. Findings in `docs/queue/LINKS-AND-NEEDS-REVIEW/findings.md` here; blockers append a fix row and its review to the queue file; else "ready to merge: claude/links-and-needs, <commit>".
Checked by: each finding cites the page line and the source text; link check and line-doc size on a scratch merge onto the PR's base.

## Resume

2026-12-26 01:54 UTC: Sources re-fetched (all pins match but Mishra's copy; arXiv refused the container), derivations redone, scratch merge onto claude/controllers-by-spec: line docs in size, 3 unresolved links as on base; next: findings.md (B1 handover duration read as the gap, B2 inherited controllers.md figures under fix, B3 the radio's wake vs transport-conclusions §3 measured), fix rows
2026-12-26 01:49 UTC: claimed. Next: the brief.

## Result

done 2026-12-26: blind review of `docs/transport/links-and-needs.md` on `claude/links-and-needs` f8fd30ad0 (PR 950): three blockers, not ready to merge. Findings: `docs/queue/LINKS-AND-NEEDS-REVIEW/findings.md` (ledger 3c793c2fb).
Checked: sources re-fetched, all pins match but Mishra's (another copy; its quotes verbatim); Narayanan not re-checked (arXiv refused this container); 28 quotes verbatim; every derivation reproduces; nothing outside the brief changed; scratch merge onto `claude/controllers-by-spec`: line docs in size, 3 unresolved links as on the base. Gate not run (docs only, wasm-pack absent); CI did not run.
B1: Hassan et al.'s handover duration (76/167/110 ms) includes the preparation stage (41 % in NSA), during which data still flows; the gap is at most ~99 ms (D), so the page's new theory (a handover reaches QUIC's persistent congestion) does not hold by the sources read, except for a long tail.
B2: figures copied from `controllers.md` (463 ms, 652 ms, the 6 MiB cap, HyStart++'s 4 ms, BBRv3's once-a-round 2 %) are the ones CONTROLLERS-BY-THEIR-SPEC-REVIEW found wrong; point to the corrected places instead.
B3: the radio's wake is put on the controller, but `transport-conclusions.md` §3 *The idle radio* measured that on an ask the inflated sample lands on the client, not on the server's controller; a server-started send meets paging (1.28 s idle DRX cycle) instead: theory, left out.
m1–m6 (2.48 s not ≥ 2.5; WireGuard 1.042× over IPv4; draft A.17 is a test step, not a result; Flach's bases; wired jitter; the link-conditions row's heading).
LINKS-AND-NEEDS-FIX and LINKS-AND-NEEDS-FIX-REVIEW appended; CONTROLLER-DECISION now also needs the fix's review. No line doc changed: the review has no output branch.
In plain words: the page's map of the networks and of what our reader needs is sound, and its five properties stand. Two of its warnings were overstated: a tower handover interrupts data for well under a tenth of a second by the sources it cites, too short to make the sender start over; and the phone radio's wake-up delay is paid before our server sends anything, so no choice of sender logic changes it (a wake-up nudge does, as measured earlier). Some numbers it copied from the controllers page are being corrected there and will follow.
