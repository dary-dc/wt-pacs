state: done
started: 2026-12-09 01:38 UTC
heartbeat: 2026-12-09 01:40 UTC
by: ZNeoFMv1
outputs: claude/work-ledger e11ad3d56 (docs/phone-rows/run-card-2026-12.md §The cellular sitting, B1's paragraph added in place); findings below. No PR, nothing merged.
## Resume
Done. Nothing owed.
## Result
**No blocker left open; one found and fixed (B1), two minors, one nit.** Read, not run on a host or a phone.
* **B1, fixed** (`e11ad3d56`): the card predates `docs/queue-2026-12-09.md` (opened 01:10), whose rows post jobs to the host to Friday;
  its "no runner job" rule only detected a job (two heads compared), nothing prevented one. The sitting now holds the host by
  `docs/queue/HOST-LOCK.md` as that file's §The host is one at a time asks, before step a, freed after the end.
* **M1**: step c is 12 opens and 2 warm-ups, so ≤ 14 min, not 13 (*derived*); b to e stays about 2 h 50.
* **M2**: step b's `--gb 2` leaves 248 MB (14 %) over the 1.75 GB estimate; if the real bytes run higher the driver stops
  ("the data is spent") and the same command with a higher `--gb` goes on. Not a defect, worth knowing at the phone.
* **N1**: the pinned rust digest is `deploy/Containerfile`'s, not `Containerfile.prebuilt`'s as the step's comment says.
* **Checked, holds**: merge `7443966cc` changes 29 files, none under `client/` or `server/` (docs/phone-rows, lab/devices,
  `lab/viewer/levers.js` two branches on `?round`/`?survival`, three gate lines). The hooks' calls read against V0
  (`view.check`, `metrics()`'s arrivals, fromCache, cached, link; `progress.seen.routes`; `#quality`'s optimal, lossless, failed;
  the controller's paint, show, store, firstShownMs, issuedAt): all present. Commands against parsers: `release_round.sh mobile
  HOST --cells --gb`, `read`; `survival.py phone OUT --dial --cells` (every cell named exists); `handover.py run --base --out
  --rounds --fill --pace`, `summary ROWS PATH`. `mirrored()` fetches the two paths step a curls, for view, exact, exact-level.
  Step e: series-server binds any address by default; 4434 is free in host mode (`exact` is profile `pair`), opened by
  `docs/design/lab-host.md`'s rules; the lab page carries no CSP, so its dial to the host is allowed.
* **Re-derived** (*derived*): T 46.4, D 238.0, J 50.6, warm-up 46.4 MB; `allot` gives 6, 6, 6 pairs; b 1.75 GB, c 0.35 GB,
  and the driver's whole-OUT check passes for c (≈ 2.10 of 2.4 GB). d 1.07, e 0.13 (64 × 512² B), f 0.675 + 0.321: **4.30 GB**.
  f's times from the outages and 120 s recoveries: ~30, ~30, ~30, ~46, ~12 min. All as the card states, but M1.
* **Loopback rows re-read** (`rows.jsonl.gz`): O 60 s noticed 28 211 ms, back 65 604 ms, 0 withheld, 40 failed once and
  fetched again, fill 147.7 s; H1 noticed 3 055 ms, back 4 755 ms: as written. `c4737b49c` is in `4c07d34da`.
  `release_round_test`, `release_read_test`, `survival_test`, `handover_test`: OK.
* Fixtures and limits: one cloud container, code read and the kit's unit tests run; the mobile round's dry run not run (no
  demo series here), nothing against the host, no phone, toybox's `date +%s%3N` not checked.

**For the owner, in plain words**: the cellular sitting's card is right: its commands match the tools, its data (about 4.3 GB
at most) and time (about 3 h, then 2.5 h optional) add up. One thing was missing: since this morning the cloud workers also use
your lab host for transport tests until Friday, so the sitting now first puts a "host in use" note in the ledger, which keeps
them off it while your phone measures. Nothing to decide.
