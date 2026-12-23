state: done
started: 2026-12-23 17:28 UTC
heartbeat: 2026-12-23 17:31 UTC
by: MfHrKMEn
outputs: claude/work-ledger e7476dcaf (findings; FIX-2 rows appended); reviewed claude/ideal-protocol 842fa01d4, PR 763, not merged

## Plan

Blind review (§Reviews) of IDEAL-PROTOCOL-FIX: `docs/design/protocol.md` on `claude/ideal-protocol`, 23c194d09..842fa01d4 (PR 763), docs only.
1. The diff: every hunk maps to B1, M1, m1-m5, n1 or the line doc; anything else is "changed outside the brief".
2. B1 against the fix row's plan: C and B supersede the cancel refusal for unwritten frames, A keeps it; bytes and the latency bound judged with the limit; the generation sentence answered; a table row; the owner's clause. New claims (the write-ahead cap, 1.046) recomputed and checked against the code.
3. M1: `git grep -l` at f893d7743 against the listed files. m1-m5, n1: each number recomputed, each wording read.
4. `scripts/check_links.py` and line-doc sizes on a scratch merge onto `claude/release-v0`.
Findings in `docs/queue/IDEAL-PROTOCOL-FIX-REVIEW/findings.md`; blockers append fix rows; else "ready to merge: claude/ideal-protocol, 842fa01d4" (not merged).

## Resume

2026-12-23 17:30 UTC: 2026-12-23 17:45 UTC: diff 23c194d09..842fa01d4 read hunk by hunk; M1 closed (grep's 8 extra files are SendStream/endStreams false matches), m1-m5 n1 answered, nothing outside the brief; links 3 = base, line docs within 12 288 on scratch merge b21f32c15. Found: B1 bytes judgement 1.046 vs 1.00 not like for like under the page's own cap. Next: findings.md, FIX-2 rows, done blocked.
2026-12-23 17:28 UTC: claimed. Next: the brief.

## Result

Blind review of IDEAL-PROTOCOL-FIX: `docs/design/protocol.md` on `claude/ideal-protocol`, `23c194d09..842fa01d4` (PR 763), docs only, code read at `f893d7743`; not merged: `docs/queue/IDEAL-PROTOCOL-FIX-REVIEW/findings.md`.
Closed: M1 (the 8 files the grep adds match only `SendStream`/`endStreams` or a telemetry count); m1-m5 and n1, each number recomputed; B1's direction (A keeps the cancel refusal, C and B supersede it for unwritten frames; the generation sentence answered; table row and owner's clause added). Nothing outside the brief changed.
B1 (new): the bytes bullet gives "1.046 for A against 1.00 for C and B" as an upper bound, but under the page's own cap (≤ askDepth frames written ahead) C and B send up to askDepth written stale frames too: the bounds are equal (≈1.06, derived), and C's and B's saving is only what A's server holds unwritten at a jump, about the frame being read while the 6 MiB credit has room (theory, read from the loop). The owner's "saves bytes" rests on it.
m1: B's 58-60 B without `have` is 48-49 B by §2's form (pre-existing). m2, m3: two wording clauses.
Appended IDEAL-PROTOCOL-FIX-2 and IDEAL-PROTOCOL-FIX-2-REVIEW (e7476dcaf).
Checked: links 3 unresolved = base; line docs within 12 288 B on a scratch merge onto release-v0 f893d7743 (b21f32c15). Gate not run (docs only; the wasm pkg prerequisite is missing here). No line doc edited: the reviewed branch is not this row's to push.
Fixtures: none run; the page's 65-frame equal-frame window and `dbts_a1`'s size only.
For the owner: the fix now tells the team, rightly, that the proposed message reverses the old no-cancel decision. But it overstates what that saves: once the server is held to sending no further ahead than the browser asks today, as the page itself requires, the three options waste the same few frames at most on a jump, and today's server already sends nearly everything it holds. One more short fix row corrects the number and the plain-words paragraph.
