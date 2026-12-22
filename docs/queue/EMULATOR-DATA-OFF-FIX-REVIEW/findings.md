# EMULATOR-DATA-OFF-FIX-REVIEW: findings

Reviewed 2026-12-22, blind (this session wrote none of the work): `claude/emulator-data-off` at `f16f7a738`, draft PR 626
into `claude/emulator-pilot`, against EMULATOR-DATA-OFF-FIX's brief, `docs/queue/EMULATOR-DATA-OFF-REVIEW/findings.md` and
§Reviews of `docs/queue-measure-2026-12-22.md`. Every count below was recomputed from the committed rows.

**Verdict: ready to merge: `claude/emulator-data-off`, `f16f7a738`.** B1 and m1 to m4 are closed; nothing outside the brief
changed. Three minors (n1 to n3), none of which moves an answer.

## What holds

* **Nothing else changed.** `5630adad8..f16f7a738` touches six files: the two pages, the line doc, `emulator_networks.py`,
  its test, and the new `dials.jsonl`. No counted row changed (the run's directory gains `dials.jsonl` only).
* **B1 closed.** The results table, Answer (2), §For the owner and the line doc no longer say "20 of 20 on the `change`
  naming `wifi`" or "wait for the notice that names Wi-Fi"; each place carries a dated *corrected 2026-12-22, on review*
  note; (2) stays **not shown, 17 of 20**, misses rounds 1, 6, 15. The remaining "connect first" text (lines 19, 71) is the
  pre-registered question and its outcome table, quoted as written.
* **The recount.** `emulator_networks.py dials` rerun on the committed rows gives `dials.jsonl` exactly (110 lines, equal as
  JSON). An independent script of this review's, reading `handover.jsonl` directly: in the recycle arm at Wi-Fi's return
  24 dials, each one **directly** after a `change` naming `cellular`, none after one naming `wifi`; rounds with two return
  dials are 1, 5, 6, 15, whose first dials are the 4 earliest (4.41 to 4.51 s after the command, the readings' clock), 3 on
  `CELLULAR`, round 5's on `WIFI`; every later dial on `WIFI` (*measured*, order only).
* **The Chromium source** at `c3980b7950b4`, fetched by this review: `services/network/web_transport.cc` line 627 passes
  "`net::handles::kInvalidNetworkHandle,`" to `net::CreateWebTransportClient`; `net/base/network_handle.h` line 28
  "`// An invalid NetworkHandle.`"; `net/quic/dedicated_web_transport_http3_client.cc` lines 826 to 827
  "`CreateDatagramClientSocket( DatagramSocket::DEFAULT_BIND, target_network_,`" inside `DoConnect()`. The quotes are exact;
  the reading beside them is labelled *theory*.
* **m1, m2, m4 recomputed** from `emulator-network-switch/2026-12-22-data-off/`: offset −271 ms; the re-dial between the
  last cellular and first absent reading in 10 of 10 unpaired, 8 of 10 paired, rounds 5 and 6 at 0.13 and 0.15 s after;
  rounds 3, 4, 7 a failed first dial (`dial-failed` within 10 ms) and a second about 1 s later; first `dial` 0.18 to 0.98 s
  after the command; mobile to Wi-Fi 34.23 to 35.33 s unpaired; 29 of 30 `built` returns `died` across both runs.
* **m3 closed, mutants redone.** 15 tests pass. Of 11 mutants this review wrote, 9 fail a test, including m3's two
  (`earlier[0]` for `earlier[-1]`; `ready_before_closed` False when the old session never closed). Survivors: n2.
* Comment budget passes on both changed code files; the three lab test files pass. Not run here: the full gate (no
  `wasm-pack` in this container, as the fix row's log says).

## Minors (none blocks)

* **n1. The return window is drawn on unpaired clocks, the order across rounds on paired ones.** `switch_dials` (as
  `switch_order` before it) puts an event in a switch's window by comparing the page's clock with the host's unpaired
  (`sw["at"] <= e["at"]`), while `after_switch_ms` subtracts the offset (−1099 ms in this run). In recycle round 17, dial 4
  follows a `change` naming `cellular` at 0.50 s after the Wi-Fi command paired, −0.60 s unpaired; the tool files it under
  the earlier switch to mobile (`after_switch_ms` 12502) and its socket was `CELLULAR`. Paired, it is the earliest return
  dial of the run and a fourth miss: (2) as pre-registered 16 of 20, 25 dials, 4 misses among the 5 earliest. Stray
  `change`s naming `cellular` between switches occur in other rounds (0.4 to 6 s before the command), so whether this one
  belongs to the return is not decidable from the rows. No answer moves: (2) is not shown either way, every dial still
  follows a `cellular` `change`, and the early-dial reading holds. One line on the page naming the pairing used for (2) and
  round 17 as within its error would match what m1 did on the data-off page.
* **n2. A test gap in `switch_dials`.** Dropping the window's upper bound (`< ats[k + 1]`) passes every test; on the
  committed rows it gives 153 lines for 110. The test has one switch; a second switch in it would catch it. (Using the
  dial's time for `ready_at` also survives, and is equivalent on these rows: same 110 lines.)
* **n3. An uncounted run the result does not name.** The push of `3e371c866` (a `lab/` change) started run 51090659267 of
  `android-emulator-data-off.yml` (`paths-ignore: docs/**`), in progress at 15:05 UTC; the fix's Result says "No run". It
  counts for nothing, but the page names run 51073121544 for the same reason and should name this one too. Any later
  `lab/` push to this branch starts the hour-long cell again.

## Plain words for the owner

The correction is right. The page no longer says that reconnecting early works if the page waits for a notice naming
Wi-Fi; the recorded data show every reconnect started on a notice saying "cellular", and the ones that went over mobile
data were the earliest. The Chromium code quoted beside it says what the page says it does. One more reconnect, half a
second after Wi-Fi was turned back on, sits right where the two clocks' disagreement makes it unclear whether it came
before or after the switch; counted after, it is one more early reconnect over mobile data, which only strengthens the
same conclusion. The branch is ready to merge.
