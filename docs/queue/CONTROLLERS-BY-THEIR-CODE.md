state: started
started: 2026-12-25 22:08 UTC
heartbeat: 2026-12-25 22:22 UTC
by: vYqAKJ8a
outputs: claude/controllers-by-code, 64aea714d, PR 939

## Plan

Decided by the brief: theory from source, no new measurement, no product change. Sources read at a pinned tag or commit, quoted verbatim.
1. Fetch sources: quinn-proto 0.11.19 (crate, checksum as scripts/patch_crate.sh), quinn main, PR 2481's head, noq and its PR 936, QUICHE, Cloudflare quiche, picoquic, msquic, ngtcp2, s2n-quic, mvfst at their newest tags.
2. Verify each "known" claim of the brief in quinn's BBR line by line; confirmed, corrected or refuted, each with file:line.
3. Table (1): spec rules (RFC 9002 NewReno, RFC 9438 CUBIC, RFC 9406 HyStart++, BBRv1 draft, BBRv3 draft-ietf-ccwg-bbr) by implementation: followed / changed / missing, and the reader's cost. Ours: restart.rs, loss_bound.rs, the lab classifier.
4. (2) derived consequences for released quinn BBR on jitter, deep queue, policer, network change; beside the PRs' own tables (by whom, on what).
5. (3) smallest upstream patch set on 0.11.19, lines, reviewers. (4) each project's own word on use and production; releases, advisories, controller tests, open defects with age.
6. Page docs/transport/controllers-in-code.md on claude/controllers-by-code, draft PR into claude/release-v0, gate, line doc, done.
Checked by: every cell carries a file:line at a named commit; the review re-reads them.

## Resume

2026-12-25 22:22 UTC: 23:55 PR 939 draft opened, line doc updated (64aea714d); next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/CONTROLLERS-BY-THEIR-CODE/gate.log, then done
2026-12-25 22:21 UTC: 23:45 page complete at d49ac35b6; next: line doc, gate, draft PR, done
2026-12-25 22:17 UTC: 23:20 page §0-§4 pushed on claude/controllers-by-code (d04444219); next: §2.4 BBRv3 impls and §2.5 other stacks from the subagents' scratchpad files, §5 use and production, owner's explanation, line doc, PR, gate
2026-12-25 22:14 UTC: 23:00 quinn 0.11.19 read (BBR, Cubic, NewReno, pacer, migration); PR heads and their line counts; advisories; two subagents writing scratchpad/bbr3-impls.md and other-stacks.md; next: the page
2026-12-25 22:10 UTC: 22:25 sources fetched to /tmp/claude-0/src (quinn-proto 0.11.19 crate checksum-verified, quinn main 72f03d46, PR heads, noq, 7 stacks); next: read quinn BBR, subagents on the other stacks, page docs/transport/controllers-in-code.md
2026-12-25 22:08 UTC: claimed. Next: the brief.

## Result
