state: done
started: 2026-12-02 05:06 UTC
heartbeat: 2026-12-02 05:24 UTC
by: UQtA4SVa
outputs: claude/docs-sync-release 90cbc2d60 (from claude/eval-release 014822c5e), draft PR 467 into claude/eval-release; DOCS-SYNC-RELEASE-REVIEW appended
## Resume
Done. PR 467 open as a draft; its review row DOCS-SYNC-RELEASE-REVIEW appended to the queue.
## Result
Docs only, corrected in place on claude/docs-sync-release (8 files, +91 -34): design.md Decided gains 12 rows for
Amendments 1-5 (name and status line, AV1 view label, scroll window, live metrics, PSNR/SSIM, one view, three
deliveries, resolution preview rule, fill or window, WebSocket from the URL and host network, 256 MiB line, window
v0), 5 old rows marked in place; Open rewritten (deliveries by link and size, the resolution preview's rule, what
round 2 left open, the cache's residue assumed, the label). Glossary: evaluation release, bench-verified, delivery,
resolution preview, scroll window (not "window": DICOM's VOI owns it); the quality label's words fixed (PR 457
missed it). defaults.md rows the week moves; README status line, toward bench-verified; cache-"off" lines PR 458
misses (client README 102, CLIENTS.md OPFS, design.html). Built state named by its PR (458 461 463 464 466,
claude/fit-switch). Checks: check_links 0 unresolved; gate --quick --no-browser OK 489 s (skips in PR 467). Trial
merges: clean with 460 462 463 464 466 451 window-v0; glossary adjacency conflicts with 458, 461, fit-switch
(keep both / keep fit-switch's). Fixtures and limits: none run; numbers are their sources' (one phone, one laptop,
one home Wi-Fi; three DBT volumes, one cloud host, software GPU; no ultrasound timed; no multi-GB series).
For the owner: the release's documents now say what you decided for this release, name what each answer means, mark
which defaults it moves, and the README's first screen says this is an evaluation release, not yet bench-verified,
and what is missing. Where the code is still in review, the page names the PR rather than claiming it is in.
Found for other rows: FIT-SWITCH adds no defaults.md row for ?delivery; PR 458 leaves the lines above.
