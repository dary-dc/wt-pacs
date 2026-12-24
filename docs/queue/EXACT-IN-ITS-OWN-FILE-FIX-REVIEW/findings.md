# EXACT-IN-ITS-OWN-FILE-FIX-REVIEW: findings

Blind review, 2026-12-24, of `claude/one-downloader-design` `0c47a9242` (draft PR 761, into `claude/one-connection-trial`), the
fix of `docs/queue/EXACT-IN-ITS-OWN-FILE-REVIEW/findings.md` (B1, M1, m1, m2). The brief's checks are the plan: each count
recomputed from §3 and §6.1; the `--series` case read in `server.rs`; nothing else changed. Docs only: nothing built or run.

## Counts recomputed (derived from the page's own theory counts; removed lines read)

| form | client removed | client added | server added | net, recomputed | page says |
| --- | --- | --- | --- | --- | --- |
| (a) | 30 | 28 | 31 + 30 = 61 (30 = 6 + 12 + 4 + 8) | +59 | +59 ✓ |
| (b) `--root` | 30 | 28 + 2 = 30 | 31 + 28 = 59 | +59 | +59 ✓ |
| (b) `--series` | 30 | 30 | 31 + 36 = 67 (36 = 28 + (a)'s flag 8) | +67 | +67 ✓ |
| (c) | 30 | 30 | 59 + MP4 100 + MXF 110 = 269 | +269 | +269 ✓ |

§3's E column (30 removed; 30 client, 59 server, 0 ingest added; net +59, +67 under `--series`) matches §6.1's (b). The top
correction, §6.5, §For the owner, `docs/client/design.md`'s line and `docs/lines/transport.md` all carry +59. Run-time parts
(1 worker, 1 session, 1 admission place; the two exact fetches at load stay, the second dial goes) agree between §3 and §6.1.
**B1 closed**: the decision is answered at the top and under §6.1 ("simpler than today at run time and not in code").

## `--series` read (M1 closed)

`server/src/transport/server.rs:219-229` at `84c71627d`: `store_for` returns the one store under `Series::One` before the URL
is split, so `?exact=` cannot be read there; the page now says (b) under `--series` needs (a)'s `--exact-series` flag (about
36 lines) and that without it the session serves the view and refuses each ask `≥ N` (`planner.rs:162-168` `frame_in_range`,
read). `deploy/server-start.sh:22-35` (`--root` only with `EVERY_SERIES`) and `deploy/host-setup.sh:58` (`EVERY_SERIES=1`) read
as the page says.

## Minors (wording and one derived aside; none moves a decision: for the row that gathers minors, no fix row)

* m1: §6.1 quotes E as built as "server +94 −20"; its page says **+89 −20** (`exact-frames-as-further-indexes.md` line 56 at
  `84c71627d` and at the trial's tip `c355f10b1`; +89 + 39 = the page's +128). So "from the built count (b) comes to about +91"
  is **about +86** (derived: client 37 + 2 − 30 = 9, server 89 − 20 − 20 + 28 = 77); §For the owner's "about 90" reads
  "about 85". The headline +59 is unaffected.
* m2: "MP4 tied the `.sbnd` on cold open (159 µs against 168, line 511)" quotes the HTJ2K column and `sbnd1`. For the AV1
  view's file the row gives MP4 **172 µs against `sbnd2`'s 136** (`containers.md` line 509-511): not a tie, but within rule
  (b)'s 1 ms, which the verdict marks "yes" (line 545). The conclusion, that (c)'s cost for the view's file is the packer and
  the parser and not the open, holds. (The earlier review's m2 had the same misreading.)
* m1 of the first review closed (the verdict labelled *proposed*).

## Nothing else changed

`git diff --stat f8a51f948 0c47a9242`: the page, `docs/client/design.md` (one line), `docs/lines/transport.md` (one line); no code,
the release unchanged. A scratch merge onto `claude/one-connection-trial` (`1e87e2c82`, not pushed) is clean; every line doc
within 12 288 bytes (transport 12 277, client 12 282).

## Verdict

No blocker, no major; two minors. Ready to merge: `claude/one-downloader-design`, `0c47a9242` (not merged, as the brief says).
