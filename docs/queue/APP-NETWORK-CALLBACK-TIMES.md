state: done
started: 2026-12-24 20:51 UTC
heartbeat: 2026-12-24 21:20 UTC
by: LD158GPq
outputs: claude/app-network-callback-times, 33bb68470, PR 830

## Resume

2026-12-24 21:14 UTC: Draft PR 830 into claude/release-v0 at 917c5826d; waiting on CI rerun 51667972224 at c66b292ba, then ledger done.
2026-12-24 21:13 UTC: c66b292ba: emulator run 51665989757 read, rows committed, reader fixed (17 mutants killed), page Results written. Next: CI rerun check, line doc, draft PR into claude/release-v0, ledger done.
2026-12-24 20:59 UTC: 8605873c5: workflow pushed; next: read its run (gh api actions/runs?branch=claude/app-network-callback-times), commit rows to docs/native/evidence/network-callback-times/, write Results.
2026-12-24 20:59 UTC: 18462c23e: page pre-registered (docs/native/evidence/network-callback-times.md); app e61f9b411; reader 229c7b37d. Next: workflow .github/workflows/network-callback-times.yml push, read the run, commit its rows, Results.
2026-12-24 20:56 UTC: 229c7b37d: reader lab/devices/callback_times.py + test (12 mutants killed), phone_net TZ=UTC + rule + NetworkCallbacks tag. Next: the app lab/devices/network-callbacks, then page docs/native/evidence/network-callback-times.md pushed before the CI workflow.
2026-12-24 20:53 UTC: Claimed 20:52; branch claude/app-network-callback-times from release-v0 c5089e005 (not pushed yet). Next: app lab/devices/network-callbacks, reader + tests, page docs/native/evidence/network-callback-times.md, CI workflow.
2026-12-24 20:51 UTC: claimed. Next: the brief.

## Result

Done: `claude/app-network-callback-times` at `33bb68470`, draft PR 830 into `claude/release-v0`.
Built: `lab/devices/network-callbacks/` (a minimal Android app; a foreground service logs the default network's and Wi-Fi's callbacks with the wall and boot clocks); `lab/devices/callback_times.py` (D_os per switch, from ConnectivityService's decision line to the first default onAvailable, all on the phone's wall clock; void if the app is neither in front nor in its service, if the wall clock stepped, or if no OS event explains a callback); its test is in the gate, 17 mutants killed; phone_net.py's ip monitor now runs in UTC and logs rules.
Page `docs/native/evidence/network-callback-times.md`, pushed at `18462c23e` before the run.
Emulator behaviour (Android 16, run 51665989757, rerun 51667972224): every event exists; front 8 and service 8 switches heard, none void; neither 8 void; at Wi-Fi off the default's onLost comes before the decision line in 8 of 8.
No time from the emulator is a phone's. k stays open until the phone run beside sitting B's switches. iPhone: unknown, since no system line exists to anchor against.
The local gate stopped at its prerequisites (the WASM package is not built in this container).
Nothing to fix: the run found nothing wrong to fix. Its finding (onLost before the decision) is input for the review and for first-version §1.
In plain words: we now have the tool that will tell us how fast Android tells an app that Wi-Fi went away. That decides whether the app keeps one image ready ahead or two. The tool works on the emulator. The number itself waits for the phone.
