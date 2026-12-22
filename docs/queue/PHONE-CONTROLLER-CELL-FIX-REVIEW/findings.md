# PHONE-CONTROLLER-CELL-FIX-REVIEW: findings

Blind review, 2026-12-22, by a session that wrote none of the work (`by: 4kvWi4ij`; the cell's `by: 9Lv2dwPT`, its fix's
`by: FTTyJeja`), by §Reviews of `docs/queue-measure-2026-12-22.md`. Read: PR 653, `claude/phone-controller-cell` at
`cd5b6c9e8` (two commits over the reviewed `daec7367f`); `docs/queue/PHONE-SHORT-SITTING/page.md` §Sitting C at ledger
`3d48a6e8f`, against `docs/queue/PHONE-CONTROLLER-CELL-REVIEW/findings.md`.

**Verdict: ready to merge: `claude/phone-controller-cell`, `cd5b6c9e8`.** B1, B2 and m1–m4 closed; nothing outside the
findings changed; no blocker. Not merged (the row's brief).

## B1: the rule, re-read against the owner's words

* **Pushed before any row.** `3d48a6e8f` (18:18 UTC) is on `claude/work-ledger`, and the page has not changed since. No
  cell C row exists on the ledger (no `controller-wifi.jsonl`, `controller-mobile.jsonl` or cell C `clocks.txt`). Nothing
  ran on a phone or on the lab host.
* **The rule now bounds the times.** On both links, F's and J's median ratio against `bbr` must be at most 1 + δ, with
  δ = 0.05, and neither may be *higher*. `controllers.py` reports `median ratio` and `within 1 + delta` for each reading,
  with `DELTA = 0.05` cited to the page.
* **δ's reason, recomputed** (*derived*). The per-pair `bbr` / `cubic-restart` fill ratios of 2026-11-11 come from
  `lab/phone/rows.py` over `4e492c92`'s raw rows, run as `docs/phone-rows/README.md` §Reproduce says. Their log
  standard deviations are 0.119 on the tether (n = 11) and 0.099 on Wi-Fi (n = 10), as the page says.
  1.25 × 0.11 ⁄ √12 = 0.040. The Wi-Fi median is 1.084.
* **The tie figures, recomputed** (*derived*, 200 000 simulated sittings of 12 log-normal pairs, this session):

  | | σ 0.11 | σ 0.2 |
  | --- | --- | --- |
  | a tie passes one reading | 0.902 | 0.760 |
  | a tie passes all four readings, taken as independent | 0.661 | 0.334 |
  | 5 % slower passes one reading | 0.497 | 0.495 |
  | 8 % slower passes one reading | 0.225 | 0.338 |
  | (b) refuses one reading | 0.388 | 0.387 |
  | (b) refuses over four readings | 0.86 | 0.86 |

  The page's figures are 90 % (76 %), about ⅔ (⅓), half, 22 % (34 %), 39 % and 86 %. Each matches.
* **Against "a change must not be slower on any of the times".** The rule cannot promise *no* slowdown: twelve pairs
  cannot tell a few percent from noise. It now promises *no slowdown larger than the noise*. A candidate whose true median
  is 5 % slower still passes one reading about half the time. It must pass all four, so it is proposed about 6 % of the
  time. The page says this in its own words, and it gives the reason δ is not 0: a tie would fail one reading in two. It
  also gives the reason option (b) is not used: a candidate equal on time and half on bytes would almost never be
  proposed. I take this to be a faithful reading of the owner's words, and it is stated where the owner reads it.
  **Closed.**

## B2: `across_switch()` splits at `issued`

`viewer_cells.py:578` reads `s["issued"]`. The new test,
`test_a_wait_asked_while_the_switch_ran_is_counted_after_it`, is the review's case: `disable` issued at 6.4 s, returned
at 6.9 s, and a 2 400 ms wait asked at 6.56 s. **Mutated:** reading `s["s"]` again fails it. Rows from before `issued`
existed would raise `KeyError`. No cell S row has been recorded. **Closed.**

## m1–m4, traced

* **m1.** The test `test_the_clocks_allowance_holds_a_session_1_s_early_and_not_3_s` covers both allowances. Its earliest
  row is not its first. Each of these mutants fails it: `EARLY_S` set to 0.0, `EARLY_S` set to 5.0, and `min` dropped
  from `sessions()`. **Closed.**
* **m2.** `HEADER_B = {4: 28, 6: 48}` is keyed by `client_family`. `server/telemetry/src/path.rs:109` writes that field
  as the integer 4 or 6, so the key matches. The test fails when IPv6 is set to 28. **Closed.**
* **m3.** `--offset` is the host's clock minus the laptop's, and it is subtracted from the host's stamp. The sign is
  right: the test fails when it is added and when it is dropped from `sent()`. The page's checks read both clocks into
  `$OUT/clocks.txt` and pass the difference over 1 s as `--offset`. Run by hand on a synthetic session 90 s past its
  open, the command gives `{'bbr': 1}` outside with `--offset 0` and owns it with `--offset 90`. **Closed.** See n1.
* **m4.** The cap is now `--most-mb 3500`, the derived figure. `viewer_cells.py:527` starts no open past the cap. At
  89 MB an open, the 39th starts at 38 × 89 = 3 382 MB, so the derived 3.5 GB binds, as the page says. **Closed.**

## Rerun

At `cd5b6c9e8`:
* `controllers_test.py` ran 9, OK.
* `viewer_cells_test.py` ran 49, OK.
* `switch-client/phone_test.py` gave all `ok`.
* `scripts/comment_budget.sh` passed.

16 mutants were redone and 13 were killed. These survived:

* **n1.** `--offset` reaching `sent()`. If `main()` drops `a.offset`, or `read()` drops `offset_s`, no test fails. The
  code is right at `cd5b6c9e8`: the end-to-end run above shows the command honours the flag. *Nothing to do now:* this is
  a test gap, not a defect that a reader, the server or the network pays for. It needs one command-level assertion,
  added by whichever row next touches `controllers.py`.
* **n2.** `mid <= 1 + DELTA` against `<`. A float ratio equal to exactly 1.05 is not a case that arises, so this
  changes nothing.

`scripts/gate.sh --quick --no-browser` stops at its prerequisite: `client/transport/wasm/pkg/transport_wasm_bg.wasm` is
missing, as in both earlier runs. This container has no `wasm32` target, and nothing was installed. The log is
`gate.log` here. There is no CI run on `cd5b6c9e8` (0 check runs), because the branch is not `claude/release-*`. The
change touches only `lab/phone/` Python and two Markdown files. Each of them was run above.

**Scope.** The tools commit `7ae7a51c4` touches `controllers.py`, `viewer_cells.py` and their tests, and the README's
§Cell C read. `cd5b6c9e8` touches the line doc. The ledger commit `3d48a6e8f` touches §Sitting C only. Each change
maps to B1, B2 or m1–m4, and nothing else changed. Looking for a simpler form found none: the fix is a constant, a
dict, a flag and one key.

*Theory, not measured:* the "about two in three" over four readings treats F and J as independent. They come from the
same opens, so the joint pass rate on a tie is likely somewhat higher. This does not change the rule.

## For the owner

The fix does what the first review asked.

* **Your rule.** "Not slower on any of the times" now means not slower by more than about 5 % at the median, on fill and
  on jump, on Wi-Fi and on mobile. 5 % is about as small a difference as twelve tries can see.
* **What it lets through.** A setting truly 5 % slower would get through all four checks about once in sixteen evenings.
  A setting that is truly equal on time gets through about two evenings in three.
* **If you want stricter.** A tighter promise needs more tries per evening, not a stricter-sounding rule.
* **The Wi-Fi-switch correction.** It is now in the code, and a test fails without it.

The branch is ready to merge whenever you or the coordinator choose.
