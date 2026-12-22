state: done
started: 2026-12-22 01:42 UTC
heartbeat: 2026-12-22 01:46 UTC
by: sGr2EmxM
outputs: findings docs/queue/RELAY-HOP-COST-REVIEW/findings.md at b8c3d8c5a on claude/work-ledger; PR 611 not merged; fix rows appended

## Plan

Decides: whether RELAY-HOP-COST's result (the relay ties on four cells) stands and PR 611 is ready to merge, or which fix rows it needs.
Checks, simplest first, each by §Reviews:
1. Protocol pushed before the first counted row: compare the commit of the pre-registered page (fc9ea8a30) with the commits that add rows, and the page's text then against the rule applied.
2. Rows are what the page says: cells, rounds, interleaving and seed, arms, metrics, in rows.jsonl and the link logs.
3. Recompute: run summarize.py and an independent recomputation (my own script from the jsonl) of medians, ratios and 95 % intervals; compare with the page.
4. Claims inside fixtures: 200 Mbit 1 % VOID, phone CPU, first-frame, CPU per MB.
5. Arms at their best: the relay (copy path, buffers, flush) and the product arm (same downloader, same server); look for a handicap either way.
6. Code: nothing outside lab/ and docs changed; the simpler form; comment budget; gate where runnable.
Ends: "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-22 01:45 UTC: 02:05 UTC: protocol-first, rows, recompute all checked (agree); B1 found (first frame: wt arm lacks the product's opening ask); CI gate red at 269a3f1e5, reading why; next: findings.md, fix rows
2026-12-22 01:42 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; two blockers, fix rows RELAY-HOP-COST-FIX and its review appended. Findings: docs/queue/RELAY-HOP-COST-REVIEW/findings.md.
Holds (checked): the protocol was pushed first (fc9ea8a30, 00:19; first counted row 00:20) and is unchanged after but for paths; the rows are what the page says (4 cells x 20 rounds + 20, each arm first in half, every checksum agreeing, none dropped); summarize.py and an independent recomputation from the raw rows reproduce every median, interval and p90 on the page. The "ties" verdict holds under any reading of the rule: every interval lies below its bound.
B1: the first frame's "a round trip sooner through the relay" comes from the direct arm without the product's opening ask (the lab page sends its want after the session opens; the product's viewer sends it in the session URL); docs/WIRE.md records that the native QUIC path and the opening ask tie on a cold fill's first frame. Theory: with the product's dial, a tie. The claim goes, the verdict stays.
B2: CI's gate is red at 269a3f1e5 (run 50939100036): check_links.py, two paths this branch added (lab/loopback-relay/README.md:5, docs/lines/native.md:36).
Minor m1 to m4: one interval quoted wrong (2.1 % where 200 Mbit's tops at 4.5 %), "the hop's own cost" includes the QUIC stacks' difference, the extra rounds' reused seeds and pooled look, one link log unchecked for VOID.
Fixtures as the page's: one 4-core container, headless Chromium, userspace link at 50 and 200 Mbit/s, 40 ms round trip, 0 and 1 % loss. Not run here: scripts/gate.sh (no wasm-pack); CI's gate read instead.
Plain words: the measurement is sound and its main answer stands: on this machine the go-between costs about 2 ms a picture and nothing on a whole series. One side claim is wrong: the go-between does not make the first picture faster in the real viewer, which already saves that round trip; and two broken file references turn the branch's checks red. Both are small text fixes. Owner's decision: none.
