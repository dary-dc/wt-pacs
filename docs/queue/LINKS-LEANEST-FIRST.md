state: done
started: 2026-12-27 15:00 UTC
heartbeat: 2026-12-27 15:07 UTC
by: eVPHstiW
outputs: claude/links-leanest-first, 390b08a33c, PR 1067

## Resume

2026-12-27 15:06 UTC: docs pushed (3efa7320f5); next: gate --quick --no-browser, draft PR into claude/app-docs-gather, done
2026-12-27 15:04 UTC: README §A pushed (272179c70c); next: page-kept-whole §1 rewrite (old claim quoted, two designs piece by piece, isolation and fallbacks, S23 numbers), then link-total-cost line 486 pointer, line doc, PR
2026-12-27 15:01 UTC: branch claude/links-leanest-first at 90916d34f (from claude/app-docs-gather); next: open official pages, rewrite README §A links table and page-kept-whole §1
2026-12-27 15:00 UTC: claimed. Next: the brief.

## Result

Done: text and design only; nothing built or run. Branch claude/links-leanest-first at 390b08a33c, draft PR 1067 into claude/app-docs-gather.
- README §A: the links are now ordered shared memory, message passing, the app's scheme, then sockets. Each has its formal name, its standing (androidx SharedArrayBuffer alpha 1.19.0-alpha04; message channel stable 1.1.0; WKURLSchemeTask stable, iOS 11), copies, threads crossed and what it needs. The processor figures are measured: one emulator and one S23.
- page-kept-whole §1 is corrected in place, the old claim quoted. The 1.30 was the ring before its journal; with the journal, shared memory costs 0.45 and 0.79 of ws (emulator, Rerun 3) and 0.37 and 0.77 of wt (S23). The section compares the loopback and app-session.ts piece by piece and covers isolation and the order of fallbacks. It carries the S23 sitting with wt's stalls, and ws's lower UI thread and peak memory.
- A gap in the lab shell (derived from the code, not run): it picks shared memory on the feature flag alone. The first version's rule is now written: shared memory only when the allowlist feature is offered and the page reports itself isolated. No fix row: no product shell exists yet, and every web view measured offered both features.
- Still to do (minor): §2 to §7 of page-kept-whole describe the loopback's form, and §2 says the first version drops the port's carrier.
- Gate: stops at its prerequisites here (no wasm-pack, nothing installed). Its docs steps run by hand: comment budget and line-doc size pass; the link and personal-path failures are all in files this row did not touch. CI did not run.
In plain words: the pages used to choose a local socket between the app and its page because shared memory once looked costlier. That figure predates the fix that made shared memory cheap; on the phone it now uses about a third to three quarters of the browser's own processor time. The pages now recommend shared memory, or message passing, first, and keep the socket as the fallback. The recommendation is this row's; the decision is yours.
