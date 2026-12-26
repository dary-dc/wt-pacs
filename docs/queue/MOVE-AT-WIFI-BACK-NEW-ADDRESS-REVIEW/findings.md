# MOVE-AT-WIFI-BACK-NEW-ADDRESS-REVIEW: findings (2026-12-26)

Blind: this session wrote none of the work (the row's `by:` is another session). Read: `claude/reconnect-move-by-case`
`1cbe85068..046bc96df` (`docs/native/evidence/move-after-an-outage.md` §4 and §4.1, its rows under
`namespaces-wifi-back-51972160170/`, `reconnect-after-a-loss.md` §9, `docs/native/design.md`, `lab/reconnect-by-case/trace_read.py`,
`lab/switch-client/emulated.py`, `.github/workflows/move-at-wifi-back.yml`).

## Checked

* **Pushed before the first counted run.** §4 (theory, predictions, run) at `b276fa45c`, 16:01:25 UTC; the workflow at `7ece10d9b`,
  16:01:46; run 51972160170 created 16:01:51 on `7ece10d9b` (`gh api`), conclusion success; first try in the server log 16:04.
  §4's text is unchanged between `b276fa45c` and `046bc96df` (the diff only adds §4.1).
* **The server's log shows the new address.** Plain: 8 `migration initiated` lines, all `remote=[::ffff:10.1.0.2]` (8 ports).
  Masqueraded: 8, all `[::ffff:10.9.1.1]` (8 ports). In the patched quinn-proto 0.11.19 (rebuilt here with
  `scripts/patch_crate.sh quinn-proto`), `mod.rs` 3078–3080 takes `PathData::from_previous` only when the canonical IPv4
  address is unchanged, so 10.1.0.2 (from 10.2.0.2) is the new branch and 10.9.1.1 (unchanged IP, new port) the kept one.
  The quoted lines (`validated: false,` `paths.rs` 83 and 126; the 3× bound 160; "the congestion window will not grow until
  validation terminates" `mod.rs` 3075; `RttEstimator::new(config.initial_rtt)` 72; `rtt: prev.rtt,` 120) are there verbatim.
* **The control read first**, from `nat/waits.jsonl` and `order.tsv`: move less reconnect by round −228.5, −214.6, −232.0,
  −238.3, −214.6, −50.8, −155.5, −159.1 ms; 7 of 8 at −100 ms or less; lower median −214.6 = midpoint. §8's rule (n = 8,
  6 needed): **shorter**, §9's sign. The rig stands for the case, as the page says.
* **The new address**, then: +/− by round −290.1, −232.9, +22.8, −189.3, +79.8, −59.9, −158.6, −19.7 ms; 4 at −100 or
  less, 4 within ±100, 0 at +100; lower median −158.6, midpoint −109.2. **Not decided at this n**, as the page says. Every
  median and range in §4.1's first table recomputes from the rows; 32 of 32 tries exit 0 with 56 frames.
* **The rule applied as written.** §4 registered two outcomes: *shorter*, or *within 0.1 s / not decided with the median
  within ±0.1 s*. The result is not decided with both medians outside ±0.1 s: neither holds, and §4.1 says exactly that
  rather than forcing one. The predictions (both shorter; new within 0.05 s of the control) are refuted as stated
  (−158.6 against −214.6: 56 ms by lower median, 106 ms by midpoint).
* **The trace table** recomputes from `trace-read.jsonl` (validation 41.3–42.2 ms; 0.1/0.2/0.3 s bytes; pacing and window
  blocks), but for m3.
* **Code.** `trace_read_test.py` and `by_case_test.py` pass. Two mutants of `after_move` redone, each fails the new test:
  counting from the change instead of the migration; dropping the window bound on bytes.
* **Nothing outside the brief changed**: lab code, one new workflow (push to this branch only, `contents: read`, actions
  pinned by commit), the evidence page, §9's two lines and `design.md`'s evidence line. The line docs are within 12 288 bytes
  on a scratch merge of `046bc96df` onto `claude/reconnect-keeps-dead-wifi` (PR 968's base).
* The derived 1.3 × 0.11–0.16 ≈ 0.14–0.21 s an hour follows §9's 1.3 × 0.20 ≈ 0.25.

## No blocker

## Minors (none blocks; for the gathering row or the owner's rerun decision)

* **m1, the switch's phase is drawn per try, not per round** (`emulated.py` 337–338: one `rng.uniform` per arm), so a pair's two
  arms switch at different points of the frame. The reconnect's wait is bimodal on it: about 0.10 s when its switch came
  2–19 ms after the warm frames (new rounds 2 and 4, control round 5) and 0.22–0.30 s otherwise. The two new-address pairs that
  went against the move (+22.8, +79.8) and the one control pair not at −100 (−50.8) are exactly those three. The page's "too
  uneven to call at eight tries" is partly the rig's: a rerun, if the owner asks one, should draw the phase once per round
  (pre-registered as such), which should cut the variance more than doubling n. The verdict as registered stands.
* **m2**, the theory's refutation compares the two cells' medians, run one after the other on the runner, not interleaved;
  the within-move trace (116–134 kB against 418–444 kB in 0.2 s) supports the same reading and is the stronger evidence.
* **m3**, the masqueraded 0.3 s bytes read 846.5–906.0 kB from the rows without the one slow try; the page says 848–906.
* **m4**, `emulated.py`'s `--rate-mbit` and `--fill-settle-ms` have no test; the run's `order.tsv` (0–243 ms draws) and the
  trace (250 kB a 0.1 s at line rate) show both took effect.
* **m5** (pre-existing, not this row's): `reconnect-after-a-loss.md` §9 names a queue row in `docs/` (CLAUDE.md §Names).

ready to merge: claude/reconnect-move-by-case, 046bc96df
