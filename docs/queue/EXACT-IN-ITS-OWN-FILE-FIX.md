state: done
started: 2026-12-24 03:42 UTC
heartbeat: 2026-12-24 03:44 UTC
by: VTMdMGoV
outputs: claude/one-downloader-design, 0c47a9242, PR 761

## Resume

2026-12-24 03:44 UTC: 2026-12-24 04:05 UTC: fix pushed 0c47a9242 on claude/one-downloader-design (PR 761); scratch merge onto claude/one-connection-trial clean, line docs within 12 288 B; next: ledger.py done
2026-12-24 03:43 UTC: 2026-12-24 03:55 UTC: claimed, findings and §6 read, B1 net derived (+59 theory), M1 confirmed at server.rs:219-229 (84c71627d); next: edit one-downloader-design.md §3 E column, §6.1, §6.5, decision, §For the owner on claude/one-downloader-design
2026-12-24 03:42 UTC: claimed. Next: the brief.

## Result

Done. Docs only, on `claude/one-downloader-design` `0c47a9242` (draft PR 761, updated), `one-downloader-design.md`; nothing built or run.
B1 closed. §6.1 now has a table counted against today, in §3's terms (removed lines read, added theory). It removes the instance's 30 lines, keeps `pairFetched` and adds E's 28 client and 31 server lines, then §6.1's own. Net: (a) about +59 plus the sibling name; (b) about +59, or +67 under `--series`; (c) about +269 plus two writers. One bundle was −3 minimal and +18 cured. From E's built count (b) comes to about +91 (derived). The run-time parts sit beside the lines: 1 worker, 1 session, 1 admission place, and the two exact fetches at load without the second dial.
§3's E column is filled from this, with the 12-23 column corrected in place. The decision is answered at the top and in §6.1: simpler at run time, not in code. §For the owner gives the net.
M1 closed. (b) finds the file through the URL only under `--root`, because `server.rs:219-229` does not read the URL under `--series` (read at `84c71627d`). Under `--series`, (a)'s `--exact-series` flag names the file (about 36 server lines). There `?exact=` is not read, and without the flag the session serves the view and refuses each ask ≥ N.
m1 and m2 closed. The container verdict is labelled *proposed*. MP4 tied on open for AV1 (159 µs against 168), so (c)'s cost for the view's file is the packer and the parser.
`design.md`'s line and `docs/lines/transport.md` carry the net.
Fixtures and limits: every line count is theory from the parts named, except E's built count, which is read on its page. The gate was not run (docs only). A scratch merge onto `claude/one-connection-trial` is clean, and every line doc is within 12 288 bytes (transport 12 277).
For the owner: keeping the lossless frames in their own file still gives the reader one connection and one downloader. That saves a worker, a connection and a dial on each page. But it does not make the code smaller. Against today it adds about 60 lines (about 90 by what the trial actually built), where the single file broke even. A server started for one series also needs a flag naming the lossless file. Your call on the held build should weigh those run-time savings against about 60 more lines.
