state: done
started: 2026-12-27 00:22 UTC
heartbeat: 2026-12-27 00:26 UTC
by: qtUvuU3g
outputs: claude/work-ledger cdf7a3e5d9 docs/queue/DEPLOY-REHEARSAL-IN-A-VM-REVIEW/findings.md; ready to merge: claude/deploy-rehearsal-vm 724874c50; no PR

## Resume

2026-12-27 00:23 UTC: 00:30 UTC: claimed; pre-registration checked (297504184 at 00:10 before run created 00:13, only additions after). Next: raw logs vs page blocks, boot ids, claims; findings to docs/queue/DEPLOY-REHEARSAL-IN-A-VM-REVIEW/findings.md
2026-12-27 00:22 UTC: claimed. Next: the brief.

## Result

**Done, no blocker: ready to merge: claude/deploy-rehearsal-vm, 724874c50.** Findings: `docs/queue/DEPLOY-REHEARSAL-IN-A-VM-REVIEW/findings.md`.
1. Pre-registered (measured): the page at ledger `2975041841` (00:10:18 UTC) before run 52029909567 (created 00:13:04); the results only add lines.
2. The commands are the page's blocks: all eight phase scripts rebuilt here from `deploy/BY-HAND.md` at `e341c5da2` and `6cd68d1ae` are byte-equal to the ones run; the rest is the page's §7 prose (`ufw allow 4433`) and the counting helpers.
3. Both reboots happened: the boot id changed each time (`f525b368…` → `f46d338d…` → `36905027…`) and the server came back with no command (`restarts=0`).
4. Every claim recomputed from the raw rows: ten exact fills, swaps 4.23–4.26 s, page outages 12.4 and 11.6 s only in the reboots, the firewall rows, the report counts.
5. The page calls none of it the lab host's.
Minors m1–m4 (a 56 for 58 line count, a wrong time heading the pre-registration, nginx's version missing from `machine.txt`, no line-doc update), for the row that gathers minors. No fix row.
Fixtures: one QEMU/KVM Ubuntu 24.04 machine on one GitHub runner, QEMU's user-mode network through loopback, Chromium only, one run.
**For the owner:** I checked the virtual-server rehearsal of your by-hand page without having written any of it. It ran exactly the commands your page gives. The two restarts really happened. Every number in its report matches the raw logs. Four small wording slips, nothing wrong with the page or the product. Merging it, and whether it can stand in for the lab host, are your decisions.
