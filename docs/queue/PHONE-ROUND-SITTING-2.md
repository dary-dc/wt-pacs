State: running
started: 2026-12-08T18:50Z
heartbeat: 2026-12-08T19:42Z
outputs: rows in the local round folder ~/phone-round-2026-12/rows; copied per cell to claude/work-ledger:docs/phone-rows/raw/2026-12-08/sitting-2/
## Resume
Sitting 2 of Amendment 27: `docs/phone-rows/run-card-2026-12.md` as PHONE-CARD-COMPLETE (`09bcc4cc5`) and its review (no blocker)
left it, §The sittings' sitting 2: **b** cell 5 on `uscine_crc1` with the software arm; **c** P, F, M; **d** 2 at G 8 on battery;
**e** GPU; **f** C3 only if 15 min are left. Data only: no decision, no row's state changed here. The kit's two defects
(PHONE-KIT-FIX) are worked around as in sitting 1 (`docs/phone-rows/raw/2026-12-08/tools/`), not fixed here.

**Where it stands**: cell 5 done; the rest before P, F, M (≤ 33 °C on the charger).

## Setup

* **Step a, the card's §Before sitting 2** (18:39–18:43 UTC, 210 s): `wt-us-element` at `fb73ee025`, `wt-hardware-table` at
  `bff4f67a0` (the DBT units remade: G 1 and G 8, full and crop), `wt-window-size-trade` at `72819d6cd`; C3's forms in `$R/range-forms`.
  `uscine_crc1` was already fetched by sitting 1 (the review's finding 1 does not stop this laptop).
* **Tools as sitting 1**: the `wt-demo-series` image through `tools/in.sh`, nice 19, ionice idle, 2 CPUs; the four builds `cargo -j2`
  under `taskset -c 2,3`. The image has no `openssl`: `gen_dev_cert.sh` runs on the host with `OPENSSL` = the local `rust`
  image's (its own `OPENSSL=` switch).
* **The scripts' prompts**: cells 5, P, F, M and GPU run as their scripts' own lines (`tools/sitting2.sh`), stdin `/dev/null`,
  each planted fault first and stopping where its script would.

* **The builds** (18:48–19:07): revisit-cost 67 s, held-writes 65 s, window-size-trade 66 s, preview-vs-preview (`--features
  telemetry`) 1202 s, each `cargo -j2` on `taskset -c 2,3`. **The dev certificates' hashes first came out as SHA-256 of nothing**
  (`e3b0c442…`): `gen_dev_cert.sh` pipes the certificate to `openssl`, and the container ran without `-i`. Redone with `-i`;
  each `client/dev-transport.json`'s `cert_sha256` checked against the certificate's own digest (three of three equal). The
  certificates expire in about 10 days (sitting 4 is not scheduled).
* **The phone at the start** (19:09, the owner plugged it in and unlocked it): Chrome 158.0.8127.107, 100 %, 30.6 °C; before:
  brightness auto 154, `stay_on` 0, timeout 30000, `low_power` 1, zen 0, mobile data 1; set for the sitting as sitting 1 (timeout
  maximum, `stay_on` 7, `low_power` 0, DND on, brightness 1 manual, mobile data off, background processes ended). Chrome's
  HTTP cache cleared once over DevTools (`Network.clearBrowserCache`, and cache storage for the round's localhost origins;
  `tools/cdp-clear-cache.mjs`), the card's "cached site data cleared" after the worktrees moved.

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a, before sitting 2 | 18:39 | 18:43 | (each cell's) | `~/phone-round-2026-12/` | — | — | no |
| b, 5: cell C on `uscine_crc1` with the software arm | 19:09:54 | 19:39:53 | `fb73ee025` | `docs/phone-rows/raw/2026-12-08/sitting-2/cell-5-copies-uscine_crc1/` (`copies-mutate/`, `copies/` with rows, `copies.json`, device log; `run.log`, session) | 31.7 / 34.5 | load 1.14 (the builds just ended); charger (laptop USB), DND | no: `?mutate=draw` PASS (every L frame of every arm not exact, no page error); then 3 rounds, 21 runs begun and ended, PASS every draw ran, PASS every arm recorded. The summary's `codec` lines are arm differences (the codec service measured, ~23 MB PSS a mark), read as ties |
