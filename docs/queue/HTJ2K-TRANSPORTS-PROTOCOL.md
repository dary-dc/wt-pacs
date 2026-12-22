state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:19 UTC
by: dskGaXx7
outputs: claude/htj2k-transports ff685faad (page), 45e2d69a3 (line doc); draft PR 603

## Resume

2026-12-22 00:18 UTC: 01:20 page pushed: claude/htj2k-transports ff685faad docs/transport/evidence/exact-frames-under-loss.md (+ design.md pointer). Next: line doc docs/lines/transport.md, draft PR into claude/release-v0, ledger done
2026-12-22 00:13 UTC: 00:45 inputs read: stacks.md §5-§6.6 already ran WT/WS/H2/H3 at 1 % GE 40 ms and 0.1 % LTE on cubic-restart + shared stream; h3-fetch.md A re-check on bbr; the page will register only the cells nobody has, on the release (bbr, ranked). Next: published-result search, then write docs/transport/evidence/htj2k-transports.md on claude/htj2k-transports
2026-12-22 00:12 UTC: 00:20 claimed; branch claude/htj2k-transports from claude/release-v0 aa8e4958e (local, not yet pushed); reading inputs (h3-fetch.md on claude/h3-phone-cell, delivery-prior-art §8.1, wire.md §1, transport/design.md); next: write docs/transport/evidence/htj2k-transports.md
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

1. **The page** (pre-registered, nothing run): `docs/transport/evidence/exact-frames-under-loss.md` on `claude/htj2k-transports` at `ff685faad`, with the line doc at `45e2d69a3`; draft PR 603 into `claude/release-v0`. The run cites `ff685faad` as the page pushed before its first counted row.
2. **Decides:** whether the WT server earns its place over a standard HTTP server for the exact frames, and on which link forms. Outcomes A (WT faster on one metric, slower on none, in both runs), B (an HTTP arm ties or beats WT on all three) or C (not decided), each with what it leads to.
3. **Cells nobody has** (stacks.md §5–6.6 and h3-fetch.md are not repeated): 1 % and 3 % loss, iid and Gilbert bursts averaging 4 packets, at 40 and 150 ms and 20 Mbit/s on the relay, plus a clean control at each RTT. Metrics: F (the fill of 16 frames), J (a jump to frame 40 when frame 4 lands) and G (the largest in-order wait between frames, with p99 pooled).
4. **Arms on one controller family (BBRv1):** WT (release defaults), WT′, WS (kernel bbr), H2 (stock nginx, kernel bbr) and H3 (the quinn GET path, bbr). Both fetch arms use the fill shape, resume from the first byte not received, and run with `tcp_notsent_lowat` 16 kB on the TCP arms. Stock nginx over H3 is excluded because its controller is fixed; a published result (Liu et al. 2024) shows that such a race would measure the controller. H3's frame shape is excluded on burst loss (Sander et al. TMA 2022, stacks.md HOL ×1.6). On random loss that exclusion is a named limit.
5. **Rule:** five checks by intervention, each with a mutant. Williams order, 5 arms, 10 rounds, with the relay seeded per round. Two runs on two machines of one kind, judged by `aa_rule.py --confirm --bar 0.05` against WT′. VOID rules and the saturation points (TUN 100 Mbit/s, busiest core) are stated on the page.
6. **Predictions (theory):** H3 ties everywhere. H2 and WS tie on clean and random-loss forms. They may lose on burst loss at 150 ms (G ×1.0–1.4). J ranges ×0.9–1.3.
7. **Fixtures and limits:** `dbts_b1` frames 0–15 and 40. The relay is a model, not a radio. Runs use 4-vCPU cloud machines with headless Chromium, so no phone, Firefox or Safari. Results cover BBRv1 only.
8. **Checks:** check_links adds no new unresolved link, and check_personal_paths is clean. The change is docs only, so the gate's code steps were not run.

**For the owner, in plain words:** this page sets up a test of whether our own image transport beats an ordinary web server on phone-like links: 40 or 150 ms round trips with 1–3 % of packets lost, singly or in bursts. Every contender gets the same congestion control, because a published study shows that otherwise the race mostly measures that setting. The test times the whole load, a jump to a far image mid-load and the longest wait between images. The page expects a tie, with perhaps a small loss for the web server under bursts on the long round trip. Nothing has been run yet. A blind review comes next, then the run.
