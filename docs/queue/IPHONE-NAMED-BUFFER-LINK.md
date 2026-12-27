state: done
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

Done (provisional verdict): `claude/iphone-named-buffer-link` at 107474ddc, draft PR 1080 into `claude/app-docs-gather`; page `docs/app/evidence/iphone-named-buffer-link.md`, protocol and amendment pushed before counted run 52171714477 (at 2e610df49).
Built: a ring of 1 MiB page-aligned slots shared once (`NamedLink.swift`); the shell's Swift carrier stands in for our Rust. The page's side is `named-link.js`, which looks like the existing port link, so `app-session.ts` is unchanged. `--link auto` falls back to the scheme where the system has no buffer.
Measured (simulators only: behaviour and ratios within one job). iOS 27.2 on xcode-27 and 26.5 on macos-26; series dbts_a1, 56 frames; 3 rounds, arms interleaved.
- Exact, a fill with the sawtooth's steps: buffer 3/3, buffer-slots 3/3, ws 3/3, scheme 2/3. The scheme's miss was a fill stalled at 28 of 56, none inexact. Each arm's bytes came over its own carrier only.
- Slow page on 4 slots: exact, 1093 full-ring waits, 0 overwrites. Mutant (slot freed at notice): 18 overwrites, no frame received; the check fails.
- Main thread by meter, ms a MiB, vs the scheme where both were exact: buffer-slots 0.92 and 0.89 ×, inside the spread between rounds. One buffer for the whole ring: 1.6–1.9 ×, because its string costs 1.3 ms a notice. ws: 0.68 and 0.86 ×.
- iOS 26.5: auto took the scheme, 56/56 exact.
Not tested: Q5 (a step painted while a fill crosses). The load visit's 4 s settle let the fill end first in 34 of 36 phases.
Verdict: on iOS 27, the named buffer with each slot as its own buffer is the iPhone's link; the scheme where there is none. Provisional until Q5 and an iPhone.
Appended: IPHONE-NAMED-BUFFER-LINK-FIGURES and its review, to put the link's figures beside PR 1074's 1.19 ms a MiB.
Gate: the local `scripts/gate.sh --quick` stops at its prerequisites (no WASM client, no wasm-pack; nothing installed). CI's gate did not run. Comment budget and links pass.
For the owner: on iOS 27 the app can lend the page its memory. Our viewer ran on that exact, at about the page cost of today's app address, so long as each 1 MiB place is read on its own. It is the iPhone link to use on iOS 27, keeping today's for older iPhones. Still owed: a scroll measured during loading, and a real iPhone.
