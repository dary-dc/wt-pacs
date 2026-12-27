state: done
started: 2026-12-27 18:36 UTC
heartbeat: 2026-12-27 18:43 UTC
by: ezfcszBR
outputs: claude/app-figures-superseded, d210fbe6c2, PR 1073

## Resume

2026-12-27 18:41 UTC: 8a729bdebd: choices table in README, local-link-cost ranking withdrawn; next: checks (links, comment budget, line-doc size trim), PR, done
2026-12-27 18:40 UTC: 02887fde2a: 18 corrections pushed (README m1, gap 12, choice 3; decision.md, client-cost-emulated m2, routes-compared, resources-by-route, routes-without-a-link, link-total-cost, native design); next: sweep remaining evidence choices, README choices table, line doc trim, PR
2026-12-27 18:38 UTC: Branch claude/app-figures-superseded d02f54269c: route-a-phone-cost-idle (PRs 1069, 1070) with links-leanest-first (PR 1067) merged; next: sweep docs/app choices for superseded figures, add the choices table in README
2026-12-27 18:36 UTC: claimed. Next: the brief.

## Result

Text only; nothing run. `claude/app-figures-superseded` at `d210fbe6c2`, draft PR 1073 into `claude/app-docs-gather`. It is stacked on PRs 1070 and 1069, with PR 1067 (`c523860f46`, reviewed ready) merged in `--no-ff`.
* `docs/app/README.md`: a new section, *Each choice and the runs under it*, with 12 rows, each giving the choice, its figures, the run and date, and phone, emulator, simulator or theory. Two choices stand on theory alone: C before B on the iPhone, and iOS undecided.
* Corrected in place, old words quoted:
  - README: A's cost "not known" (m1), gap 12 "Run on emulators only", owner's choice 3 "loses on the total today".
  - `client-cost-emulated.md`: "is queued" (m2).
  - `routes-compared.md`: "not measured for any way on a phone".
  - `routes-without-a-link.md`: Android "(the loopback link)".
  - `local-link-cost.md`: the "loopback first on both" ranking, withdrawn.
* Later run noted beside the old figure ("since 2026-12-27"): the emulator's page-alone 1.98 × in `decision.md` (four places), `resources-by-route.md`, `routes-without-a-link.md` and `routes-compared.md` (route A on one S23: 1.33 × and 1.83 ×); `link-total-cost.md`'s verdict and plain words (shared memory is now the leanest with its journal); `docs/native/design.md` (the S23 journal figure).
* The brief's 1.30 was already handled in `page-kept-whole.md` §1 by PR 1067. With it merged, no page gives 1.30 without the journal's figure.
* Fixtures quoted: one S23 (Android 16, WebView 159), one series. The links sitting had two rounds, both ends on the phone, and its reference stalled in 3 of 4 visits. Route A's cost had seven rounds on close Wi-Fi with the loopback link. One emulator and the iOS 26 simulators order arms only.
* Gate: stops at its prerequisites here (WASM pkg). Links (the base's 3 unresolved), line-doc size (12 283 B) and personal paths (no hit in a changed file) pass by hand. CI did not run.
For the owner, in plain words: several app pages still gave choices that rested on older test numbers. The main one: the pages said the shared-memory link cost the most, but that was before it was fixed, and later tests (an emulator, then your S23) found it the cheapest. Each such sentence now gives the newer number beside the old one, and the app page has one table listing each choice and the test it rests on. Two choices rest on reasoning alone, and the table says so.
