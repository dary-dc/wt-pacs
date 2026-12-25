state: started
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 19:27 UTC
by: qhAm2DH2
outputs: claude/link-total-cost 2e31d342d, PR 908

## Plan

Decides: a link's processor seconds a gigabyte within 10 % of the page's own WebTransport's, or the extra named (the brief).
1. Branch: `claude/link-total-cost` from `claude/app-docs-gather`, `claude/app-trial-no-socket` merged in (done, 5c69e7678).
2. Page `docs/app/evidence/link-total-cost.md`: decision, outcomes, predictions (theory from `local-link-cost.md` §2 and §6), arms,
   metrics, order, void rule, fixtures and limits; pushed before the first counted run.
3. Consumer `lab/link-total-cost/`: one page in the shell's web view, the shipped downloader (`DownloaderClient`), fills of
   `dbts_a1` until 1 GiB, decode off then on; per arm the client `ts` (WebTransport), `app` over port or shared memory, `ws`.
   Server and relay on the device itself (x86_64 builds on the emulator, arm64 for the phone kit), so every process is the device's.
4. Sampler: PSS and per-thread ticks of every process of the app (app, web view's renderer and services, our relay), the main
   threads (the app's, `CrRendererMain`) apart; `read.py` sums them, with a test, mutated.
5. CI: `.github/workflows/link-total-cost.yml` (emulator; macOS simulator for scheme and loopback), push to this branch only.
   Android scheme: not in this shell (named, owed).
6. Phone part: the arm64 APK and binaries in CI with SHA256SUMS, the commands, the table and void rule pushed before.
7. Results, verdict with scope, the plain-prose explanation; line doc; draft PR into `claude/app-docs-gather`.

## Resume

2026-12-25 19:27 UTC: run A results written (2e31d342d); Android rerun B 51834925817 at 3ab256512 (ring fixed) in kit/emulator; next: B's rows into the page, verdict, plain words, fix row for the UI-thread carrier, ledger done
2026-12-25 19:15 UTC: counted run A 51829363867 at 46a70137a read (rows committed 96de2526e, f37bbde91): Android port 0.99x, ws 0.96x, shared 1.17x of wt decode off; decode on all within; shared had 3 corrupt frames in 2 of 5 visits: the ring's skip credited early (fixed 3ab256512); Android rerun B 51834925817 running; next: read B, write Results/Verdict
2026-12-25 18:56 UTC: counted run 51829363867 at 46a70137a in its rounds (both systems); PR 908 draft; next: read artifacts, Results/Verdict/plain words, ledger done
2026-12-25 18:30 UTC: draft PR 908 into claude/app-docs-gather; counted run 51829363867 at 46a70137a running; next: read its artifacts, Results, Verdict, plain words in link-total-cost.md, then ledger done
2026-12-25 18:29 UTC: counted run 51829363867 at 46a70137a started (5 rounds, 1 GiB a visit; Android 8 visits a round, iOS 4); app client's telemetry and close fixed (contract passes); next: read the counted run's artifacts (gh api runs/51829363867/artifacts), write Results, Verdict, plain words; line doc; draft PR into claude/app-docs-gather
2026-12-25 18:19 UTC: Android setup run 51825997931 exact on all 8 visits; fills window bracketed by idle (b-commit), protocol updated; waiting on the iOS job of 51825997931 (scheme with the stall watchdog); next: the counted run, a push without [setup]
2026-12-25 18:02 UTC: setup: android hung at the device server's start (adb shell held open), fixed 26c3b63b9 (run 51825997931 queued); run 51822882722 (774142992) for its iOS job with the stall watchdog; next: read them, then the counted run
2026-12-25 17:35 UTC: setup: iOS ws exact (4 fills, decode on 224 of 224), iOS scheme held to the deadline after 4 fills reached the page side (relay log); stall watchdog added 774142992; android setup run 51820007778 running; next: read both setup runs, then the counted run
2026-12-25 17:14 UTC: setup run 51818218967: kit built (both Android ABIs), android exit 143 (pkill matched its own shell), fixed aa52b4062, run 51820007778 queued behind the iOS job; next: read both, then the counted run
2026-12-25 17:00 UTC: protocol pushed 4ec2a20e3; setup run 51818218967 at 14717c5bd in progress; next: read it (gh api runs/51818218967/jobs), fix, then the counted run
2026-12-25 16:58 UTC: setup run pushed at 14717c5bd (workflow link-total-cost.yml, lab/link-total-cost/); next: read the setup run, write docs/app/evidence/link-total-cost.md (protocol) and push before the counted run
2026-12-25 16:44 UTC: merged app-trial-no-socket into claude/link-total-cost 5c69e7678 (conflicts resolved, race left out); next: gate --quick, then protocol page pushed before any run, then CI workflow
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result
