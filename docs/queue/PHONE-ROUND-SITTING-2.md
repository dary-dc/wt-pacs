State: running
started: 2026-12-08T18:50Z
heartbeat: 2026-12-08T19:00Z
outputs: rows in the local round folder ~/phone-round-2026-12/rows; copied per cell to claude/work-ledger:docs/phone-rows/raw/2026-12-08/sitting-2/
## Resume
Sitting 2 of Amendment 27: `docs/phone-rows/run-card-2026-12.md` as PHONE-CARD-COMPLETE (`09bcc4cc5`) and its review (no blocker)
left it, §The sittings' sitting 2: **b** cell 5 on `uscine_crc1` with the software arm; **c** P, F, M; **d** 2 at G 8 on battery;
**e** GPU; **f** C3 only if 15 min are left. Data only: no decision, no row's state changed here. The kit's two defects
(PHONE-KIT-FIX) are worked around as in sitting 1 (`docs/phone-rows/raw/2026-12-08/tools/`), not fixed here.

**Where it stands**: step a done (18:43); the four `cargo build`s running (the coordinator's ask; the card says sitting 4 needs them, not 2).

## Setup

* **Step a, the card's §Before sitting 2** (18:39–18:43 UTC, 210 s): `wt-us-element` at `fb73ee025`, `wt-hardware-table` at
  `bff4f67a0` (the DBT units remade: G 1 and G 8, full and crop), `wt-window-size-trade` at `72819d6cd`; C3's forms in `$R/range-forms`.
  `uscine_crc1` was already fetched by sitting 1 (the review's finding 1 does not stop this laptop).
* **Tools as sitting 1**: the `wt-demo-series` image through `tools/in.sh`, nice 19, ionice idle, 2 CPUs; the four builds `cargo -j2`
  under `taskset -c 2,3`. The image has no `openssl`: `gen_dev_cert.sh` runs on the host with `OPENSSL` = the local `rust`
  image's (its own `OPENSSL=` switch).
* **The scripts' prompts**: cells 5, P, F, M and GPU run as their scripts' own lines (`tools/sitting2.sh`), stdin `/dev/null`,
  each planted fault first and stopping where its script would.

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a, before sitting 2 | 18:39 | 18:43 | (each cell's) | `~/phone-round-2026-12/` | — | — | no |
