state: done
started: 2026-12-25 13:46 UTC
heartbeat: 2026-12-25 13:58 UTC
by: TE9NWGEu
outputs: claude/iphone-by-the-minute, 44fec3bc3, PR 881

## Plan

Decides: whether the owner can have decision.md §Owed 3 (the page kept in a WKWebView on one real iPhone) without buying a phone.
Options, simplest first: (1) a borrowed iPhone and a Mac (Xcode, free signing); (2) a used iPhone bought; (3) a device cloud let by the
minute: AWS Device Farm, BrowserStack, Sauce Labs, Firebase Test Lab, others with real iPhones.
Rules one out: a need not met (iOS 26/27; our own app installed; memory of the web content process or a kill read back; Safari on the
same phone; the page reaching our server over UDP; a reset phone; what leaves us). Not found is not met.
Read: each service's own current pages, quoted verbatim with URL and date; Apple's for signing and price. No account, no trial, nothing sent.
Output: docs/app/evidence/iphone-by-the-minute.md on claude/iphone-by-the-minute (from claude/channels-joined): one table needs x services,
the cheapest way that meets every need, its cost (derived), the owner's steps by hand; line doc; draft PR into claude/channels-joined.
Checked by: every met and price has its quote and link; the blind review reopens them.

## Resume

2026-12-25 13:57 UTC: page pushed at 44fec3bc3 on claude/iphone-by-the-minute; next: gate --quick --no-browser, draft PR into claude/channels-joined, done
2026-12-25 13:47 UTC: plan pushed; three readers on the services (AWS; BrowserStack and Sauce Labs; Firebase, others, Apple, used phone). Next: write docs/app/evidence/iphone-by-the-minute.md on claude/iphone-by-the-minute from their quotes
2026-12-25 13:46 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: `docs/app/evidence/iphone-by-the-minute.md` on `claude/iphone-by-the-minute` 44fec3bc3, draft PR 881 into `claude/channels-joined`.
Sources only, nothing opened, started or sent. Twelve needs of decision.md §Owed 3 against AWS Device Farm, BrowserStack, Sauce Labs,
Firebase Test Lab, TestingBot, TestMu AI, Kobiton, and a borrowed or used iPhone with a Mac; each met cell quoted from the service's own page.
No let phone was found to read the web content process's memory (N4): Instruments only at Sauce Labs, private phones, to iOS 16; no service
says anything of UDP (the cell as built needs only TCP). Firebase Test Lab shuts down 2027-09-30 and caps a test at 45 min.
Cheapest way meeting every need: a borrowed iPhone 11 or newer on iOS 26/27 and a Mac with Xcode, free Personal Team: $0 (N4 by Instruments: theory).
Next cheapest: AWS Device Farm's one-time 1,000-minute trial, $0 for 3 h ($30.60 after, derived), everything but the memory and UDP.
Used iPhone 11 from $173 (snapshot), one model's memory limit only. No fix row: the shell's missing web-process-ended log is the cell kit's, already queued.
Gate: --quick --no-browser stopped at prerequisites (no wasm-pack in the container); docs steps run by hand green but 3 unresolved links in untouched files; CI did not run.
Plain words: an afternoon with a lent iPhone and a Mac answers the whole question for free; rental services answer all but the page's memory.
Owner's: whether to borrow a phone (and which Mac), or open an AWS account for the trial.
