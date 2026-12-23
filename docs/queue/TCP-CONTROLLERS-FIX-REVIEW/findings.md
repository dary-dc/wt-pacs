# TCP-CONTROLLERS-FIX-REVIEW: findings (2026-12-23)

Blind review of TCP-CONTROLLERS-FIX (written by another session, `by: RNZ13Rh8`): the server change `claude/ws-controller`
`7cbe995d0` (draft PR 724 into `claude/release-v0`) and its run `claude/ws-controller-run` `bd137bdb5` (draft PR 732 into
`claude/tcp-controllers`), against the brief (queue-measure-2026-12-22 §TCP-CONTROLLERS-FIX) and §Reviews.
Fixture of every rerun here: one cloud container, Linux 6.18, root, `tcp_allowed_congestion_control` = `reno bbr`, default `bbr`.

## Checked

* **The change is the brief's (1).** `set_congestion` sets `TCP_CONGESTION` on the WebSocket listener, reads it back, WARNs once and
  keeps the default when refused, never refuses a session; `--ws-congestion` (default `bbr`) chooses another; the banner prints
  `ws_congestion=` with the value read back. No sysctl on the default: `host-setup.sh` only loads `tcp_bbr` and appends `bbr` to
  `tcp_allowed_congestion_control` (live, `/etc/sysctl.d/60-wt-pacs.conf`, `/etc/modules-load.d/wt-pacs.conf`). Nothing else in
  `server/` or `deploy/` changed. The run's cherry-pick `f09e8705b` has the same added and removed lines as `e38b86461`, so
  the run measured the reviewed change.
* **The refusal the deploy would meet, shown (measured, this container).** As uid 65534 a listener asking `cubic` (not on the
  permitted list) got `EPERM` and kept `bbr`; asking `bbr` (on the list) was set. As root both were set. So the host-setup step
  is needed for a container without `CAP_NET_ADMIN`, as the fix says.
* **Tests rerun:** `cargo test` (server) green: the 12 `websocket` tests and the flag test; `deploy/host-setup_test.sh` all pass;
  `lab/ws-controller/summary_test.py` 2 pass; `lab/htj2k-transports/checks.test.mjs` 29 pass.
* **Mutants redone, each killed:** server: no setsockopt; the asked name returned instead of the read-back; the NUL not stripped;
  a refusal that panics; the flag's default `cubic`. host-setup: `bbr` appended twice; the default controller set too; no
  sysctl.d file; no modules-load file; a failed `modprobe` ignored. summary.py `causes`: the 3 s threshold moved to 3.5 s;
  `ended` never named; the first dial counted; a failed dial not named. checks.mjs: check 1 reading the host default over
  `socketCc` (the new test fails).
* **The dial log (brief's (2)).** `ws-dials.ts` wraps the product's WebSocket session: each dial, open, failure and close with its
  time; `live` and `quietMs` on a close; the row's `wire` and `redials`.
* **The run against the plan (brief's (3)).** Page §12 at `299119a2c` (committed 08:12:02Z) is an ancestor of the smoke run's
  commit (run 51283781013, created 08:12:06Z) and of the counted run's (51286339376 at `c3fd44dab`, 08:26:03Z); §12's
  protocol text is unchanged from `299119a2c` to the tip. Every one of the 240 counted rows names page `299119a2c`. Forms
  `b1-40`, `r1-40`, two runs of ten rounds, `aa_rule.py`: as planned. `summary.py` rerun on the committed rows gives
  `summary.md` line for line. 0 VOID, 0 TIMEOUT, 0 crash, every frame exact, Chrome 158.0.8127.88 throughout.
  §12.1's table and Q1–Q3, Q5 figures recomputed from the rows: F ×6.27–6.37 / ×2.79–2.82; G ×6.8–6.9 / ×3.8–5.2;
  J ×6.9–7.0 / ×2.8–3.2; re-dials 19 in 18 of 40 (asked `cubic`, `b1-40`), 1 of 40 in each `bbr` copy, 0 at `r1-40`; all 21
  closes `live`, `quietMs` 3000.35 ms and up, two at 6.0 s. The 3 s silence rule's question is answered and its change
  proposed to the owner, not made, as the brief asks. Claims stay inside 20 Mbit/s, 40 ms, the two forms; busiest core 0.20.
* **Arms at their best:** both are the kernel's own controllers with the runner's defaults (`tcp_notsent_lowat` 16384
  recorded), the product's client and server.

## Minors (none blocks)

* **m1.** The wiring is untested in `server/`: with `run_server` passing `"bbr"` instead of `config.ws_congestion`, every server
  test passes (172 + 8 + 5 + 1, rerun here). The lab's check 1 caught such a fault on the run (the asked-`cubic` arm read
  `cubic`), but the gate would not. One test of `run_server`'s banner with `--websocket --ws-congestion reno` closes it.
* **m2.** §12.1 Q4: "0.13 s for every first dial": the median is 0.128 s; 3 of 240 first dials took 1.13–1.25 s (all `r1-40`, a
  lost SYN's one-second retry is the likely cause: theory). And "1.05–1.20 × the bytes owed (median 1.09)" mixes two counts:
  `relayOffered` ÷ `needed` gives 1.05–1.205, median 1.102; `relayCrossed` ÷ `needed` 1.042–1.191, median 1.089.
* **m3.** design.md's Decided row (both branches) labels §10's "re-dialled in 17 of 40 visits" **measured**; §10 and the fix's
  own brief call it derived from bytes (the rows of §10 log no dial). §12's 18 of 40 is the measured one.
* **n1.** `summary.py`'s `>= SILENCE_MS` boundary has no test, and the rows sit at 3000.35 ms: a `>` would still pass the test.
* **n2.** PR 732 carries the server commit (`f09e8705b`) into `claude/tcp-controllers`, beside PR 724 into `claude/release-v0`:
  the same change by two paths; merging 723's line into the release brings it twice (same lines, so no conflict expected).
* **n3.** `docs/lines/transport.md` is 12 287 of 12 288 bytes on a scratch merge onto `claude/release-v0` (12 260 onto
  `claude/tcp-controllers`): the step passes; the next line added there will not.

## CI

The reviewed commit pushed unchanged as `claude/release-ws-controller` (`7cbe995d0`), so CI's gate runs on it (§Merges): run
[51298864799](https://github.com/dary-dc/wt-pacs/actions/runs/51298864799), `gate` and `deploy` both green (10:04Z).

## Verdict

No blocker. Ready to merge: `claude/ws-controller`, `7cbe995d0` (PR 724, into `claude/release-v0`, at the owner's word);
`claude/ws-controller-run`, `bd137bdb5` (PR 732, into `claude/tcp-controllers`). m2, m3 and n3 are doc wording or size, for the
row that gathers such minors; m1 and n1 are test gaps, not defects a reader pays for: no fix row.
