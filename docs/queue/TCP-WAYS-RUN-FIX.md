state: done
started: 2026-12-11 03:13 UTC
heartbeat: 2026-12-11 03:15 UTC
by: 3zv6xGDv
outputs: claude/tcp-ways 99ce86a44 (docs/lines/transport.md T6; docs/transport/evidence/h3-fetch.md §The TCP ways: the W 5 s line, What it decides, Reading, Fixtures and limits; docs/transport/delivery-prior-art.md §8.2 The TCP ways); docs/queue/TCP-WAYS-RUN.md Result item 4 and plain words on claude/work-ledger; no PR (none asked), nothing merged, nothing re-run, nothing run against the host
## Resume
2026-12-11 03:15 UTC: done. Nothing to resume. Next: TCP-WAYS-RUN-FIX-REVIEW.
2026-12-11 03:13 UTC: claimed.
## Result
1. **B1 closed**: every place that put WS's idle cost on the host's setting, or labelled it measured, corrected in place with a dated line, the old text struck and kept: T6 in `docs/lines/transport.md` (the clause out of the measured part, labelled *theory*); `h3-fetch.md` §The TCP ways' *What it decides* and *Reading*; `delivery-prior-art.md` §8.2's "Both TCP arms send with the host's kernel TCP"; TCP-WAYS-RUN's Result item 4 and plain words. Each now says: `tcp_slow_start_after_idle` is per network namespace and starts at 1 in a new one (Linux `tcp_sk_init()`, `TCP-WAYS-RUN-REVIEW/netns-source.txt`, *source*); WS's sender, nginx in the `web` container, ran at that default, unprinted; H2's, `--network host`, under the host's printed 1; the lever is per sender (the `web` container's `sysctls` for WS, the host's for H2), *theory*. No line points the owner at the host's setting for WS.
2. **M1**: "tie or better" struck; now "no fill reading worse in either run, none decided in both" (C1f, C2r not decided in run 1; C1f better, C2r not decided in run 2), C0 named the cold first frame, not a fill.
3. **m1**: WS's unprinted settings and the untested `fq`-across-the-veth question named in §Fixtures and limits, with who found them. **m2**: W's 5 s claim said to rest on medians, the rule not applied, W′ ÷ W on C2a5 −1.2 % [−14.2, +10.0] run 1.
4. **Unchanged**: every verdict, number, row and prediction. `scripts/check_links.py`: 0 unresolved. Gate not run (docs only).
5. **Fixtures and limits** (as TCP-WAYS-RUN's): `dbts_b1` frames 0-15 and 40, `usb_cine` frame 37 (lossy-sourced), `usb_cine-q8-g8`; the host's ~53 Mbit/s cap binds every fill; two GitHub-hosted runners (AWS us-west-2, Azure eastus; 4 vCPU, software GL), one night; the kernel source is v6.12, the host's own kernel version not read.

**For the owner, in plain words**: the measurement stands; only its explanation changed. The WebSocket fallback is slower than WebTransport when you ask for an image after a pause, and the run had blamed one setting of the lab machine (TCP slowing down again after a silence) and suggested turning it off. That setting lives separately in every container, and Linux switches it on in each new one, whatever the machine says; our WebSocket is sent from the web server's container, so the machine's setting never applied to it. The files now say the slow restart is a likely reason, not a measured one, and that a test would have to set it on the web container. Nothing to decide.
