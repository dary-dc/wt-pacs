# RESEND-FINAL-EVALUATION-REVIEW: findings

2027-01-02, blind (this session wrote none of RESEND-FINAL-EVALUATION, RESEND-HOW-OFTEN or the client it reads).
*Reading and arithmetic only:* nothing built or run. Read: `docs/queue/RESEND-FINAL-EVALUATION/page.md` on the ledger;
`docs/WIRE.md` at `claude/ordered-list-only` `c62644292a` against its parent `5eef317407` (PR 1110, draft, into
`claude/release-v0`); the client and server at `5eef317407`; MDN's source for "Storage quotas and eviction criteria"
(`mdn/content` `main`, opened 2027-01-02).

**Verdict: holds.** No blocker. Every figure recomputes, every quote is verbatim at its source, every code line cited
says what the page says. Minors m1–m7 below; none moves a conclusion, so no fix row (queue-measure §Rules: a wording
or doc minor is gathered by the closing row). m1 and m2 are facts the decision page should carry.

## What was checked

* **Brief (1), the WIRE.md table.** Eight rows, one for each of RESEND-HOW-OFTEN's C1–C8 in order; *page* on C2, C3, C4,
  C6, C8, which are that page's §3 "Removable" set (C3′ folded into C3). The old bullet's "the memory window let it go"
  is rightly dropped (that page's §0). Nothing else in `5eef317407..eb9e5198e4` but the line doc. (read)
* **Brief (2), the store.** `cache.js` at `5eef317407`: l. 5 `MEMORY_BYTES = 256 * 2 ** 20`; l. 31–35 `remember`
  refuses past it, so the memory copy is first come (only `drop`, on a failed decode, `downloader.js` l. 718, frees
  it); l. 81 a full write sets `onDisk` false; l. 13 "Nothing is evicted"; l. 104–115 `seriesDir` empties only the
  same key's directory. `grep` of `client/` outside tests: no `persist(`, no `estimate(`, no other `removeEntry` on
  `coded/`. **The STORE-FREES-OLD-SERIES finding is right** (read).
* **Arithmetic (derived), recomputed:** 1e9 − 268 435 456 = 731.6 MB (73.2 %); 4 GB 3.73 GB (93.3 %); 10 GB 9.73 GB
  (97.3 %); less 256 MiB ÷ 3.2 = 83.9 MB (`ct_lidc` 524 288 B decoded ÷ 164 kB coded): 647.6 MB, 3.65 GB, 9.65 GB;
  `dbts_b1` 15 × 464 KB = 7.0 MB. Quotas: 6.4 / 10.7 (10 GiB) / 10.7 GB; 38.4 / 76.8 / 153.6; 9.6 / 19.2 / 38.4.
  Firefox on 64 GB: 6 series of 1 GB; 4 GB then 2.4 GB + 0.27 GB; 10 GB 6.67 GB kept, 3.33 GB (33 %) not. All match.
* **Quotes (sourced):** the Chromium, Firefox, WebKit 60 % and 15 %, LRU and seven-day sentences are verbatim in
  `files/en-us/web/api/storage_api/storage_quotas_and_eviction_criteria/index.md` l. 86–89, 102, 114–115, 162, 176.
  The page's "last modified 2026-01-05" was not checked (the raw source carries no date).
* **Brief (3):** all four ways present, each with the reader's cost, bytes a byte needed, code both sides, server state.
  `stallMs: 3000` is `downloader.js` l. 31; 0.15–0.87 s and "up to W + S" are `LIST-NEVER-TWICE/page.md` l. 144–145;
  20–40 KB is 5 000 × 4–8 B. Server count 11 = `newest_list.rs` 8 + `server.rs` 3 outside tests (`list_model.rs` is
  `#[cfg(test)]`); wasm 5 = `lib.rs` 2 + `session.rs` 3; `downloader.js` 9.
* **Brief (4)** and the owner's paragraph present; scope said (no fixture of this size, no run, MDN not vendor source).

## Minors

* **m1 (omission, sourced).** MDN l. 91: Firefox origins "for which persistent storage has been granted can store up
  to 50% of the total disk size, capped at 8 TiB, and are not subject to the group limit", and l. 164 LRU eviction
  "skips over origins that have been granted data persistence"; l. 50 in Firefox `persist()` shows "a UI popup".
  The page notes no `persist()` but not what it would change: Firefox on 64 GB 32 GB, not 6.4 GB, at the cost of a
  permission prompt. A second simple remedy beside STORE-FREES-OLD-SERIES, for §4 and the decision page.
* **m2 (scope, sourced).** MDN l. 110 "Starting with macOS 14 and iOS 17" scopes the WebKit 60 % / 15 %; l. 127 "In
  earlier versions of Safari, an origin is given an initial 1 GiB quota", then asks the user. On iOS 16 and before,
  a 4 or 10 GB series does not fit. It makes C1 more common, so it strengthens the page; the table should say iOS 17+.
* **m3 (derived).** §3, a new connection: (W + S) ÷ 648 MB with W 4 MiB and S a CT frame 164 kB is 4.36 MB ÷ 648 MB,
  ≤ 1.007×, not "≤ 1.006×" (W alone is 1.0065×). Also "≥ 648 MB" is 647.6 MB.
* **m4 (read).** §3's code counts leave out the TypeScript carrier (`ts/frame-session.ts` 3, `ts/wire.ts` 1) and the
  shared codec (`common/fod/src/lib.rs` l. 15, 66); telemetry names it too (`wrap-session.ts` 3, `parse.ts` 2). The
  comparison does not move.
* **m5 (derived).** The per-origin table shows a WebKit web view holds 9.6 GB on a 64 GB phone, less than a 10 GB series;
  the "with a store" column names only Firefox. Chromium Incognito's 205–546 MiB store is also left out of "no store".
* **m6 (wording).** §2 "every later visit on it runs as if it had no store": a later visit to a series already kept
  still reads its kept frames; it is every later *new* series (as the Result says). The owner's "about a fifth of a
  second" for 0.15–0.87 s reads better as "a sixth of a second to nearly a second".
* **m7 (wording, WIRE.md).** The C1 row's "ephemeral web views" drops RESEND-HOW-OFTEN's "not run", and its list of
  readers drops "every iOS browser's private tab".

## For the owner

The evaluation is sound: its numbers, quotes and code readings all check out, and its main find is real — the page never
deletes an old series, so once a reader's earlier series fill the browser's allowance, a several-GB series is kept only in
256 MiB of memory and going back over it needs most of it sent again. Two facts it left out make that case, if anything,
more common than it says on older iPhones (Safari before iOS 17 allows 1 GiB per site) and point to a second fix beside
freeing old series: asking the browser for persistent storage, which in Firefox raises the allowance from 10 % of the disk
to 50 % but shows the reader a permission prompt. Nothing here changes the choice in front of you; the decision page
should carry both facts.
