state: done
started: 2026-12-27 19:48 UTC
heartbeat: 2026-12-27 19:53 UTC
by: HNMsBbxQ
outputs: claude/route-a-downsides, c4c6bf1e7, PR 1072

## Resume

2026-12-27 19:51 UTC: page corrected at 0f4c558956 on claude/route-a-downsides; next: line doc, scratch merge onto claude/app-docs-gather and its line-doc size step, then done
2026-12-27 19:48 UTC: claimed. Next: the brief.

## Result

Done 12-27. `docs/app/evidence/route-a-downsides.md` corrected in place on `claude/route-a-downsides` (0f4c55895, line doc c4c6bf1e7; PR 1072, draft into `claude/app-docs-gather`, not merged). Text only, nothing run.
Every place that named the loopback WebSocket as the first version's link now gives `page-kept-whole.md` §1 at `c523860f46` (Android shared memory with its journal, else the port; the iPhone the scheme; the loopback the fallback), old words quoted: item 3 (the re-bind is the fallback's), item 4 (retitled, link by link), item 5 ("Does not use it" -> uses it), the table's rows 3, 4, 4', 5, and the plain words.
Each main-thread cost beside its link, run named: Android, the S23 sitting (kit run 51923069213; one phone, two rounds, loopback): app UI thread s a GiB journal 0.797/0.98, port 1.227/1.549, loopback 0.069/0.089 (11-12x and 17-18x the loopback's). iPhone, iOS 27.2 simulator run 52155015626 (behaviour, ratios in one job, no iPhone's time): the scheme 3.00 ms a MiB on the page's main thread, the named buffer 1.19 (not in the first version, designed not built), with that run's review caveats: the scheme's frame built per fetch (3.00 may be overstated), page alignment on the next WebKit train.
Reasons against the recommended form stated, not used to change it: the UI thread's cost under journal and port; the alpha library, the allowlist, untrusted contents. On the last, read the lab carrier (`carrier/src/lib.rs:64-74, 98-205`): a page-written journal counter is taken modulo the slot count and frame places are kept in Rust, so a hostile page can stall or spoil its own frames, not make our Rust write outside the mapping: nothing to fix. 9' gains PK §1's observed 16 KB dialog on the S23.
Scratch merge onto `claude/app-docs-gather`: line docs within 12 288 bytes (app.md trimmed to 12 279); links: the same 3 unresolved before and after. Gate not run (docs only); CI did not run.
Minor for the gathering row, no fix row: `page-kept-whole.md` §2 at c523860f46 still says "the port's carrier, which the first version drops", against its own §1.
For the owner: the downsides page now matches the reviewed choice. The first app on Android shares memory with the page (or passes messages), which puts more work on the app's own screen thread than the local socket did, though less processor overall; on the iPhone it uses the app's own address for the page, which passes each piece through both main threads. These are stated as costs of the chosen links, not reasons to change them. No decision is asked.
