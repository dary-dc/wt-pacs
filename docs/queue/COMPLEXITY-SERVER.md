state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:20 UTC
by: xqGDxYWt
outputs: claude/work-ledger, 3d14fd5ed, docs/queue/COMPLEXITY-SERVER/page.md; no PR

## Plan

Decided by the brief: a skeptic's page, no code change, no run. Output `docs/queue/COMPLEXITY-SERVER/page.md` here.
1. Fix the tree: `claude/release-v0`'s tip; list mechanisms in `server/`, `common/`, `patched/`, `patches/`.
2. Read what is on file (paths inventory PR 595, product/lab page PR 598, COMPLEXITY-AUDIT-report, `docs/reviews/`) and repeat none of it.
3. Per mechanism: plain words; cost (lines, tests, states, options, defects from `git log`); benefit with its label and
   condition against the product's case; simplest replacement and loss; cheapest settling experiment.
4. Order by cost over benefit; 15 in full, rest one line. Correctness/data-loss/security judged by the failure it stops.
Checked by: every number traced to a file:line, a commit or an evidence file; every label present.

## Resume

2026-12-22 00:16 UTC: 00:50 transport-core read back (19 mechanisms); scheduling and media readers still running. Next: compose page.md
2026-12-22 00:13 UTC: 00:35 patches read (four, evidence found); three subagents reading server/ transport core, scheduling, media+common. Next: compose page.md under docs/queue/COMPLEXITY-SERVER/ on claude/work-ledger
2026-12-22 00:12 UTC: 00:20 plan pushed; tree claude/release-v0 aa8e4958e; reading server/ in three parts by subagent, patches myself. Next: compose docs/queue/COMPLEXITY-SERVER/page.md on claude/work-ledger
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

Skeptic's page on `server/`, `common/`, `patched/`, `patches/` at `claude/release-v0` `aa8e4958e`: `docs/queue/COMPLEXITY-SERVER/page.md` (commit 3d14fd5ed). Read only; nothing edited or run. 15 mechanisms in full, ordered by cost over benefit, the rest one line each.
Earn nothing in the product today: the 117-line repeated-Initial quinn-proto patch (flag off; owner chose a setting over it 2026-10-14), `bbr-bound` (failed its rule), the planner's `served` set (live only under a lab lever), lab fields compiled into product types, raw QUIC (paused client), the digest pairing (always refuses).
Only an experiment settles, each with settings that exist: the io_uring ring (~280 lines, unsafe, 6 fixed defects, seccomp exception; P0 never run), four tile slots, the buffer pool (POOL_CAP=0 never isolated); also the 2 s finish grace, admission's guessed numbers, the WebSocket's untested 10 s handshake.
Pays: the SETTINGS-in-handshake and probe-every-space patches, the opening ask, ranked streams (relay only), and every guard.
Fixtures: loopback, relay profiles, a cloud container, one home Wi-Fi evening; nothing on a phone over cellular.
Plain words: on a phone a picture takes tens to hundreds of ms on the air; the disk machinery saves fractions of a ms, so it is about readers per server, not speed. Five pieces could go unnoticed; three need one interleaved run each; the handshake patches and guards clearly pay.
