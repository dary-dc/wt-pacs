state: blocked
started: 2026-12-24 03:25 UTC
heartbeat: 2026-12-24 05:03 UTC
by: 5bTui8LC
outputs: claude/app-client-cost 10d5d65d8, no PR (refused)

## Resume

2026-12-24 05:03 UTC: results pushed 10d5d65d8; next: draft PR into claude/app-options, done
2026-12-24 05:01 UTC: counted run 51510052099 on 4faf52b55 in its rounds; next: rows, results, verdict, PR
2026-12-24 04:44 UTC: counted run 51510052099 on 4faf52b55 in progress; next: rows, results, verdict, PR
2026-12-24 04:33 UTC: pilot 3 (51506861310) all exact; counted 7-round run pushed 4faf52b55; next: wait for it, commit rows to docs/app/evidence/client-cost-emulated/, results + verdict, README Open 5 line, PR into claude/app-options
2026-12-24 04:11 UTC: pilot 2 (51503944924): K and C exact, B refused (origin); fixed e9809c40c [pilot] with --allow-origin; next: read its run, then the counted 7-round commit
2026-12-24 03:51 UTC: pilot 1 (51501356995) failed at the provider's name; fixed cb625e6de [pilot]; next: read its run, then the counted 7-round commit
2026-12-24 03:44 UTC: pilot run 51501356995 on b5a68623e in progress; line doc dae19bde4; next: read its artifact app-client-cost, fix, push the counted 7-round commit (no [pilot])
2026-12-24 03:33 UTC: harness + workflow pushed b5a68623e [pilot, 1 round]; local gate stops at its prerequisites (no WASM client build in this container), CI's gate read instead; next: read app-client-cost run on b5a68623e, fix, then a counted 7-round push
2026-12-24 03:28 UTC: protocol pushed e1ca95c94 on claude/app-client-cost; next: lab/app-client-cost/ harness + .github/workflows/app-client-cost.yml, push, read run
2026-12-24 03:25 UTC: claimed. Next: the brief.

## Result

blocked: the measurement is done and pushed, but opening the draft PR into `claude/app-options` was refused (auto mode stopped the PR-create call); no PR exists.
Protocol pushed before any run at `e1ca95c94`; counted run 51510052099 at `4faf52b55`, 7 rounds, seeded order, 21 of 21 visits exact (56 of 56 frames by digest; Compose's paints worst |Δ| 0); three pilots recorded, none counted.
Fixtures: one Android 16 (API 36) x86_64 emulator, 4 GB, swiftshader, on one 4-processor ubuntu-24.04 runner; WebView and Chrome 133.0.6943.137; dbts_a1, 56 frames; cold visits. Ratios on that runner only, never a phone's.
Measured, the page kept ÷ Compose: PSS 1.98 × at peak (1.78–2.12), 1.56 × after (1.55–1.68), processor 1.73 × (1.65–3.56); the web view's renderer 78 % of its peak. Chrome ÷ the page kept: 1.01–1.05 ×.
P1 and P2 hold, P3 holds narrowly: memory and processor stay in the family choice; the phone's own check goes to the owner's list. Nothing to fix: the cost belongs to the family.
Compose's processor time takes two values (about 230 ticks in 2 rounds, about 440 in 5); not explained here.
Pages: docs/app/evidence/client-cost-emulated.md (results, verdict, plain words); README §Open 5, routes-compared §3 and docs/lines/app.md updated; raw rows in docs/app/evidence/client-cost-emulated/run-51510052099-4faf52b55/.
Local gate stopped at its prerequisites (no WASM client build in this container); the job ran green on CI.
Owner: open the draft PR claude/app-client-cost → claude/app-options (title "App: what each family costs the device, on one emulator"), or allow the worker's PR step; then APP-CLIENT-COST-EMULATED-REVIEW can run.
