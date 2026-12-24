# APP-COST-PARITY-FIX-REVIEW: findings (2026-12-24)

Blind (the fix's status file `by: jYtcjtwK`; this session `btvLgKp8`). Read at `claude/app-cost-parity-fix` 895d61dea
(PR 837, into `claude/app-client-cost`, its base an ancestor) and `claude/app-cost-parity-store` 305014301 (PR 836, into
`claude/app-trial-compose`, its base an ancestor). Nothing run on a phone or an emulator.

## 1. The re-derivation, from the raw samples first (*derived*)

A scratch script, not the fix's `costs.py`, read the 21 `samples.jsonl` of `run-51510052099-4faf52b55`. In every
round the kept arm's first sample holds only pids 3976 (`webview_service`) and 4085 (`webview_apk`), the same pids in
all 7 rounds with ticks rising (6 → 16): they predate each launch, so they are counted from the first sample. Compose's
and Chrome's packages are force-stopped before each launch and counted from zero. Ticks per round:
K 774, 760, 771, 756, 786, 766, 748; C 459, 461, 455, 443, 440, 425, 433; B 801, 775, 787, 766, 755, 744, 757.

| ratio, processor ticks | recomputed: median (range), 7 rounds | page and `verdict-rederived.json` |
|---|---|---|
| K ÷ C | 1.707 (1.649–1.802) | 1.71 × (1.65–1.80) |
| B ÷ C | 1.730 (1.681–1.751) | 1.73 × (1.68–1.75) |
| B ÷ K | 1.013 (0.961–1.035) | 1.01 × (0.96–1.04) |

Equal at every digit. The dropped launches are as stated: Compose 207 and 219 ticks in rounds 1 and 5, Chrome 99 in
round 2. The ranges K 748–786, C 425–461, B 744–801 hold. The fix's `costs.py` on the same directory gives a JSON identical to the
committed `verdict-rederived.json`. Sensitivity: counting the two provider processes from zero too gives K ÷ C 1.75 ×
(1.69–1.86); the page's choice (subtract them) is the right one, since they outlive the visits.

## 2. Code (D1)

* `costs_test.py`: 6 tests pass. Five mutants of mine, each killed: the fallback without the package filter (the old
  behaviour); `before.jsonl` ignored; `before` not subtracted; `before`'s ticks set to 0; a pid absent from `before`
  counted as zero ticks.
* `run.sh`: `bash -n` clean; the pre-launch sample follows the force-stops and `pm clear` and precedes `launch`.
  `sample.py` with its stop file already present writes one line and exits (run against a stand-in `adb`), and
  `before_launch` reads it. Not run on an emulator (the fix says so).
* The simpler form: none simpler gives the behaviour; the fallback exists only so the one committed run can be re-derived.

## 3. D2 and D3

* D2 holds: on `claude/app-trial-no-socket` (`KEPT_ROOT`) `lab/viewer-shell/serve.sh` runs `series-server --raw-quic`
  behind `loopback-relay`; `Carrier.kt` is an OkHttp `WebSocket`; `run.sh` sets `adb reverse` on the relay's port.
* D3 holds: `Store::new(VIEW_MEMORY)`, `256 << 20`, the value of `client/view/controller.js`'s `VIEW_MEMORY`; `Store`
  (`client/native/src/view.rs`) evicts past its budget and `want` asks only what the budget holds. 217.7 MiB recomputed:
  56 × 1142 × 1785 × 2 bytes = 228 308 640 B (*derived*). Not built here: `client/native/build.rs` needs the decoders'
  payload (`ingest/tools.sh`).

## 4. Scope and the gate

Nothing outside the brief changed (7 files on PR 837, 1 on PR 836). Comment budget ok; merged in a scratch tree onto
`claude/app-client-cost`, no conflict and every line doc under 12 288 bytes. No CI check ran on either head (none is
triggered by these branches). The whole gate was not run here (no WASM toolchain in this container).

## Minors (none blocks)

* m1: the fallback subtracts every non-package process of the first sample. For the kept arm a WebView renderer started
  by the launch is not the package's name; in this run none was in a first sample (checked above), and every later run
  has `before.jsonl`, so nothing moves.
* m2: `lab/app-client-cost/*_test.py` is not in `scripts/gate.sh` (before this fix too).
* n1: the page's "`dbts_a1` decoded is 217.7 MiB" is not labelled *derived* and gives no arithmetic.

ready to merge: claude/app-cost-parity-fix, 895d61dea (PR 837 into claude/app-client-cost); claude/app-cost-parity-store, 305014301 (PR 836 into claude/app-trial-compose).
