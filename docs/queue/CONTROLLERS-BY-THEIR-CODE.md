state: done
started: 2026-12-25 22:08 UTC
heartbeat: 2026-12-25 22:25 UTC
by: vYqAKJ8a
outputs: claude/controllers-by-code, ba1c2db59, PR 939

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

Done 2026-12-26: `docs/transport/controllers-in-code.md` on `claude/controllers-by-code` (ba1c2db59), draft PR 939 into `claude/release-v0`. Read from source only, with every cell's file:line at a pinned commit.
- Every defect the brief listed is in quinn-proto 0.11.19's BBR. The bandwidth filter keeps the connection's all-time maximum. Its sample is one packet over the gap between two ACK frames. The pacer never reads `pacing_rate`. The min RTT is the lifetime minimum. ProbeRtt starts at the first ACK, while the window is at 240 kB. Startup compares a gain with a byte count.
- Four more defects. Startup never ends while the sender is app-limited. A loss changes nothing in Startup, and after Startup only adds about a round of packet conservation. There is no restart from idle. A network change that keeps the same IPv4 address keeps the old state. The controller has no tests; only the filter has one.
- The upstream repair for 0.11.x is PRs 3101 and 3102. They conflict with each other, so carrying both means a hand merge of about 400 lines. Neither has a review after 17 days. Maintainers call this BBR "deprecated" and point to the BBRv3 draft, PR 2481, which targets `main` only. Even with both PRs, the pacer, the loss response and restart from idle stay as they are.
- The seven other stacks all sample the rate per packet, use windowed filters and pace at the controller's rate; six default to CUBIC. noq `main` ships a BBRv3 whose Startup is effectively unpaced (about 266 Mbit/s) and which lacks precautionary probing; its PR 936 fixes these.
- A correction to `transport-conclusions.md` §1, made in place: draft-07 enters ProbeRTT up to once every 10 s; the 5 s interval was draft-06's.
- The gate could not run here, because the WASM prerequisites are not built in this container. I ran the docs steps by hand: the link check shows only the 3 failures also present on the release, and the line docs are within size. CI did not run.
- Action: the next step is already queued as CONTROLLER-DECISION, which decides whether the default `bbr` stays. Changing the product was outside this row.
