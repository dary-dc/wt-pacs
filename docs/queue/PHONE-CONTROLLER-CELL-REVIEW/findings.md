# PHONE-CONTROLLER-CELL-REVIEW: findings

Blind review, 2026-12-22, by a session that wrote none of the work (`by: eZg8q8fv`; the work's `by: 9Lv2dwPT`), by
§Reviews of `docs/queue-measure-2026-12-22.md`. Read: `docs/queue/PHONE-SHORT-SITTING/page.md` §Sitting C at ledger
`7e71ee8c4` and its m1–m3 note `da2c5ecc5`; PR 653, `claude/phone-controller-cell` at `daec7367f` (three commits over
`claude/release-v0` `524e57ed0`).

**Verdict: not ready to merge.** Two blockers, both cheap and both before any counted row: PHONE-CONTROLLER-CELL-FIX and
its review are appended to the queue file.

## What was checked

* **Pre-registration.** §Sitting C was pushed at `7e71ee8c4` (18:02 UTC). No row of the cell exists yet: no phone or lab
  host was used, so "pushed before the first counted run" holds trivially. It has a decision, each outcome and what it
  leads to, predictions P1–P5 each with what refutes it, a fixed rule, fixtures and limits.
* **Sources.** The three quotations of `docs/transport/transport-conclusions.md` §1 and the `docs/phone-rows/README.md`
  line were checked against the files. The figures from `sent-bytes.md` §9 (2.05 against 1.12; 15.25 s against 15.53 s;
  2.66 s against 2.01 s) are from PR 633, which is not merged. The page labels them correctly.
* **Arms at their best.** Each server is the B5 image (`0e3174c89`, an ancestor of `claude/release-v0`, built with
  `telemetry` and `lab-levers`). That commit has `Congestion::CubicRestart` and `Congestion::BbrBound`. All three servers
  start with the product's flags plus `--congestion` only (`deploy/server-start.sh` adds nothing more). From `0e3174c89`
  to the release, `server/src/transport` changes only in `server.rs`, mostly tests plus the quinn-proto port-only-change
  patch. No arm is hobbled.
* **Arithmetic** (*derived*, recomputed): 12 pairs × 3 servers + 3 warm-ups = 39 opens; 39 × 69 MB × 1.29 = 3.47 GB;
  10.4 + 3.5 = 13.9 GB; 15.8 + 3.5 ≈ 19.3 GB. The sign rule's threshold is right: P(X ≥ 10 | n = 12) = 79/4096 = 0.019
  ≤ 0.025, and P(X ≥ 9) = 299/4096 = 0.073.
* **Fields.** `controllers.py` reads `session_id`, `unix_ms`, `t_ms`, `sent_bytes` (= `udp_tx.bytes`), `sent_packets`
  and `lost_bytes`. All of them are in `server/telemetry/src/path.rs`'s `PathSample`. The "+28 B × `sent_packets`" count
  is the definition of `sent-bytes.md` line 55.
* **Tests rerun** at `daec7367f`: `viewer_cells_test.py` ran 48, OK; `controllers_test.py` ran 5, OK;
  `switch-client/phone_test.py` gave 35 `ok`; `scripts/comment_budget.sh` passed.
* **Mutants redone** (17, script in this session's scratch, every file restored afterwards). 14 were killed. These
  survived:
  * `EARLY_S` set to 0.0, and set to 5.0;
  * `sessions()` keeping the first row's `unix_ms` instead of the minimum;
  * `jump_ms` reading `steps[-1]`, which is equivalent for a one-frame `j` step.
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at its prerequisite because
  `client/transport/wasm/pkg/transport_wasm_bg.wasm` is missing, the same as the work's run. This container has no
  `wasm32` target and nothing was installed. The log is in `gate.log` here. No CI run exists on `daec7367f`: the branch
  is not `claude/release-*`.
* **Scope.** The diff touches cell C, `controllers.py` with its test, m1–m3 of PHONE-SHORT-SITTING-REVIEW, the README,
  the gate line and the line doc. Nothing outside the brief.

## Blockers

* **B1. The rule's "not slower" guard is the absence of evidence, not evidence of absence.** A candidate is proposed when
  "neither F nor J is *higher*". *Higher* needs 10 of 12 pairs, so a candidate slower in 9 of 12 pairs, by any margin,
  passes the guard. It can then be proposed on an R that is *lower*, and P2 predicts exactly that for `bbr-bound`. The
  rule quotes the owner's "a change must not be slower on any of the times", but as written it can ship a slower
  default.

  *Fix, before any row:* bound the times as well as testing them. Options, simplest first:
  * (a) a candidate's median F and J ratios against `bbr` at most 1 + δ on each link, with δ named and its reason given;
  * (b) also refuse a candidate slower in more than half the pairs on F or J.

  Each option's behaviour on a true tie is stated on the page: with δ = 0, a tie fails half the time on each reading. The
  rule is re-pushed, its commit cited, before the sitting.

* **B2. m2's closure is written but not coded.** README §Cell S (line 181) says "A wait asked between a switch's
  `issued` and its return is counted after the switch", and the page's m1–m3 note says the same. But `across_switch()`
  splits the steps at `s` (the return), and `issued` is written but never read.

  *Shown:* `across_switch` on a row with `disable` at `issued` 6.4 s and `s` 6.9 s, and a 2 400 ms wait asked at 6.56 s.
  The 2 400 ms comes out as **"longest wait before the switch"**, and "longest wait across it" reads 20.

  Sitting 1's baseline and its "steps painted after Wi-Fi off" (the prediction "at least 13") read this measure.

  *Fix:* split at `issued`. Add a test whose step falls between `issued` and `s`, and break it once.

## Minor (into the same fix)

* **m1.** The clock allowance is untested: `EARLY_S` survives both 0 and 5, and the `min` start survives. Add a session
  starting 1 s before `at` (it must be owned) and one 3 s before (it must not), and a file whose earliest row is not its
  first.
* **m2.** IPv6 headers are 48 B, not 28. The path row carries `client_family`, and a mobile carrier may well reach the
  host over IPv6. Using 28 B for every datagram undercounts R by about 1.4 % on such a link, the same for all three arms,
  but it moves P2's absolute 1.10 / 1.05. Take the header from `client_family`, with a test.
* **m3.** The join rests on the host's clock against the laptop's to within 2 s, and nothing on the page checks that. If
  the skew is more than 2 s, every session is counted outside every open, and the sitting's R is lost with no way to
  re-join. Add a check at the sitting's start (both clocks read, the offset written to `$OUT`), or a `--offset` on
  `controllers.py`.
* **m4.** `--most-mb 3200` is below the derived 3.5 GB for the mobile half. If `report.view.bytes` counts the jump's
  rewritten 29 %, the half stops near open 36, leaving 11 pairs and an incomplete second block. Ten of 11 still decides.
  State which figure binds, or set the cap to the derived one.
* **n1.** The page's first commit `7e71ee8c4` carries the session's default author. It is recorded, and it is not
  rewritten (no force-push).

## For the owner

The planned evening is sound. It uses three copies of the server that differ only in their sending setting, the right
build, the right series, a fair rotation and arithmetic that checks out. Two things must change before it is run.

First, the written rule could switch you to a setting that is slightly slower for the reader. It only asks that the
new setting not be *proven* slower, and 12 tries rarely prove a small slowdown. The fix makes it also not slower on
average.

Second, a correction promised for the Wi-Fi-switch test of the first evening was described but not actually made in
the code. It is a one-line change with a test.

Both are small and are queued as a fix row with its own review.
