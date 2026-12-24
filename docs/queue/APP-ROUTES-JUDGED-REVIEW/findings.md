# APP-ROUTES-JUDGED-REVIEW: findings

2026-12-24, blind (this session wrote none of the work). Read: `claude/app-options` `05d449dd9` (PR 707, draft, base
`claude/app-frameworks` `67bb35c3d`, which the branch contains), the row's commits 276cc2535 and 05d449dd9 over 9cecefb48.
Not run, not merged.

## Blockers (fix row APP-ROUTES-JUDGED-FIX appended)

* **B1, a column the brief names is not on the page.** The brief's "copies and thread hops from socket to screen, and
  what bounds decode there" has no cell in `routes-compared.md`: the page says it cites *WA* "and does not repeat", and
  only answer 3 says "the fewest copies are the no-web-view ways'". *WA* §5 holds the cells (5.1–5.14 "copies and
  threads"), so the comparison the brief asks for, a row per way, needs a column there citing them, with "what bounds
  decode" (WASM in the web content process against native) per row; it is question 3's efficiency on the phone.
* **B2, the server's CPU headline misstates its source.** Answer 3, the README's new paragraph and the Result say "any
  QUIC 6–13 × the WebSocket's processor time a MB". At the cited `54e5a2383` §7 the process-only ratios are WT
  ×5.5–23.8 and NQ ×6.0–12.6 (the page's own §3 table), so 6–13 is NQ's alone. And the source was corrected at
  `a5e352555` (2026-12-23 22:31, before the row started; PR 777's tip): "the process ratio is the ceiling, and the
  process plus softirq the other bound", "the size the owner's paragraph first gave (10–13 ×) only on the ceiling".
  §3's parentheses (1.4–9.3, 1.1–5.9, 0.65–5.1) are that corrected table's core-0 column, quoted under the superseded
  commit. Fix: cite `a5e352555`, give both bounds (process-only the ceiling, process + core 0's softirq the other) in
  §3, answer 3, README and the owner's paragraph ("several times more" holds only on the ceiling).
* **B3, queue-row names in `docs/`** (CLAUDE.md §Names, §Docs: "Queue-row, campaign and lever names stay in the work
  ledger and never appear in `docs/`"): `routes-compared.md` names NATIVE-LOAD-RUN (3), WEB-VIEW-OWN-TRANSPORT (2),
  APP-TRIAL-PAINT-UNDER-PAGE (2), APP-TRIAL-NAMED-BUFFER, APP-CLIENT-COST-EMULATED; *WA* names none. Replace each by
  the page it points to.

## Minors (none blocks; gather with the fix)

* m1: screens recounted at `8d8f81d40` as 1 312 lines (`client/viewer/` without tests, checks, `crafted.mjs`,
  `one-port.mjs`, telemetry), not 1 324; the page keeps no file list, so 6 071 cannot be recomputed. `client/native/src`'s
  3 085 is every `.rs` with its in-file tests (3 139 with `paint.wgsl`), against the stated "tests left out".
* m2: the carrier is 197 lines on the page, 195 in README's table.
* m3: §4 puts `uniffi-bindgen-react-native` under one person's account (`jhugman`); answers 5 and 7 name only
  `wtransport` and `ring`.
* m4: `quinn` is patched in-tree too (`Cargo.toml` `[patch.crates-io]`), not only `quinn-proto`.
* m5: R14 says OSV "by package, and by package and version", but `packages.py` queries by package only and keeps no
  aliases, so "aliases merged" and "open at ours" are not recomputable from the raw rows. Rerun here 2026-12-24 by
  version: none open at rustls 0.23.46, tokio 1.53.3, quinn-proto 0.11.19, quinn 0.11.11, ring 0.17.14, wgpu 30.0.1
  (the claim holds); add that query and its output to the raw rows.
* m6: the brief's "two-line answer" per question: answers run 3–5 lines.

## Checked and holding

Every row of README's table and every *WA* §9 way is mapped (§1). Planner 670 and painter 422 recounted at
`8d8f81d40`; the listed parts sum to 6 071. §3's table against `54e5a2383` §7: WS 0.84–2.75 ms/MB, 8.4–9.5 MB,
1.04–1.10; WT ×5.5–23.8, 15.3–16.8, 2.07–2.63; NQ ×6.0–12.6, 15.7–16.5, 1.23–2.76; bounded WT 2.1–6.8, NQ 3.6–11.2,
1.06–1.14: all match. Licences, default versions and dates against `packages.json`; committer counts against
`committers.txt`; ours against `Cargo.lock` at `8d8f81d40`; quinn-proto's 16 OSV ids, 12 of 2026, consistent with
12 and 10 after aliases. R4 and R10 refetched, quoted text present. On the branch: line docs within 12 288 bytes
(`docs/lines/app.md` 2 851), comment budget ok, links 3 unresolved (on base); nothing outside `docs/` changed.
Fixtures: registry state of 2026-12-24; the scheme, store pages not refetched beyond R4 and R10; no build, no run.
