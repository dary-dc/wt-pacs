# SWITCH-CLIENT-SLOW-LINK-DROPS-REVIEW (blind, 2026-12-24)

Reviewed: `claude/native-shared-switch-parts` at `f35462251` (PR 788) against `49d5e43e4`. Blind: this session wrote none of it.

## Nothing else changed
`git diff --stat 49d5e43e4 f35462251`: `lab/switch-client/src/run.rs` (the test relay inside `mod tests`, +20 −8),
`docs/native/evidence/shared-switch-parts.md` (§7 corrected in place, §7.2 added), `docs/lines/native.md` (two lines).
No product file. CI gate run 51555370133 on `f35462251` (`claude/release-native-shared-switch-parts`): success (read here).

## The dropping socket (*measured*, this review's own poller, `alone.py`)
`/proc/net/udp` read every ms while the test binary ran filtered to `a_frame_slower_than_the_silence_is_no_change`; each
new socket's last `drops`, split connected (the relay's socket to the server is the test's only connected UDP socket) from unconnected.
Before: 31–96 a run, all on the connected socket, 0 on the unconnected ones. After: 0 and 0. Agrees with §7.2.

## Counts rerun, interleaved (*measured*)
Seed 20261225 (not the author's), before `49d5e43e4` (the relay as it was: the fix mutated back) and after `f35462251`,
test binaries run directly (no cargo between arms), one cloud container: 4 CPUs, debug build, loopback, `rmem_default` 212 992, `rmem_max` 4 194 304.

| | before | after |
| --- | --- | --- |
| test alone, 15 runs: relay socket drops a run | 31–96, 15 of 15 | 0, 15 of 15 |
| test alone: failed | 0 of 15 | 0 of 15 |
| whole suite, 20 runs: any test failed | 0 of 20 | 0 of 20 |
| whole suite: kernel UDP `RcvbufErrors` a run (min, median, max) | 124 718, 201 093, 240 695 | 46 417, 57 433, 93 039 |

The author's rows (`docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS/*.tsv`) recomputed: 85–95 / 0 alone, 0/10 failed each;
suite 0/18 / 1/18 failed, 148 159–225 220 / 41 288–87 000: as §7.2 states. The after arm's 1 of 18 is not reproduced
here (0 of 20); together 1 of 38, within §7.2's "flake, cause not located". Limits: one container, debug, loopback; no phone.

## Simpler form looked for
A larger `SO_RCVBUF` on the relay's socket (libc is already a dependency) would be about as short, but is clamped by
the host's `rmem_max` (Linux default 212 992, the default buffer already) unless forced with a privilege; the thread
needs neither. The thread is the host-independent form. No change asked.

## Minors (none blocks)
* m1: the reader thread never ends: after its test it stays blocked in `recv` (no datagram comes); one parked thread per
  relay in the test process. Harmless in a test binary; a read timeout would end it if the suite ever grows.
* m2: the relay's doc comment is four lines (inside `mod tests`, so outside the comment budget).

Raw rows: `alone.tsv`, `suite.tsv` here (ledger `6b2acb6fe`, `8c5b4a029`); scripts `alone.py`, `runs.py`.

Ready to merge: `claude/native-shared-switch-parts`, `f35462251`.
