# EXACT-OWN-FILE-BUILD-REVIEW: findings (2026-12-24)

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read: PR 833,
`claude/exact-own-file` `5ada02cb4` against `claude/one-downloader-trial` `a7a7cad43`, against EXACT-OWN-FILE-BUILD's brief
(1)-(5) and `docs/client/evidence/one-downloader-design.md` §6 form (b) on `claude/one-downloader-design`.

## Blocker

**B1. A session other than the page's first WebTransport dial reads no exact file, so every exact ask on it is refused.**
E as built (one bundle, `--exact-from`) applied the exact rule in `drive` for every link; here the exact file is named only
by the first dial's `?exact=`.
* *A re-dial* (shown): `downloader.js:871` `followTransportFile` replaces `dial.url` with the transport file's `wt_url`,
  which carries no `?exact=`; it runs before every re-dial (`:878`) and, under `transportFileOnFailure`, after a failed one
  (`:891`). Measured in the downloader's own test world (`redial-check.test.mjs` here: `changeWorld` given a first URL, one
  session lost to a timed-out ask): dials `["https://x.invalid/v?exact=/S/E","https://x.invalid/v"]`. The server then counts
  N and refuses each ask `≥ N` (`an_exact_file_missing_serves_the_view_and_refuses_exact_asks`'s path). A network change, a
  lost session or a server restart, the mobile cases, all re-dial.
* *The WebSocket fallback* (read): `websocket.rs:172` builds the pipeline with `None`, and `viewer.js:346`'s `wsUrl` has no
  `?exact=`. *The raw QUIC session* (read): `server.rs:332-335`, `None`, no URL to carry it.
The builder's result names the re-dial in its scope ("no re-dial (… it would dial the view alone)") but appended no action
(§Rules of this file, *a problem found gets its action the same day*). Lab key `oneDownloader` only; the release is unchanged.
Fix row EXACT-OWN-FILE-REDIAL-FIX and its review appended.

## Minor

**m1.** `decoder.test.mjs`'s new test hands the decoder the paired digests at `from..` directly: it shows a mismatching
frame is not *lossless*, which the mismatch test above it already does at entry 0; it does not exercise `?exact=` nor
`exactOn`'s laying of the digests at `from..`. Its mutant (`decoder.js:40` `exact: false` → `true`) fails it.

## Checked, no finding

* Brief (1)-(3): `?exact=` parsed under `--root` and found as the view is (`server.rs` `exact_for`, `tree.find`); entry
  `≥ N` read from the exact store at `i − N` through its own `TileReader` (`pipeline.rs` `read_store`); N the view's frame
  count, `--exact-from` removed everywhere; the planner counts N + M; the lab frame cache bypassed for `≥ N`; the page adds
  `?exact=` under `oneDownloader` only. `--exact-series` not built (the brief: only if the deploy needs it).
* Tests rerun on `5ada02cb4`: `cargo test --release` all green (lib 177 passed, 4 ignored). Mutants redone, each failed
  its test: the exact branch never taken (`filter(|_| false)`) and the exact entry read at 0 → `…an_exact_ask_reads_the_exact_file`
  FAILED; the planner counting `n + 1` without an exact file → `…missing_serves_the_view_and_refuses_exact_asks` FAILED.
* Measurement: the section pushed 20:40:44 UTC (GitHub's activity for the branch, `d94d25f07`), the first counted row
  20:40:59; each pushed rows file a prefix of the final one (72, 144, 180 rows); `rule.py` rerun gives
  `files-1224-rule.txt`, `-E-vs-REL.txt` and `-EF-vs-REL.txt` byte for byte. E's server is `a7a7cad43`'s with the same
  patch, both arms on this branch's client (so both pay the dial's wait): no arm below its best for the E–EF question. The
  claims stay inside the fixtures named (one 4-vCPU container, `dbts_b1`, the link relay, QUIC only).
* Gate: `check_links` fails on three links that fail the same at `a7a7cad43` (rerun there: 3 unresolved, the same lines),
  not this change. Line docs within 12 288 bytes on the tip (the merge into `a7a7cad43` is a fast-forward); comment budget ok.
* Outside the brief: `run.mjs` arm EF, `rule.py`'s `FIRST`, the README note, the telemetry test's call: each the run's or
  the flag's removal. Simpler form: none found smaller than `ExactFile` and the trait's `exact_frames`.
