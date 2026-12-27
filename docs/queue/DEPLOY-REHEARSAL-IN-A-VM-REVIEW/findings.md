# DEPLOY-REHEARSAL-IN-A-VM, reviewed blind (2026-12-27)

Read: `claude/deploy-rehearsal-vm` `724874c50` (one file, `.github/workflows/deploy-rehearsal-vm.yml`, on `e341c5da2`);
ledger `docs/queue/DEPLOY-REHEARSAL-IN-A-VM/page.md` at `2975041841` and `6762de20b4`; its `run-52029909567/`; the run's
job and steps by `gh api`. The reviewer wrote none of it.

## Checked, each held

1. **Pre-registered before the run** (measured, git and `gh api`): `2975041841` pushed 00:10:18 UTC; run 52029909567
   created 00:13:04 at `724874c50`; `6762de20b4` only adds lines below §Before the run (58 added, 0 removed).
2. **The commands are the page's blocks.** Each of the ten scripts in `scripts/`, past its three settings lines, was
   rebuilt here from `deploy/BY-HAND.md` at `e341c5da2` (unchanged on the branch) and at `6cd68d1ae`, by the same tag
   extraction, plus `proof.sh` and the workflow's few added lines: all eight phase scripts byte-equal. The added lines
   are the page's §7 prose (`ufw allow 4433`, `ufw delete allow 4433`), report sends and counts, `came_back`, and `renew`.
   Not run: `handover` (§A host whose nginx another program manages) and the way back during an undo, both outside the brief.
3. **Each reboot happened** (raw rows): boot id `f525b368…` → `f46d338d…` → `36905027…`; `uptime -s` 00:16:10 then
   00:16:37; the server `restarts=0`, started 9 s and 8 s after boot, by `--restart unless-stopped`, no command.
   `-previous` `Exited (0) 24 seconds ago` at 00:16:22 = its `docker stop` in `update.log` at 00:15:58, not the shutdown.
4. **Claims against the rows.** Ten fills, each "every frame complete, exact and drawn"; WebTransport 1 325–1 371 ms,
   WebSocket 363–398 ms (recomputed). Swaps `docker stop`/`rm -f` to `link`: 4.26, 4.23, 4.25 s. Page outages 12.4 and
   11.6 s, only in the reboot phases; the 9.9 s in `old` is before its site existed. TCP 4433 under `f893d7743` is
   `000` in every row (one `404` in `back` is before its `rm -f`). Firewall `000` then `404` on TCP 4433, 80 `000` both.
   `kept` counts and the folder owners (33 then 10001, `0700`) as the table says; no `FINDING` line in any log.
5. **Not called the lab host's**: the page's limits, verdict and owner paragraph each say it is not, and leave the
   stand-in to the owner. Nothing here touched the lab host or HOST-LOCK.

## Minors (none blocks; for the row that gathers minors)

* m1. `page.md` and the Result say the snapshot is 56 lines; `found.txt` and `after-undo.txt` are 58 each (equal).
* m2. §Before the run is headed "written 2026-12-27 00:30 UTC"; its commit is 00:10:18, before the run. The time is wrong,
  not the order; a reader of the heading alone would think the page came after the run (00:12–00:18).
* m3. `machine.txt` lacks the nginx version (`nginx -v` writes to stderr); 1.24.0 is read from the phase logs' `v=1.24.0`.
* m4. The output branch has no `docs/lines/` update (procedure step 7); its only file is the workflow.
* Note, not a fault: WebTransport fills ~3.5× the WebSocket's through QEMU's user-mode network; the page compares
  phases only, never the transports, so no arm's time is claimed.

ready to merge: claude/deploy-rehearsal-vm, 724874c50
