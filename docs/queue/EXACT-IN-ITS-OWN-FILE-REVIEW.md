state: done
started: 2026-12-24 03:30 UTC
heartbeat: 2026-12-24 03:33 UTC
by: n6GWeT8y
outputs: findings docs/queue/EXACT-IN-ITS-OWN-FILE-REVIEW/findings.md; EXACT-IN-ITS-OWN-FILE-FIX appended; PR 761 not merged

## Resume

2026-12-24 03:33 UTC: findings pushed (docs/queue/EXACT-IN-ITS-OWN-FILE-REVIEW/findings.md), fix row and review appended; next: ledger.py done --state done
2026-12-24 03:30 UTC: claimed; read §6 of one-downloader-design.md at f8a51f948; next: check each read citation at 84c71627d, findings in docs/queue/EXACT-IN-ITS-OWN-FILE-REVIEW/findings.md
2026-12-24 03:30 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/one-downloader-design` `f8a51f948` (PR 761), §6 of `one-downloader-design.md`: one blocker, one major, two minors; not merged, as the brief says. Findings: `docs/queue/EXACT-IN-ITS-OWN-FILE-REVIEW/findings.md`.
Holds (read at `84c71627d`): every cited line. Ingest writes `exactSeries`. The page checks the pair by `sourceFingerprint` and asks for a digest on each frame. E's side path already takes its digests from the exact series' own metadata, and *lossless* needs a matching digest. So no server pair check is needed, and a wrong file loses the label and never gets it falsely.
B1: the page's own decision ("simpler than today in code and in parts") gets no answer under separate files. §6 counts (b) only over E (+28 server, +2 client), and E is not today. Derived from the page's own theory counts, (b) comes to about +59 lines net against today (one bundle cured: +18, minimal: −3). The exact metadata fetch stays. It is still 1 worker, 1 session and 1 admission place.
M1: `?exact=` can be found "as the view is" only under `--root`. `--series` does not read the URL (`server.rs:219-229`), and the pair deploy, the dev server and the lab harnesses all run `--series`. Under `--series` the page's "nothing new to deploy" does not hold without (a)'s flag.
m1: the container verdict is labelled *proposed*, not measured. m2: MP4 tied on open for AV1, so (c)'s cost there is the packer and the parser.
Appended: EXACT-IN-ITS-OWN-FILE-FIX (docs only) and its review. EXACT-OWN-FILE-BUILD (held) now waits for that review.
Fixtures: docs only, nothing built or run, gate not run. A scratch merge onto `claude/one-connection-trial` is clean and every line doc is within 12 288 bytes. The line doc is not touched, since this row has no branch of its own.
For the owner: the plan to keep the lossless frames in their own file is sound and safe. A mismatched file can only lose the "lossless" label, never earn it falsely. But the page understates the cost. The "about 30 lines" sits on top of the trial's own additions. Against today, one downloader with separate files adds about 60 lines of code. It saves one worker and one connection a page. In single-series deploys it also needs a flag naming the lossless file. The fix row corrects the page before you decide on the build.
