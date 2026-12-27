state: started
started: 2026-12-27 19:50 UTC
heartbeat: 2026-12-27 22:02 UTC
by: Pah8PrjW
outputs: claude/iphone-named-buffer-link 107474ddc, PR 1080

## Plan

Decided: whether iOS 27's named buffer is the iPhone's link in route A (`iphone-memory-doors.md` §The named buffer as a link).
Simplest form: one ring of page-aligned 1 MiB slots (the 7626 tag shares only page-aligned spans, LIVE-REVIEW B1), mapped
twice by the shell, the read-only view added once as `ring`. The shell's carrier (Swift, standing in for our Rust: it
relays the loopback relay's messages as the scheme carrier does) writes each media message into free slots, splitting
one larger than a slot, and tells the page by `callAsyncJavaScript` (dial, slot, length: numbers only); a script the
shell injects reads the slot on the main thread into an `ArrayBuffer`, transfers it to our worker on the port link's
own protocol, then answers so the slot is free. A full ring stops the carrier's `receive`. So `app-session.ts` needs no
change: the page sees `port:` with no shared memory, as Android's messages link. iOS 26: no `addBuffer`, the shell picks
the scheme. Arms, interleaved by seed on one iOS 27.2 simulator (xcode-27 runner): buffer, scheme, loopback ws.
Checks: the viewer check with the sawtooth trace (a fill and a scroll, exact by digest) per arm; a slow page (answers
delayed) on a 4-slot ring: still exact, the shell's count of full-ring waits over 0, no slot written while owed; the
mutant (a slot freed at its notice, not its answer) with the slow page must fail the digest; the load visit per arm
(main-thread gaps a MiB, step paints during the fill). Proof of what carried the bytes: the shell's counters by carrier.
Protocol page `docs/app/evidence/iphone-named-buffer-link.md` pushed before the counted run. Behaviour; ratios in one job.

## Resume

2026-12-27 22:02 UTC: 22:05 UTC: results at 107474ddc, PR 1080 draft, fix row FIGURES appended (75c552708); next: ledger.py done
2026-12-27 21:58 UTC: 23:35 UTC: counted run 52171714477 still in its visits; next: read with named_link_table.py, commit rows, results, docs, PR
2026-12-27 21:28 UTC: 22:55 UTC: counted run 52171714477 at 2e610df49 going; next: read with named_link_table.py, commit rows, results, docs, PR
2026-12-27 21:08 UTC: 22:35 UTC: setup 52167115713: every arm answered, buffer exact 56/56 but its whole-ring string costs 1.4 ms a notice; amended (buffer-slots arm) at 2e610df49; counted run going; next: wait (HOST n/a, gh api runs), read with lab/viewer-shell/ios/named_link_table.py, results
2026-12-27 20:57 UTC: 21:55 UTC: setup run 52164673714 iOS 27.2: ws exact 56/56, buffer and scheme failed on the missing app-session.js (fixed); setup run 52167115713 going; next: read it, push the reader without [setup] for the counted run
2026-12-27 20:29 UTC: 21:20 UTC: setup run 52164673714: iOS 26.5 auto picked the scheme (no named buffer), but the page's app-session.js was not built (--product); workflow fixed at 2c704ca95, next setup run queued behind the iOS 27 job; next: read iOS 27 rows, then the counted run
2026-12-27 20:10 UTC: 20:55 UTC: setup run 52163333078 stopped at the build (open() shadowed); fixed at 536f965cd, setup run 52164673714 going; local gate cannot run (no WASM client in this container, no wasm-pack; nothing installed); next: read the run, fix, counted run
2026-12-27 19:58 UTC: 20:35 UTC: built at 49839e3b8 on claude/iphone-named-buffer-link (NamedLink.swift, named-link.js, named-link.sh, workflow, protocol page); setup run going; next: read run, fix, counted run, results
2026-12-27 19:50 UTC: claimed. Next: the brief.

## Result
