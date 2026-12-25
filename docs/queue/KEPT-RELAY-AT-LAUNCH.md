state: started
started: 2026-12-25 17:38 UTC
heartbeat: 2026-12-25 18:39 UTC
by: akLGaEyP
outputs: claude/app-shell-phone-cell, 400bb0c6a, PR 844

## Plan

The brief's own plan, made concrete (simplest first):
1. A patch against `63d2333c8`, `lab/app-client-cost/kept-relay.patch` on the output branch: `Carrier` takes the relay's URL,
   `MainActivity` reads the optional launch extra `relay` (default `Carrier.RELAY`, the emulator's address) and records it in `native`.
   A patch rather than a commit on the kept branch: this row pushes only its own branch, and the patch is the diff the brief asks shown.
2. The workflow applies it to the `kept` checkout; the kit's kept APKs are built with the default replaced by `ws://192.0.2.1:47100/`
   (RFC 5737, serves nobody), as the fallback form's server was: the kit works only through the extra, on the emulator and the phone alike.
3. `lab/app-client-cost/run.sh` always passes `--es relay ws://127.0.0.1:$RELAY_PORT/` (its `adb reverse` already serves both), and
   stops loudly after the first page-kept visit whose relay saw no session (`relay.log`).
4. Checked by: the CI dry run (both series reach the relay at 127.0.0.1, the default unreachable) and a mutant step (the extra dropped:
   run.sh must exit non-zero at round 1's page-kept visit with its message). Every APK of the kit searched for `10.0.2.2` and
   emulator- or runner-only paths. Cleartext: the kept manifest's `usesCleartextTraffic="true"` covers 127.0.0.1.
5. Docs: `client-cost-emulated.md` §On a phone item 3 and the commands corrected in place, new SHA-256; plan page A3 noted.

## Resume

2026-12-25 18:39 UTC: 2026-12-25 18:39 UTC: run 51823578306: the dbts_a1 dry run passed through run.sh's relay check (the extra at 127.0.0.1); the mutant and later steps running. Next: as before.
2026-12-25 18:20 UTC: 2026-12-25 18:20 UTC: CI gate run 51825044348 green on 400bb0c6a. Run 51823578306: kit built, emulator dry runs under way (A5 now; the cost dry runs and the mutant next). Next: as before.
2026-12-25 18:02 UTC: 2026-12-25 18:02 UTC: 400bb0c6a pushed (docs items 1 and 3). Run 51823578306: series done, the patch step applied; android job building. Gate run 51825044348 on 400bb0c6a. Next: the run's dry run and mutant, the kit's sums into client-cost-emulated.md and viewer-in-app-shell.md's kit line; plan page A3; line doc.
2026-12-25 17:53 UTC: 2026-12-25 17:53 UTC: waiting on run 51823578306 (faa0c1e09); docs item 1 and 3 drafted in the work tree, unpushed until the run's sums. Next: as before.
2026-12-25 17:42 UTC: 2026-12-25 17:42 UTC: faa0c1e09 pushed; app-shell-phone-cell run 51823578306 and gate run 51823586034 running on it. The local gate cannot run here: wasm-pack is not in this container (client/transport/wasm/build.sh), nothing installed; CI's gate is read instead. Next: read run 51823578306 (dry run, mutant step, SHA256SUMS from phone-kit), then client-cost-emulated.md §On a phone items 1, 3, sums; plan page A3; docs/lines/app.md.
2026-12-25 17:41 UTC: 2026-12-25 18:05 UTC: faa0c1e09 on claude/app-shell-phone-cell: kept-relay.patch, run.sh's extra and loud stop, workflow's patch step and mutant. Next: read the app-shell-phone-cell workflow run on faa0c1e09 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-shell-phone-cell), then the docs (client-cost-emulated.md §On a phone item 3, commands, SHA-256; plan page A3), gate.
2026-12-25 17:38 UTC: claimed. Next: the brief.

## Result
