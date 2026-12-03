state: done
started: 2026-12-03 01:27 UTC
heartbeat: 2026-12-03 01:51 UTC
by: ZyRsdLBj
outputs: claude/several-series 81317d41e, draft PR 476 into claude/eval-release; rows SEVERAL-SERIES/time-rows.jsonl, gate.log
## Resume
Done. Items 1-4 in PR 476; item 5 (the demo sets) appended as row SEVERAL-SERIES-SETS with its review.
## Result
* `?series=<id>`: the page reads `/series/<id>/metadata` and `/wt/<id>/dev-transport.json`; a bad id refused by name, an
  unknown one by the path that answered 404; without it, the page as before.
* `scripts/series-root.sh` lays every `<id>.sbnd` under one `series-server --root` (`id/<hex of the id>`) and writes each
  id's metadata, transport file (its own session URL) and `index.json`; `dev-server.py --series-dir` and the image's
  `EVERY_SERIES=1` serve them alike; the pair needs one server. `/list` links each id.
* The cache: two series of one host keep their frames apart (test). Tests mutated: the page check (Chromium, two series,
  a restart followed, bad ids, `/list`), dev host, cache, start script, nginx equivalence.
* Timed, measured, 60 interleaved pairs, default page vs parent `ca3383225`: a tie (first picture 0 ms, CI -9..9; fill
  +7.5 ms, CI -7..24). Fixtures: the contract's grey frame x24 (x3, x5 in the check), loopback, 4 cores, SwiftShader;
  no real series, phone, link or GPU; the images not built or run (no daemon), nginx 1.24 locally for the template.
* Gate: `--quick` OK in 585 s on `b222efaef`.
For the owner: one host now shows several series, each picked by name in the page's URL, with `/list` linking them;
the transport server already served many, so what was added is the host side, the same on the laptop and in the image.
No owner decision.
