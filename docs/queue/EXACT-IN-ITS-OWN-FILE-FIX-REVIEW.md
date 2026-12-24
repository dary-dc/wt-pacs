state: done
started: 2026-12-24 03:48 UTC
heartbeat: 2026-12-24 03:50 UTC
by: SmLCQojq
outputs: findings docs/queue/EXACT-IN-ITS-OWN-FILE-FIX-REVIEW/findings.md; ready to merge claude/one-downloader-design 0c47a9242, PR 761 not merged

## Resume

2026-12-24 03:48 UTC: Reviewing 0c47a9242 on claude/one-downloader-design against docs/queue/EXACT-IN-ITS-OWN-FILE-REVIEW/findings.md; next: findings to docs/queue/EXACT-IN-ITS-OWN-FILE-FIX-REVIEW/findings.md
2026-12-24 03:48 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/one-downloader-design` `0c47a9242` (draft PR 761): no blocker, no major, two minors; findings in `docs/queue/EXACT-IN-ITS-OWN-FILE-FIX-REVIEW/findings.md`.
B1 closed: every count recomputed from §3 and §6.1 (theory counts, removed lines read): (a) +59, (b) +59 (+67 under `--series`), (c) +269, §3's E column matching; the decision is answered (simpler at run time, not in code).
M1 closed: `server.rs:219-229` at `84c71627d` returns the one store under `--series` before reading the URL, so (b) there needs (a)'s flag, as the page now says.
m1: E as built is server +89 −20 on its page, not +94, so the built-count aside is about +86, not +91 (the owner's "about 90" reads about 85); the headline +59 stands.
m2: MP4's cold open for the AV1 file is 172 µs against `sbnd2`'s 136, not 159 against 168 (those are HTJ2K and `sbnd1`); within the 1 ms rule, so the conclusion holds. Both minors for the row that gathers minors; no fix row.
Nothing else changed (three docs); a scratch merge onto `claude/one-connection-trial` is clean and every line doc within 12 288 bytes. Line doc not touched (a review pushes to no output branch).
Ready to merge: `claude/one-downloader-design`, `0c47a9242` (not merged, as the brief says). EXACT-OWN-FILE-BUILD stays held for the owner.
For the owner: the fix's sums are right. Keeping the lossless frames in their own file gives one connection and one downloader, and costs about 60 more lines than today. By the trial's real code it is about 85, a little under the page's 90. Your call on the held build rests on those numbers.
