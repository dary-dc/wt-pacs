state: done
started: 2026-12-27 18:34 UTC
heartbeat: 2026-12-27 19:02 UTC
by: sXU399x3
outputs: claude/iphone-named-buffer-live, 0b08523fe, PR 1074

## Resume

2026-12-27 19:01 UTC: docs written and pushed (results, verdict, link in words, corrections in link-share-or-pass, leanest-link, ways-into-an-app, routes-compared, README); next: draft PR into claude/app-docs-gather, line doc app.md (89 bytes room), gate, done
2026-12-27 18:59 UTC: job 2 run 52155015626 at 7a22a23b2 reached done on iOS 27.2: live (both live and liveOff held string A->B), worker no webkit, buffer16+loop16 1.19 ms/MiB vs scheme 3.0, copy 0.19; rows pushed b91c86c99; next: write §iOS 27 results/verdict/protocol in iphone-memory-doors.md, correct link-share-or-pass §2.2 (alignment), leanest-link S4, ways-into-an-app a13, line doc; PR
2026-12-27 18:49 UTC: job 1 (52153548953 at dca8ebf76) stopped before launch, a 60 s limit after boot/install; 7a22a23b2 times each simctl step; job 2 = run 52155015626 running; next: its artifact named-buffer-live, progress.txt says the step it reached; one job left after it
2026-12-27 18:37 UTC: dca8ebf76 pushed (harness on the 27.2 path, scheme and live arms, amendment); job 1 = run 52153548953 on xcode-27 running; next: read its artifact named-buffer-live (gh api runs/52153548953/artifacts), then results into iphone-memory-doors.md §iOS 27
2026-12-27 18:34 UTC: claimed. Next: the brief.

## Result

Done. The doors app ran on GitHub's iOS 27.2 simulator (xcode-27, Xcode 27.3, WebKit 8625.2.8.10.7, iPhone 16) on the ios-paint-steps harness: counted run 52155015626 at 7a22a23b2, amendment pushed before it at dca8ebf76; setup job 52153548953 (stopped in the simulator's steps before any launch). Two of three runner jobs used.
Measured: iOS 27's named buffer is live: the app's write after sharing shows in a fresh string and in one held from before, page-aligned and 16 bytes in (P1 holds aligned, refuted unaligned); our worker has no webkit (P2 holds); string into bytes by the plain loop 1.19 ms a MiB against the app's scheme 3.00 and a plain copy 0.19, arms interleaved on one runner (P3 holds; P7 refuted). Mutants failed every arm they touch.
Source opened at the simulator's train WebKit-7625.2.8.10.7: wrapMap of any read-only span, MAP_MEM_VM_SHARE. The link in words (one ring shared once, the page told by a script message, its answer frees the slot, a full ring stops the app reading the network): theory, not tried.
Corrected in place: link-share-or-pass, leanest-link-on-the-iphone, ways-into-an-app, routes-compared, docs/app/README.md. Docs in docs/app/evidence/iphone-memory-doors.md §Results iOS 27.2, §Verdict, §The named buffer as a link.
Fixtures and limits: one simulator, one runner, five rounds, 1 MiB; behaviour, times only between arms of one job; no iPhone. Container gate stops at its prerequisites (no WASM client build); comment budget, links and line-doc size pass; CI did not run on this PR.
No fix row: nothing in the product reads either path; the arm goes to the total-cost trial's form with the data channel.
For the owner: on iOS 27 the app can share one memory region with our page live, so every picture can go through it; only the page's main thread can read it, as text it turns back into bytes, still under half the time of the app's present scheme. No decision is asked.
