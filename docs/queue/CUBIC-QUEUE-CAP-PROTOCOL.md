state: done
started: 2026-12-27 01:34 UTC
heartbeat: 2026-12-27 01:41 UTC
by: KzQiM1KX
outputs: claude/cubic-queue-cap 6e77c52df (protocol), 20db7002a; PR 1045

## Plan

Decided by the brief: a pre-registered protocol only, written by a session that builds nothing and will not run it; the candidate is the page at `a5ae4a590` (cap g·r̂·least, drain-round let-go).
1. Read what the trial reuses, cited not reworked: `evidence/controller-tests.md` (K1: R1D, R2D, arms, metrics, noise), the retired bound's neighbour cell (`transport-conclusions.md` §1 and its evidence), the release's policer, after-a-quiet and random-loss cells, the relay's harness and seeds.
2. Write `docs/transport/evidence/cubic-queue-cap.md`: the decision and each outcome's consequence; arms (`cubic-restart`, cap g=2, cap g=3); cells; seeded interleaving; metrics and the drain-round log (W1: on the Wi-Fi arm, and one cell with delay noise held over a round); each of §5's predictions 1–5 with its number, what refutes it, what it leads to; fixtures, the host's saturation check, limits; what BUILD must expose.
3. Check: every prediction traces to the page's §5 or the brief; nothing timed, nothing built; line doc and design.md's one line; merged-tree line-doc size.
4. Push to `claude/cubic-queue-cap` (from `claude/cubic-on-a-deep-queue` at `a5ae4a590`), draft PR into `claude/release-gather-13` (the branch the review names), stacked on PR 1019.

## Resume

2026-12-27 01:39 UTC: protocol pushed at 6e77c52df on claude/cubic-queue-cap (docs/transport/evidence/cubic-queue-cap.md, design.md's line). Next: append the harness parts to CUBIC-QUEUE-CAP-BUILD's brief, line doc, draft PR into claude/release-gather-13, merged-tree size check, done.
2026-12-27 01:34 UTC: claimed. Next: the brief.

## Result

Done: the protocol `docs/transport/evidence/cubic-queue-cap.md`, pushed at `6e77c52df` on `claude/cubic-queue-cap` (from PR 1019's `a5ae4a590`) before any build; line doc `20db7002a`; draft PR 1045 into `claude/release-gather-13`, stacked on PR 1019.
Decision table first: the cap to the owner (g = 2, else g = 3), a gain or the candidate retired (P2, P3), the rule reworked or §0's cause wrong (P1), a cost to weigh (P4, P5).
Arms C (`cubic-restart`), B (`bbr`, viewer cells only), Q2, Q3. Viewer cells, 8 rounds: R1D, R2D, a Wi-Fi stand-in, R1I, R2I, K01, K1, P50, P30, K0. Long cells, 6 rounds, a 30 s native fill: the neighbour cell at 20 and 500 packets, cellular and Wi-Fi over a whole fill, each with a delay noise held two rounds (W1), a ×3 base round-trip step, a ×10 rate step.
The harness pieces it needs, none existing (arms, a drain-round log, the relay's `delay` datagram and held jitter, a long-cell driver, a trace), appended to CUBIC-QUEUE-CAP-BUILD's brief.
Derived, named: after a ×3 step the round trip sits at the alarm's edge; the 2 s clock still lets go in ≈ 2.25 s, inside P3's 2.5 s by one round.
Minor for the gathering row (m9): the page's §5 calls K1's reference `bbr-bound`; K1 ran `bbr`.
Limits: rates at 30 Mbit/s or under (host ~41 Mbit/s); a userspace relay, uniform noise, quinn's Cubic as neighbour; no phone.
Checks: merged onto `claude/release-gather-13` in a scratch tree: line docs within 12 288 B, comment budget ok; gate not run otherwise (docs only); CI did not run.
For the owner: this is the test for the fix that keeps the mobile network's queue short, written before anything is built. It passes only if a jump gets about as fast as with BBR, the download is no slower, and the fix gives way quickly when another download shares the line or the delay jumps; if it starves there, it is dropped and today's controller stays.
