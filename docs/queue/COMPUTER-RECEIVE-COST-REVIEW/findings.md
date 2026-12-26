# COMPUTER-RECEIVE-COST-REVIEW: findings (2026-12-26)

Blind review of `claude/computer-receive-cost` at `d6013f775` (draft PR 922, into `claude/release-v0`). This session wrote none of
the work (the row's `by:` is another session). Read against the brief, the row's pre-registered page
(`docs/native/evidence/computer-receive-cost.md`) and §Reviews of `docs/queue-measure-2026-12-22.md`.

## What holds

* **Pre-registered.** The protocol was pushed at `19cc754d8` (20:46 UTC). The counted runs are at `1ea78a882` (Linux, macOS) and
  `9072a2d51` (Windows). The only change to §1–§4 after it is in `0a3e47b10`, made before the counted run: a fixture line (the
  release's ranked uni streams) and a reading line. No rule, count or prediction moved.
* **The rows are what the page says, and every number recomputes.** `re.py` and `re2.py` here, run on
  `lab/recv-cost/rows/*.jsonl` at `d6013f775`, give every median, range, core figure, 2.0× send count, loss-cell ratio and
  "n of 7" in §5.1–§6 to the printed digit. 154 fills, 123 200 of 123 200 frames exact.
* **The code.** `peer_ack_every_ten_cuts_a_quinn_client_s_acks` and the lever test pass (`cargo test -p series-server --features
  lab-levers peer_ack_every`). A mutant redone: with the `ack_frequency_config` call removed, the test fails with "default 1623,
  peer_ack_every=10 1668". The workflow runs on a push to its own branch only, with `contents: read`, no secret and actions pinned by
  commit. No existing workflow is changed. CI's gate is green at `d6013f775` (product, lab, native, deploy).
* **Chrome's launch.** The installed Chrome, headed (under `xvfb-run` on Linux). It gets a fresh `--user-data-dir`,
  `--no-first-run` and `--no-default-browser-check`, and `--no-sandbox` only as root, which a runner is not. Inside it runs the
  product's `session.js` in a worker. The quinn window is a 16 MiB stream window with an unlimited connection window, and
  GRO and URO are printed: 64 segments a call.

## B1 (blocker): on ACK rate, the quinn arm that decides macOS is not at its best

*Measured, from the rows.* On Linux, the one system with both ACK rates, one ACK in 10 is the slower quinn arm on loopback. At
`loop-250k` it reaches 395 [101–418] × 10⁶ B/s against 443 [437–458] at quinn's default, and at `loop-32k` 101.5 [25–102] against
119.9 [120–120]. **Every slow quinn fill in the rows is at `--peer-ack-every 10`.** There are seven: on Linux `loop-32k` rounds 1
and 2, and on macOS `quinn` `loop-250k` rounds 2 and 6 (26.6 and 5.3 × 10⁶ B/s), `quinn-apple` `loop-250k` rounds 1 and 4, and
`quinn-apple` `loop-32k` round 1. In each, nothing was lost and neither side was busy. The 14 Linux fills at the default have none.
macOS ran only the one-in-10 arms, so the rule's "quinn at its best" there is the arm that stalls. §6 says the stalls' "cause
[was] not found". The rows tie them to the ACK rate, though by association only: the cause is not separated. *Theory*,
not tested: in the 37.7 s fill the server's cwnd ended at 41 591 B, against 750 714 in a 7.5 s one. That fits `bbr`'s
bandwidth estimate falling when ACKs come ten packets at a time.

So the macOS verdict ("the rule holds, weakly", 124 against 106, 4 of 7 paired) rests on an arm below its best, and the brief
asks for exactly that check. The arm's direction is not known in advance: without the stalls, quinn may clear the bar
plainly, or the median may move either way.

## M1: Chrome's arm ran against a server with a lab flag on

Every Chrome row has `server_flags: --peer-ack-every 10`, so the server was not the product's. The page says this leaves Chrome
untouched because "Chromium does not advertise `min_ack_delay`", and gives no source. The QUICHE source has
`if (min_ack_delay_us_draft14_.HasSendValue()) { params->min_ack_delay_us_draft14 = ...` (`quiche/quic/core/quic_config.cc`,
main, read 2026-12-26). That means the parameter is sent only when something sets it. This review did not read what does,
or under which flag. Measuring Chrome against the server at its default settles it, and the rerun below does that.

## Minor (for the gathering row)

* m1: §5.1 labels the Linux arm `quinn (one ACK in 10)` as the "quinn client at its best" while `quinn-ack2` beats it. Once B1 is
  rerun, the table should say which arm is the best one.

## Ends

Not ready to merge. Fix rows appended: COMPUTER-RECEIVE-COST-FIX (B1, M1, m1 on PR 922) and its review.
