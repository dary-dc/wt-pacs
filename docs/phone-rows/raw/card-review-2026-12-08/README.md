# The run card's commands, re-run blind from a fresh clone (2026-12-08)

PHONE-CARD-COMPLETE-REVIEW, on the card at `claude/work-ledger` `09bcc4cc5`. **No number here is a phone's.** One cloud container
(4 cores, x86-64, 15 GB, no GPU, no phone, no `adb`), headless Chromium 158 (Playwright's), software decode, SwiftShader. `meson` was
installed by `pip` and `adb` was a stub that exits 0, so the card's tool check passes; nothing else was added. The card's blocks were
run as written (`before-day.sh`, `s2.sh`: the card's text with `R` set to this container's scratch folder), one step after another,
nothing else timed beside them.

| step | commit | time | result |
| --- | --- | --- | --- |
| §Before the day, whole | branch tips (see below) | 20 min (coders 2 min 31 s, `dbts_b1` 4 min 10 s, four server builds 8 min, units 4 min 45 s) | green ([`before-day.log`](before-day.log)) |
| §Before sitting 2 | `fb73ee025`, `bff4f67a0`, `72819d6cd` | 3 min 31 s, then 3 min 53 s | stopped at `range.py`: no `$DATA/uscine_crc1` in a fresh clone; green after `fetch_data.py ... uscine_crc1` ([`before-sitting-2.log`](before-sitting-2.log)) |
| P, F, M (`phone.sh dry`) | `fb73ee025` | 2 min 46 s | green ([`element.log`](element.log)) |
| 5 (`hwclip.sh dry`) | same | 2 min 49 s; again 5 min 20 s | **first attempt failed** protocol A's "no paced frame fed late" (2 fed late, 29 of 248 late, the no-preference arm) ([`hwclip.log`](hwclip.log)); second green ([`hwclip2.log`](hwclip2.log)) |
| GPU (`gpu_depth.sh dry`) | same | 17 s | green; the planted run failed its planes control, as it must ([`gpu.log`](gpu.log)) |
| 2 at G 8 (`make_dbt_units.py ... --slices 12`, `hwdbt.test.mjs --rounds 2`), in its own worktree | `bff4f67a0` | 1 min 11 s, then 10 min 18 s | 24 of 24 ([`hwdbt.log`](hwdbt.log)); `output` G 8 over G 1, as written, software: 4.80 × `full` (456.4 against 95.0 ms), 3.99 × `crop` (165.4 against 41.5) |
| 12 (sliding arm over DevTools, `adb` stood in by `adb-dry.py`) | `72819d6cd` | 7 min 48 s | three visits whole, each fresh, 40 decoded a pass ([`sliding.jsonl`](sliding.jsonl), [`sliding-summary.txt`](sliding-summary.txt)) |

The worktrees of §Before the day landed at the branch tips: `claude/hardware-table` `bc30ac817` (the card's sitting-1 pin
`85e4ea1d8`), `claude/cache-cold-read` `03080234a` (pin `f0a48b5ff`), `claude/us-element` `fb73ee025` (pin `bbcc5f7c5`); the other
four tips equal their pins. The G 8 test ran in a separate worktree because `--slices 12` rewrites the units the phone's cell reads.

Cell 12, VmRSS + VmSwap (MB), *measured* here: S-transfer peak 1 098 and 1 035, S-shared 3 544; pass 10 over pass 1 0.81, 0.95 and
0.97; the mean of passes 8–10 over 1–3 **0.88, 0.98 and 0.61**. The card's run read S-shared's mean ratio as 1.12.
