# EXACT-DECODER-ON-ASK-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/idle-decoders` `fe02a92a2..823a5b45f` (PR 646), against the
brief and plan of EXACT-DECODER-ON-ASK in `docs/queue-measure-2026-12-22.md`. 2026-12-22.

## The page's addition before its rows (measured: GitHub's branch activity, the rows' `at`)

* `172ffda4b` (page §Option 1: outcomes, E1–E3, noise rule, protocol) pushed 18:07:35 UTC; first counted row `at`
  18:07:52; last 18:09:39; rows pushed 18:09:48 (`350ed69c5`), results 18:10:14 (`823a5b45f`).
* The harness (`session.mjs --exact`, `probe.js`, `run.sh` `ARMS`/`EXACT`, `summary.py`) is unchanged after `172ffda4b`:
  `350ed69c5` adds only the rows, `823a5b45f` only docs.
* The pilot is declared on the page (one per arm, uncounted, no row).

## The rows recomputed (derived from `lab/idle-decoders/exact-rows.jsonl`, by hand and by `summary.py`)

* 12 rows, no miss, slice 0 in each; the order of the rows is seed 20261222's shuffle exactly (`run.sh`'s generator rerun).
* `today` 263.9 (243.4–288.3) ms; `on-ask` 278.2 (204.3–359.8) ms; paired +68.2, +4.3, −82.9, +87.1, +8.8, +3.6 ms,
  median +6.5, `on-ask` slower 5 of 6; bar = half `today`'s range 22.5 ms: not beyond noise. All as the page says.
* Before the ask: `today` 1 decoder, 4 325 376 B in all six; `on-ask` 0, 0 in all six. After: 1, 10 354 688 B in all 12.
* E2 is reported refuted as registered, not reworded. The verdict follows the page's own outcome rule.

## The lever (code, rerun)

* `?exactOpts` is parsed in `lab/viewer/levers.js`, refused for any key not in `LAB_KEYS`, spread last into
  `connectExact`'s options; `head.js` lists it so a host without `lab/` refuses it. Product keys (`decoders`, `decoder`)
  cannot be overridden: the refusal holds them out and `consumer.test.mjs` asserts no key in both lists.
* Mutants redone on `levers.js`, each killed by `levers.test.mjs`: refusal removed; `exactOpts` not returned; every key
  accepted; the parameter ignored. Suites green at `823a5b45f`: `levers`, `downloader`, `consumer`, `list`; comment budget.
* `consumer.js`'s defaults unchanged (no diff); the change of default is proposed, not made, as the brief says.

## Findings

No blocker.

* **m1 (code, measured).** The refusal tests `k in LAB_KEYS`, which is true for `Object.prototype`'s names:
  `?exactOpts={"toString":1}` and `{"__proto__":{...}}` pass `levers()` and the downloader's own check
  (`consumer.js` `!(k in PRODUCT_KEYS) && !(k in LAB_KEYS)`, the same form, there before this row). Lab-only, by a typed
  address; nothing reads those keys today. Action: EXACT-DECODER-ON-ASK-FIX (`Object.hasOwn`, both places, one test each).
* **m2 (test gap).** No test covers `viewer.js`'s `...levers.exactOpts` spread: removing it leaves every suite green.
  Its effect is evidenced only by the rows (`on-ask` 0 decoders before the ask, at `172ffda4b`). Action: in the same fix
  row, a check or the reason none is cheap (the viewer's boot is browser-only).
* **n1 (derived).** The bar is set by one arm's range over six rounds (22.5 ms); `on-ask` spreads twice as wide
  (155.5 ms) and is slower 5 of 6 (sign test p ≈ 0.22 two-sided, 0.11 one-sided). The page says "the size is not
  resolved here"; the design line's "no first-ask wait beyond noise" is right by the rule and should not be read as
  "no cost". A start cost under ~20 ms on this rig, or any size on a phone, is open; the page already owes the phone.
* **n2 (scope).** `docs/client/design.md`'s line names `dbts_a1` but not the rig (one container, SwiftShader, headless
  Chromium, loopback); the evidence page carries it. No change asked.
* **n3 (gate).** `scripts/gate.sh --quick` stops here at the same prerequisite as the row's
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` absent; not built by rule). Log: `gate.log` beside this file.

## Merge

This row's commits carry no blocker. The branch is not ready to merge: B1 of `IDLE-DECODERS-FIX-REVIEW` is open
(IDLE-DECODERS-FIX-2), and m1/m2 follow it (EXACT-DECODER-ON-ASK-FIX). Nothing merged.

Fixtures and limits of the reviewed measurement: one DBT volume (`dbts_a1`, AV1 view `-q8-g8-cut`, exact HTJ2K), slice 0
asked once per cold session after 8 s idle, one 4-core container, SwiftShader, headless Chromium, loopback; no phone,
Firefox, WebKit or real link. This review reran no session; it recomputed the 12 rows and reran the unit suites only.
