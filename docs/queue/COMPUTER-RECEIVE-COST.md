state: done
started: 2026-12-25 20:40 UTC
heartbeat: 2026-12-25 23:07 UTC
by: oqXiSG5w
outputs: claude/computer-receive-cost, d6013f775, PR 922

## Resume

2026-12-25 22:57 UTC: Results, verdict, plain prose, design Open 7, line doc pushed (d6013f775); RECEIVER-OVERRUN-SENDS + review appended to the queue. Waiting on PR 922's CI gate at d6013f775, then ledger.py done.
2026-12-25 22:33 UTC: Still waiting on Linux's counted job (run 51851351102). Next unchanged.
2026-12-25 22:03 UTC: Waiting on Linux's counted job (run 51851351102, started 21:35, loss cells ~65 min). macOS and Windows rows in at 681cb6b1c. Next: Linux artifact into lab/recv-cost/rows/, §5, line doc (native.md at 12 280 of 12 288 bytes: trim), done.
2026-12-25 21:47 UTC: Rows of macOS and Windows committed (lab/recv-cost/rows/). Linux still running in run 51851351102 (loss cells ~65 min). Next: Linux artifact, §5 results, line doc, done.
2026-12-25 21:42 UTC: Counted: Linux and macOS in run 51851351102 at 1ea78a882; Windows alone in run 51852143824 at 9072a2d51 (its build swaps fixed after the counted run started). Next: wait both, download artifacts (gh api repos/dary-dc/wt-pacs/actions/runs/RUN/artifacts) into lab/recv-cost/rows/, summary, §5, line doc, done.
2026-12-25 21:34 UTC: Counted run pushed at 1ea78a882 (ROUNDS=7, COUNTED=yes; Windows untested past its build fix d4be7b5e0). Pilots not counted. Next: wait for the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/computer-receive-cost&event=push), download artifacts into lab/recv-cost/rows/, summary, §5, line doc, done.
2026-12-25 21:21 UTC: PR 922 (draft, into claude/release-v0). Pilots (not counted): Linux and macOS ran at 588c59755; Windows failed on WSL bash, fixed at 3c0d96045 (portable_build: Git bash, cygpath). Next: Windows pilot at the tip; then ROUNDS=7 COUNTED=yes; rows into lab/recv-cost/rows/; §5.
2026-12-25 21:01 UTC: 0a3e47b10: lever --peer-ack-every (a954a07f0, tested, two mutants caught), lab/recv-cost rewritten, workflow pushed (pilot ROUNDS=1, COUNTED=no). Local Linux pilot ran (not counted). Next: read the CI pilot (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/computer-receive-cost), fix, then set ROUNDS=7 COUNTED=yes, push, wait, commit rows, write §5.
2026-12-25 20:46 UTC: 19cc754d8 protocol pushed (docs/native/evidence/computer-receive-cost.md) on claude/computer-receive-cost. Next: server lab lever --peer-ack-every, lab/recv-cost restored from e0dd6d4 and made cross-platform (psutil, product session.js page), portable_build.py, workflow .github/workflows/computer-receive-cost.yml; pilot, then counted run.
2026-12-25 20:40 UTC: claimed. Next: the brief.

## Result

Measured, not merged: draft PR 922 into `claude/release-v0`, `claude/computer-receive-cost` at `d6013f775`. CI's gate is green on it. The local `gate.sh --quick` stopped at prerequisites (this container has no wasm-pack); the server tests pass with and without `lab-levers`.
Page: `docs/native/evidence/computer-receive-cost.md`, pre-registered at `19cc754d8`. Counted runs: 51851351102 (Linux, macOS, at `1ea78a882`) and 51852143824 (Windows, at `9072a2d51`). 154 fills, 123 200/123 200 frames exact. Rows are in `lab/recv-cost/rows/`.
Loopback ceilings, 10⁶ B/s, Chrome against the quinn client: Windows 168 against 234 (the quinn arm is server-bound): **no case**. Linux (the control) 162 against 395–443: no case.
macOS: Chrome 106 (0.85 Gbit/s) against quinn 124 (1.17×) and fast-apple-datapath 120. The rule holds, **weakly**: quinn was faster in 4 of 7 rounds, and stalled twice with no cause found. A rerun is owed.
Chrome's CPU per 10⁶ B is 8.00 on Linux, 7.50 on Windows and 11.70 on macOS; quinn's is 1.75, 4.45 and 5.80. fast-apple-datapath cuts it by 14 %, not the third predicted.
Under 2 % loss (Linux), N1's gap is the ACK rate. At one ACK in 2, Chrome is 1.055–1.090× slower. When the server asks quinn for one in 10, quinn becomes the slower one (Chrome takes 0.91× of its time).
Found: with `bbr`, Chrome on a Linux loopback made the server send 2.0× for each byte needed (half the packets declared lost). RECEIVER-OVERRUN-SENDS and its review are appended to test `bbr-bound` against it.
New: `--peer-ack-every`, a lab-levers flag (ACK_FREQUENCY), tested and caught by two mutants; `lab/recv-cost` rewritten for three systems; `.github/workflows/computer-receive-cost.yml`.
Owner: whether a macOS native receive path is worth a rerun on a real Mac (computers come second); and whether the server's 2.0× sends wait for RECEIVER-OVERRUN-SENDS.
