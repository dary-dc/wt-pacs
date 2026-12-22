state: done
started: 2026-12-22 18:23 UTC
heartbeat: 2026-12-22 18:28 UTC
by: FgwA3cGG
outputs: claude/jump-wait-scroll-cost c795c2248, PR 654, PR 632 body

## Resume

2026-12-22 18:27 UTC: 18:58 UTC: B1, m1-m3 fixed in 85193b32b on claude/jump-wait-scroll-cost; PR 654 and PR 632 bodies updated; next: gate --quick --brief log, then ledger.py done
2026-12-22 18:25 UTC: 18:40 UTC: claimed; frames 1-2 copies recomputed from streams.tsv (scratchpad); next: rewrite §7 table/verdict/outcome (B1, m1-m3), owner words in §6 plain words, design T3, line doc, PR 632 body; push to claude/jump-wait-scroll-cost
2026-12-22 18:23 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22, words only, nothing rerun: `claude/jump-wait-scroll-cost` 85193b32b + c795c2248 (PR 654 updated; PR 632's owner line rewritten).
B1: §7's table is per visit, frames 1 and 2's fill and ask copies for every arm, recomputed from `streams.tsv` (matches the review's `after_held.py`; server fill reads from the logs). Verdict split: separated (frame 1's ask copy whole in WT1, 0.35–1.50 MB in WT; frame 2's ask copy after the fill's in both, WT1 0.37–2.12 MB, WT 0.89–0.99; per stopped visit WT1 2.1–4.2 MB, WT 2.4–2.5 / 0.35, WT0 0–0.67, derived) and not separated (degree not kind; slowed visits). Outcome: not R; I for WT1 vs WT0; X for WT1 vs WT (the tie's reason not found).
Owner's words (page §6 and plain words, PR 632, design T3, line doc) keep WT's measured scroll tie and drop "removes that" as a mechanism.
m1: frame 0's client stop (0.874–0.890 s) precedes its last byte (0.880–1.026 s); the server had written it all. m2: six rounds named against the protocol's four. m3: the refutation clause met in part (WT0 gets 1.6–2.8 MB of fill copies after held); the rank reading kept as theory, with why.
Incidental: the old table counted WT0's round 1 in two rows; the per-visit table has it once (5 fill reads). Frames 3–4's late fill copies left out, named in Limits.
Fixtures: one ubuntu-24.04 runner, c40, 18 net-log visits (11 overflowed), behaviour only.
Gate: `--quick --no-browser` stops at prerequisites (no WASM pkg, as on the review); comment budget ok; check_links 3 unresolved, the base's same 3.
Next: JUMP-WAIT-SCROLL-COST-FIX-REVIEW.
For the owner: taking only the first commit makes a slow 40 ms scroll about 0.3 s later; why is not known — images come down twice after the stop, but a little less so with the second commit too, whose scroll measured a tie. Choosing the second commit (d6959ad1c) is your call.
