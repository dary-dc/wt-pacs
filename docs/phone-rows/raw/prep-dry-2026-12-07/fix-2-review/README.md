# PHONE-ROUND-PREP-FIX-2-REVIEW's dry runs (2026-12-07)

One cloud container (4 cores), Chrome for Testing 158 headless, loopback, software decode; `dbts_b1` and the three ultrasound
clips from the block's own fetch; `adb` stood in by `lab/window-size/adb-dry.py` (claude/window-size-trade `cdff6490a`), which
reads the local `/proc`. No phone, no Wi-Fi: no number here is a phone's.

* `block-tail.log`: the card's §Before the day block, verbatim, in `R=/root/phone-round-2026-12` (meson installed from pip
  first): `tools: ok`, exit 0, both unit makers under the venv.
* `cells-4-5.log`: cells 4 and 5 verbatim from `wt-us-element`, the venv first on `PATH` (`numpy`, `pydicom` import): fetch and
  forms for the three clips, then each stops at `hwclip.py`'s "adb sees no phone" (expected without a phone).
* `window-size-cpu-as-is.jsonl`: cell 11 from `wt-window-size-trade`, one round (G 1 and 8; W 8, 15, 30, 50, 63 and the A/A):
  12 of 12 visits, no error; each names one renderer, 17.3-28.5 s of CPU against a runner-up of 0.
* `window-size-cpu-0.jsonl`: the same with `ADB_DRY_CPU=0` (every renderer's utime and stime read as 0): 12 of 12 rows an
  error, "no renderer's CPU grew over the visit"; no memory reading taken.
* `cell11.log`: run.mjs's and summary.mjs's output for both.
