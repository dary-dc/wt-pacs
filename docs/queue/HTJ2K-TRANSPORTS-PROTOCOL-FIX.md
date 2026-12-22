state: done
started: 2026-12-22 01:56 UTC
heartbeat: 2026-12-22 01:59 UTC
by: aSZ1Ldsu
outputs: claude/htj2k-transports 97962bda9 (page), 8cc5bca7f (line doc); draft PR 603

## Resume

2026-12-22 01:59 UTC: Page amended at 97962bda9 (B1-B4, m1-m8), line doc pushed. Next: ledger.py done.
2026-12-22 01:57 UTC: Claimed; the brief's plan holds. Next: amend docs/transport/evidence/exact-frames-under-loss.md on claude/htj2k-transports (B1-B4, m1-m8) in one commit, push, then the line doc, then ledger.py done.
2026-12-22 01:56 UTC: claimed. Next: the brief.

## Result

Done. `claude/htj2k-transports` `97962bda9` amends `docs/transport/evidence/exact-frames-under-loss.md` in place before any row; `8cc5bca7f` the line doc. Draft PR 603, not merged. Docs only; the gate was not run (no code changed).
B1: check 2 reads each direction's tally and a TUN-plane drop log owed by the build (direction and arrival index; its own mutant: one direction only fails the line-count check); `--ge-r 100` stays the run-length mutant.
B2: one relay process a visit, seeded per (form, run, round, arm, visit kind) and recorded: WT and WT′ share no draw.
B3: a visit past its timeout (one a form and kind, 3× the slowest arm's pilot median) is kept as `TIMEOUT`, its metrics taken at the timeout as bounds, ranked slowest; `VOID` is machine faults only.
B4: B split into B-H2 (a stock server, on kernel `bbr` and `tcp_notsent_lowat` 16 kB where deployed) and B-H3 (a GET path inside this server, on quinn's controller), each with what it leads to.
m1 WS's J band ×0.9–1.3→×1.5–2.0 from `send_frame` (derived J ≈ 1.7 s); m2 build list: nginx file, offset index, `Range` carrier and quinn `Range`, GET controller in the banner; m3 the `bbr` write named, refusal stops the machine; m4 refutation clause made consistent, unnamed forms take the c/r band; m5 JF decides B; m6 `aa_rule.py`'s words; m7 loss each way, check 2 per direction; m8 `stacks.md` §6.6 pinned to `claude/transport-design` `dd7548948`, figures 0.501–0.682 / 0.525–0.548.
Fixtures and limits unchanged (§9): `dbts_b1` frames 0–15 and 40, a userspace relay's model, 4-vCPU machines, headless Chromium, BBRv1 in two implementations. Nothing measured.
For the owner: the test plan now fixes the four things its review said would make its answer wrong. Burst losses are checked with a log the relay will be built to write; every load gets its own random losses so our self-comparison is not artificially steady; a load that stalls counts against whoever stalled; and an ordinary HTTP/2 server's tie is reported with the two settings it needs, apart from an HTTP/3 path that would live inside our own server. A second review checks the edits, then the run.
