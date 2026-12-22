# Where the reopen's kept pass spends its time (the row's first finding)

2026-12-22, KEEP-SET-BESIDE-ORDER-FIX. One reopen (and its cold visit) of the waste count's harness on `claude/keep-set-beside-order`
`d7fcae08b`: `locate.mjs` is `lab/waste-client/count.mjs` of `8a5abc31b` with one added line that writes the raw CPU profile of the
target running `serveKept` (the downloader worker), 200 µs sampling, precise coverage on as in the count. `locate.py` splits
`serveKept`'s inclusive samples into its own lines (V8's `positionTicks`) and the functions it calls. Raw: `locate/`; printout:
`locate/reopen.txt`. *Measured*, one run.

Fixture and limits: as KEEP-SET-BESIDE-ORDER's page (600 frames 512 × 512 12-bit lossless HTJ2K CT-like, `make_series.sh`, default
preset, loopback, a 4-core cloud container, headless Chromium); one round, so a split between parts of one pass, not a comparison.

| part of `serveKept` (reopen) | samples | of `serveKept` | of the downloader's busy 1 539 |
| --- | --- | --- | --- |
| all, inclusive | 223 | 100 % | 14.5 % |
| the reads it starts (`fromCache`, inclusive) | 103 | 46 % | 6.7 % |
| of which `cache.js` `read`, line 45 (the OPFS `getFileHandle` call's synchronous part) | 95 | 43 % | 6.2 % |
| the pass's own work (its lines and `owed`, `place`, the sort and filter callbacks) | 120 | 54 % | 7.8 % |
| of which line 414, the merge's walk over every record, self | 36 | 16 % | 2.3 % |
| of which `owed`, inclusive (lines 412 and 414 call it) | 21 | 9 % | 1.4 % |

**Reading (derived).** Neither part dominates by much; the pass's own scans are the larger (54 %). Under the brief that is option (a):
bound the scans to the frames in hand the want names. But the reads alone are 6.7 % of the busy samples, and they are the read's
cost, not the pass's (the first await of `cache.read`, which a pass starting a read pays wherever it is started): the brief's
expected "reopen `serveKept` below 5 %" cannot be met by any change to the pass. The protocol therefore judges the pass's own
part, `serveKept` minus `fromCache`, and reports the whole as well.
