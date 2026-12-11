state: done
started: 2026-12-11 03:16 UTC
heartbeat: 2026-12-11 03:17 UTC
by: WoZK3Raz
outputs: this file; claude/tcp-ways 3dd8e32f6 (docs/lines/transport.md T6, one clause). Reviewed: claude/tcp-ways 99ce86a44 against 426558a30 (docs/lines/transport.md, docs/transport/delivery-prior-art.md, docs/transport/evidence/h3-fetch.md) and claude/work-ledger b490919bd (docs/queue/TCP-WAYS-RUN.md). Nothing else changed on the reviewed branch, nothing run against the host, no PR (none asked), nothing merged.
## Resume
2026-12-11 03:17 UTC: done. Nothing to resume. Next: none for this line in this file.
2026-12-11 03:16 UTC: claimed.
## Findings

**No blocker.** B1, M1, m1, m2 closed; the verdicts, numbers, rows and predictions unchanged; nothing else changed.

**How it was checked.**
1. The fix's diff: `git diff 426558a30 99ce86a44` on `claude/tcp-ways` touches three files, 32 lines added, 9 changed; every changed old line is struck and kept beside a dated correction line; no digit of the old text changed. On `claude/work-ledger`, `b490919bd` changes only TCP-WAYS-RUN.md's item 4 and plain words (plus its own status file and DONE.log).
2. **B1**: `git grep` of "slow_start_after_idle", "slow start after idle" and "restart after idle" on `claude/tcp-ways` (docs, lab): no remaining line labels the host's setting as WS's cause or measured, or points the owner at the host's setting for WS. T6: the clause struck out of the **measured** part and restated as *theory*. *What it decides*, *Reading*, §8.2's "Both TCP arms send with the host's kernel TCP", Result item 4 and the plain words each say the setting is per network namespace, WS's sender ran at the kernel's default 1 unprinted, H2's under the host's printed 1, the lever per sender, *theory*. The per-namespace claim against `TCP-WAYS-RUN-REVIEW/netns-source.txt` (`tcp_sk_init()` sets 1 for every new namespace; `tcp_wmem` and the controller copied from `init_net`): stated as the source says. The premises re-read: `deploy/compose.yml`'s `web` has no `network_mode` and no `sysctls` (the whole file has neither); `lab/host/h3.py:186` runs H2's nginx with `--network host`.
3. **M1** against `TCP-WAYS-RUN-REVIEW/rederived.txt`: WS C1f not decided run 1 (-5.1 % [-6.7, -0.2], m 3.0), better run 2; C2r not decided both; C0 not decided run 1, better run 2. The correction's "no fill reading worse in either run, none decided in both", its per-cell list and C0 named the cold first frame all match. "Tie or better" struck.
4. **m1**: WS's unprinted settings, who found them, and the untested `fq`-across-the-veth question added to §Fixtures and limits, *theory* either way. **m2**: "as predicted" struck, "as the medians show", the rule not applied, W' / W on C2a5 -1.2 % [-14.2, +10.0] run 1, equal to `rederived.txt`.
5. `scripts/check_links.py` on `99ce86a44`: 410 files, 0 unresolved.

**n1 (not this fix's scope).** `lab/host/h3.py:33`'s comment, "the TCP ways' senders: §8.2", on `KERNEL_TCP` still calls the printed values the senders'; they are the host namespace's, H2's only. The brief changes docs only; a later TCP-way build that prints the `web` container's values (m1) fixes it with them.

**n2.** `h3-fetch.md` *What it decides*' correction reads "The cost theory names is TCP's slow start after idle": garbled ("the cost that theory names is"). Cosmetic.

## Result

1. **No blocker; B1 closed**: no line on `claude/tcp-ways` or in TCP-WAYS-RUN.md labels the host's `tcp_slow_start_after_idle` as WS's measured cause or points the owner at the host's setting for WS; the per-namespace claim matches `netns-source.txt` (Linux v6.12 `tcp_sk_init()`, *source*; the host's kernel version not read).
2. **M1, m1, m2 closed** against `TCP-WAYS-RUN-REVIEW.md` and `rederived.txt`; verdicts and numbers unchanged; nothing else changed; links 0 unresolved.
3. **n1**: `lab/host/h3.py:33`'s comment still calls the host's values the senders' (code, outside the docs-only brief; with m1's later print). **n2**: one garbled clause in *What it decides*.
4. **Fixtures and limits** (TCP-WAYS-RUN's): `dbts_b1` frames 0-15 and 40, `usb_cine` frame 37 (lossy-sourced), `usb_cine-q8-g8`; the host's ~53 Mbit/s cap binds every fill; two GitHub-hosted runners (AWS us-west-2, Azure eastus; 4 vCPU, software GL), one night; the host 2 vCPU. This review re-ran nothing; it read the diffs, the review's re-derived rows and the deploy files.

**For the owner, in plain words**: the correction is right and complete. The run's numbers never changed; what changed is the explanation of why the WebSocket is slower after a pause. The files now say, everywhere it appeared, that the "slow restart after a silence" is a likely reason, not a measured one, and that the lab machine's own setting never applied to the WebSocket, because the WebSocket is sent from the web server's container, which keeps its own copy of that setting, always on. I also checked the corrected sentence about big downloads: the WebSocket was never slower on one, but in the first run none of the differences was large enough to call, so "tie" was the wrong word and is gone. Two small leftovers, neither changing anything: one code comment still calls the machine's settings the senders', and one corrected sentence is clumsily worded. Nothing to decide.
