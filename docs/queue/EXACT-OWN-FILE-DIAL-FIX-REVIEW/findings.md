# EXACT-OWN-FILE-DIAL-FIX-REVIEW: findings (2026-12-24)

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read: PR 842,
`claude/exact-own-file-dial` `92f58ab4d` against `claude/exact-own-file` `5ada02cb4` (a fast-forward), against
EXACT-OWN-FILE-DIAL-FIX's brief and plan (form (a)).

## Blocker

None.

## Minor

**m1. The test named for the dial does not hold the dial.** `pair.test.mjs`'s new block stubs `fetch` and checks that
`withExact` returns a string; `withExact` never fetches, so the stub is inert, and the block does not reach `viewer.js`.
Mutant redone: `viewer.js:349` `options.oneDownloader ? (await pairing, withExact(transport.wt_url, meta))` (the wait put
back) passes `pair`, `list`, `dial-link` and `screen` tests: no gate test fails. The behaviour is shown only by the smoke
(`HOLD_PAIR_MS=3000`: 665 ms here, 3 561 ms on `5ada02cb4`, rows read). The other mutant, `withExact` made `async` with a
fetch in it, fails the test. No fix row of its own (a test gap; lab key `oneDownloader` only; the reader pays nothing):
EXACT-OWN-FILE-REDIAL-FIX touches the same line, and its form (a) removes `withExact` and `?exact=` altogether, which
makes the property structural; under its form (b) the dial's test belongs in the downloader's test world.

**m2.** The dial now names `?exact=` whenever the view's metadata has a string `exactSeries`, before `checkPair`; a pair
the page then refuses still has the server open and count the exact file, never asked. Before, a refused pair dialled the
view alone. No picture changes; nothing to do beyond m1's row (its form (a) pairs on the server alone).

## Checked, no finding

* Brief: form (a), the simplest: `?exact=` is the view metadata's `exactSeries`, found by `SeriesName::beside` in the
  view's own study under `--root`; the dial's `await` on `pairing` and the old `withExact`'s read of the exact transport
  file removed. Ingest read: `same.py:69` writes `exactSeries` as the exact file's stem, beside the view; the coded
  alphabet (`[A-Za-z0-9_~]`, `series_tree.rs:38`) is unreserved, so `encodeURIComponent` leaves it unchanged and the
  server's unescaped `query` reads it as sent. No other `?exact=/<Study>/<Series>` caller left (grep), but the dated
  earlier section of the evidence page.
* Tests rerun on `92f58ab4d`: `cargo test --lib` 178 passed, 4 ignored; `pair.test.mjs` ok. Mutants redone, each failed:
  `beside` without `coded_uid` → `a_series_beside_another…` FAILED; `exact_for` parsing the query as a path (the old
  form) → three `with_an_exact_file_…` FAILED; `beside` in a fixed study → those four FAILED.
* Measurement: the section pushed 22:09:50 UTC (`19e03c4ba`, GitHub's activity for the branch), the first counted row
  22:17:31; the smoke rows before it. 48 rows, 12 rounds a form, no error, no void. `rule.py ARM=EF REF=REL FIRST=REL`
  rerun gives `dial-1224-rule.txt` line for line; medians and paired Δ recomputed by hand (LOSS first picture +8.5, CLEAN
  −22; LOSS bytes 1.01 against REL's 1.57 over 9 669 784 B). The page's 1 585 and 451 are 1 584.5 and 450.5 rounded up,
  `rule.py`'s 1 584: no claim moves. Stop rule kept (width under twice the margin at 12). Both arms on one tree: no arm
  below its best. Claims inside the fixtures (one 4-vCPU container, headless Chromium, `dbts_b1`, the link relay, QUIC
  only, no re-dial).
* Gate: not rerun here — this container lacks the built prerequisites (`client/transport/wasm/pkg`, README.md
  §Prerequisites); the builder's log (`docs/queue/EXACT-OWN-FILE-DIAL-FIX/gate.log`) reads `GATE OK in 743 s` on the
  tip. Comment budget ok; `docs/lines/transport.md` 12 279 bytes, under 12 288 on the fast-forward.
* Outside the brief: `run.mjs`'s page metadata naming `EXAC` and `HOLD_PAIR_MS` (the run's), docs: each the run's.
