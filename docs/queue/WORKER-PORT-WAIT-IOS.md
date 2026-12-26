state: done
started: 2026-12-26 00:44 UTC
heartbeat: 2026-12-26 02:13 UTC
by: Cd9R8jKu
outputs: claude/worker-port-wait-ios, 253304e95, PR 952

## Resume

2026-12-26 02:11 UTC: 253304e95: results and verdict pushed (no difference beyond noise; nothing changed); next: gate, draft PR into claude/viewer-scroll-hold-fix, ledger done
2026-12-26 02:01 UTC: ed81b47bd; counted run 51876902973 still running; next: read its artifact into the page
2026-12-26 01:41 UTC: ed81b47bd; counted run 51876902973 still running (3 rounds); next: read its artifact into the page, verdict, fix row or none, line doc, PR
2026-12-26 01:22 UTC: ed81b47bd: protocol amended after setup run 51873345576 (turns on one clock); counted run 51876902973 started; next: read its artifact into docs/app/evidence/worker-port-wait-ios.md §Results/§Verdict, raw rows to docs/app/evidence/worker-port-wait-ios/, then fix row or none, line doc, PR into claude/viewer-scroll-hold-fix
2026-12-26 01:06 UTC: 8e30b9d04 pushed; setup run 51873345576 (worker-port-wait-ios) in progress; next: read its artifact (gh api repos/dary-dc/wt-pacs/actions/runs/51873345576/artifacts), fix, then a counted push without [setup]
2026-12-26 00:50 UTC: 8e30b9d04: protocol page, page of two workers, job worker-port-wait-ios.yml, reader + test pushed as a [setup] run; next: read the setup run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/worker-port-wait-ios), fix, then a counted push without [setup]
2026-12-26 00:44 UTC: claimed. Next: the brief.

## Result

Done. Page `docs/app/evidence/worker-port-wait-ios.md` on `claude/worker-port-wait-ios` 253304e95, draft PR 952 into `claude/viewer-scroll-hold-fix`.
Theory (WebKit source, the simulators' own branches by build number, derived): a worker's port message takes the main thread
and a networking-process round trip on iOS 26; WebKit `main`'s direct worker-to-worker path is in no shipped branch.
Protocol pushed before the counted run (amended after setup run 51873345576, whose clock read whole ms): `ed81b47bd`.
Measured, run 51876902973, iOS 26.2/26.4/26.5 simulators, iPhone 16, 3 rounds, 27 visits, no miss: the port's turn longer
than a relay through the page in all 36 pairs, by 0.30–0.83 ms an ask turn and 0.63–1.27 ms a frame turn (1.2 MB by
transfer); a nested worker shortest in every cell. By the registered rule frames are within the port's own noise (beyond
in 1 of 6 cells): no difference beyond noise; nothing to change, said in the page, with why no fix row: under 1.3 ms a
frame turn against 33 ms a frame, simulator times, and the fix a structural rewiring of the workers.
Fixtures and limits: a page of two workers, not the viewer; scripted scroll and a 1.3 ms/16 ms stand-in hold; one shared
Mac runner; behaviour and order, no phone's time. Gate: lab part green; the product part needs the WASM build, not in
this container; CI's gate did not run. `viewer-scroll-hold.md`'s open line and `lines/app.md` updated in place.
For the owner: the iPhone's engine detours every message between our workers, measurably but by about a millisecond
per round trip on simulators, too little to rewire the workers for; a real-iPhone test of the viewer's frames would reopen it.
