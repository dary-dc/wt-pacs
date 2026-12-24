state: done
started: 2026-12-24 02:13 UTC
heartbeat: 2026-12-24 02:20 UTC
by: 783LXYCj
outputs: claude/one-downloader-design f8a51f948, PR 761 updated; EXACT-OWN-FILE-BUILD appended held

## Resume

2026-12-24 02:18 UTC: pushed 1b766419e (§6 of one-downloader-design.md, design.md, transport.md); next: line-doc size in a scratch merge onto claude/one-connection-trial, append EXACT-OWN-FILE-BUILD held, done
2026-12-24 02:16 UTC: read: series_tree/pipeline/planner at 84c71627d, pair.js, containers.md; next: rewrite §2 recommendation + new §6 in one-downloader-design.md, design.md line, transport.md
2026-12-24 02:13 UTC: claimed 02:16; reading server store/open, ingest, PR 771; next: §6 two files on one session in docs/client/evidence/one-downloader-design.md on claude/one-downloader-design
2026-12-24 02:13 UTC: claimed. Next: the brief.

## Result

Done. `claude/one-downloader-design` `f8a51f948` (draft PR 761 updated): `docs/client/evidence/one-downloader-design.md` §6 "The exact frames in their own file". The one-bundle recommendation is set aside in place, with what it was and why (the owner's separate files, not a measurement). `design.md`'s open line and the transport line doc are moved.
Three forms, simplest first (theory and read at `84c71627d`): (a) the operator pairs the files (a flag or a sibling name), about 30 server lines plus a second statement of the pair; (b) **recommended**: the manifest pairs them. The view's `exactSeries`, which ingest already writes, goes on the one dial as `?exact=`. That is about 28 server lines, 2 client lines, 0 ingest, nothing new to deploy, and 1.00× on disk. (c) MP4/MXF stored: (b) plus about 210 lines of parsers and their writers; the 10-13 measured verdict kept the `.sbnd`.
Proof (read): the page's `checkPair` already compares `sourceFingerprint`, and *lossless* is shown only on a digest match (`decoder.js:32-42`, `controller.js:385`). No server pair check and no pair digest are needed (theory).
PR 771: only the store depends on one file. Every built part, test and recount reading stands. Re-checking one file against two (CLEAN, LOSS; press and first picture) is in the build row.
Told apart: one rule each side, "entry ≥ N is exact", N from the view; the codecs stay apart in the decoder; the clinical rule is unchanged.
Appended, **held** for the owner: EXACT-OWN-FILE-BUILD and its review.
Fixtures: nothing built or run; line counts estimated; `dbts_b1` byte figures from earlier rows. Gate not run (docs only). The line-doc size passes on a scratch merge into `claude/one-connection-trial`.
For the owner: the lossless frames stay in their own file, as ingest writes them today. The page passes the lossless series' name, which it already reads, on its one connection. The server opens both files and serves lossless frame i as frame N + i. Everything the trial measured sits above that point and stands. Whether to build it (about 30 lines) is your call; the row is held.
