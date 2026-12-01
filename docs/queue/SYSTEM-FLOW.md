state: done
started: 2026-12-01 14:46 UTC
heartbeat: 2026-12-01 14:50 UTC
by: bNJy3tE1
outputs: claude/system-flow 41c5096e0, draft PR 451 into claude/eval-release
## Resume
Done. Nothing left to run. A blind review of PR 451 is not a row yet: the coordinator may append one.
## Result
* `docs/ARCHITECTURE.md` §The system, one screen per flow (top of the file), drawn from the code at eval-release
  1fdb51eb: the parts and the thread each runs on (ingest, disk, series-server, static host, page, both views,
  downloader, decoders, paint, the exact series' second downloader), and 8 Mermaid sequence or flow diagrams: open to
  first picture, fill, jump, cine, window/level, exact frame on request and its check, refused frame, where the cache
  sits (today's lab cache in the view worker against D4 in the downloader).
* Costs on the arrows are quoted from existing docs with their labels and fixtures (measured: 3 DBT volumes and lab
  sets, 4-core cloud host, SwiftShader, loopback; no phone, GPU only where labelled, no real link, no breast cine).
  Nothing was measured for this row.
* There are 8 places where the docs and the code disagree, listed there. The most relevant: the product's cine is a page timer under
  both views; a frame checked false is still painted on a digested series (PR 438); without a cache the fill stops
  at the 256 MiB window; the two series of a pair are two independent server processes.
* Checks: all 11 diagrams render (mermaid 11.4.1, headless Chromium); check_links 0 unresolved; gate not run (docs only).
* For the owner, in plain words: the system has two halves. A hospital's package lands on disk as one file per
  series. One server process per series streams that file's frames, in the order asked, over one QUIC stream. In
  the browser, one background worker owns the connection and a record of every frame owed. It hands each frame's bytes
  to up to three decoder workers, which check the exact frames against their digests and pass the pixels straight to
  whoever holds the frames. That holder is the page or the view worker, the one choice round 2 decides; it paints them
  with the GPU. A jump stops the server's running fill, serves the asked frame first, then resumes the rest. A window
  or level drag re-sends only a 256-entry table to the GPU. The lossless frame comes from a second server and a second
  connection, and is labelled Lossless only after its check passes. The cache, once built, sits where the bytes
  arrive (the downloader), so that every path to the network asks it first.
