# NATIVE-KEEP-ALIVE-ARM-FIX-REVIEW: findings

Blind review of `claude/native-keep-alive-arm` at `311508523` (draft PR 834 into `claude/native-first-version-phone-arm`,
whose tip `e57be3345` is the merge base, so the merged tree is the branch's tree), against NATIVE-KEEP-ALIVE-ARM-FIX's
brief and plan. Reviewed 2026-12-24 by a session that wrote none of it. Container: 4 cores, Linux, no phone, no netem,
no lab host. Nothing was measured here.

## What was rerun

| claim | rerun here | result |
| --- | --- | --- |
| page pushed before the first counted run | `repos/.../activity` for the branch | `fdb7bcf47` (page, runner) pushed 22:35:02Z; the rows' commit `8c1c8bae2` pushed 22:44:44Z; the page's pre-registered sections unchanged after it (`git diff fdb7bcf47 311508523`: only §Results filled) |
| the order is the seed's | `random.Random(20261224)`, three shuffles | rounds 0–2 match `order.tsv` |
| `runs.tsv` from the rows | `keep_alive_rows.py rows/2026-12-24-keep-alive` | byte for byte the committed file |
| the page's table | recounted from `runs.tsv` | C0 16 `done`, 4 `timeout` (rounds 0, 10, 12, 17), `pings=4`; C0-ka 20 `done`, 16 at 34–44 ms with `pings=4`, 4 at 1 503–1 510 ms with `pings=5` (rounds 1, 10, 11, 12); E-err 20 `done`, 0–312 ms, `pings=5` |
| the verdict row | the page's table applied | C0 died in 4 ≤ 10: the third row; no arm chosen, `E-os-ka` leaves |
| the arms are §1.6's | `keep_alive_cell.sh` read against §1.6 (on `claude/native-transport-decision`) | C0 `--mode none`, C0-ka the same and `--keep-alive-ms 1500`, E-err `--mode migrate --trigger stall`, one fill each on `emulate.sh`, interleaved: as §1.6 writes it |
| switch-client tests | `cargo test` in `lab/switch-client` | 31 passed |
| `phone_test.py` | run; mutant `KEEP_ALIVE_MS = 900` | passes; the mutant fails (exit 1); restored |
| B3 and §Sitting 3 (ledger `39adec4a0`) | recomputed | 0.05 + 3.05 + 3.5 = 6.6 GB; +3.1 = 9.7; with R 10.2, 14.3 under what is left (24.5 − 10.2); 230–270 + 150 + 90 = 470–510 min |
| nothing outside the brief | `git diff --stat 1bd3aa49f 311508523` outside the rows | 7 files, each named by the brief's plan items (1)–(4) |
| line doc, comment budget | the gate's two steps on the tree | `docs/lines/native.md` 12 261 B ≤ 12 288; budget ok |

## Attacked first: is the emulated cell §1.6's as written?

**Yes, to the letter**: the arms, the fill at Wi-Fi lost, the interleaving and the harness §1.6 names
(`lab/switch-client/emulate.sh`). But §1.6's case — C0 dead on a fill at Wi-Fi lost — was measured on a different
harness: `migration-arms-emulated.md`'s 78 of 80 are `lab/switch-client/emulated.py` on GitHub's runner (three
namespaces with a router, netem 20/40 ms and 50 Mbit/s, a table per network), while on `emulate.sh` C0's fill had one
run (`cells.sh`'s `none-os-fill`, 12-21). §1.6 names the one harness and cites the other; the page's prediction "dies in
20 of 20" rested on that. The pre-registered third row caught the gap as it was meant to.

## Attacked second: does N's arm follow from the rows?

**Yes, as pre-registered**: C0 died in 4 of 20, so the cell chose nothing, and `E-os-ka` left Sitting 3 on its
from-source tie (§5.3, corrected). B3, the totals and §Sitting 3 match. The post-hoc reading (the 4 C0-ka runs whose own
traffic did not move were moved by the keep-alive at 1.50–1.51 s) is labelled as read after the run.

### M1. The page's reason the two emulations differ is contradicted by the earlier rows (major, not blocking)

`client-keep-alive.md` §Results, *theory*: C0 lived because "the route via b comes back 0–0.3 ms after the change, while
an ACK the client owes … is still waiting", and "The earlier netem emulation, where C0 died in 78 of 80, had the route
back later (*NM* §5.2, delays of 20 and 40 ms each way)." Half those 80 are `lost-0`: `emulated.py`'s `switch()` adds the
default via `cell` right after removing Wi-Fi's address ("`time.sleep(s_emul)`" with `s_emul` 0, *source*), and there
C0's fill died in 38 of 40 (*measured*, `migration-arms-emulated.md`: the two that finished were both `lost-0`). The
route came back at once in both harnesses, so its timing is not what sets them apart; netem's delay and rate, the
router, or the per-network tables may be (*theory*, untested). The netem delays are the links' one-way delays, not the
route's return.

*Consequence:* NATIVE-KEEP-ALIVE-LATE-ROUTE's plan (one knob delaying the route via b above the ACK delay) is built on
this sentence and may again fail to reproduce the case. The simpler form exists: §1.6's three arms on `emulated.py`'s
`lost-0` fill, where C0 already died 78 of 80 — one `ARMS` entry (`C0-ka`), run on a runner with netem by the file's
*CI machines* rule — and no new knob. *Action, same day:* LATE-ROUTE's brief amended (by this review, in place) to
correct the sentence in place first and to choose between the two forms on that ground before its page.

### m1. `keep_alive_rows.py`'s docstring names a column it does not print

"the last packet sent before the route via b" — the column is `route_ms`, the route's row less the change's (negative
for E-err, whose change comes first). A clause.

### m2. The page's pre-registration time is not its commit's

"*Pre-registered 2026-12-24 23:00 UTC*"; the page's commit is 22:34:59Z and its push 22:35:02Z. The order holds either
way; the stated time is wrong.

Both minors are wording; per the file's rules they are gathered by the closing row, no fix row for them.

ready to merge: `claude/native-keep-alive-arm`, `311508523` (the row says not merged; nothing merged here).
