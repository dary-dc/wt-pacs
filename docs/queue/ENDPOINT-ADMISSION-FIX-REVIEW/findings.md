## Review of the fix (ENDPOINT-ADMISSION-FIX-REVIEW, 2026-12-06)

Read blind by a session that wrote neither the row nor its fix: `claude/endpoint-admission` `680dd09d0..6e888d1be`
(7 commits, 9 files: `admission.rs`, `server.rs`, `docs/WIRE.md`, `docs/transport/design.md`,
`docs/transport/evidence/admission.md`, `docs/lines/release.md`, `lab/admission/`). **No blocker.**

**B1 closed.** *Measured* (loopback, debug build, the branch's harness; the review's probe widened to eight silent
Initials, each from its own relay on 127.0.0.10-17, against four places; not committed): the first two silent dials got
the server's 1200-byte handshake flight and held a place each; the other six got a 108-byte Retry (first byte `0xf0`,
a long-header Retry) and held none; then two honest dials opened at t = 0.01 s and the third was refused with
`CONNECTION_REFUSED`, the bound being full. Initials from unproved addresses held exactly half the places, as `docs/WIRE.md`
says. The same probe with the retry disabled (`if false && ...`): all three honest dials refused.
**The new test fails without the fix**: with the retry disabled, `silent_initials_do_not_lock_out_an_honest_dial` fails
with `CONNECTION_REFUSED`; a second mutant of this review's (the in-all half dropped from `crowded`) fails it and
`half_of_either_bound_taken_is_crowded`. Both killed.

**M1 to M3 answered.** M1: a refusal can now only reach a dial whose address is validated (a refusal needs a full
bound, which is past half, where an unvalidated dial is retried first), so `info` costs its sender a round trip a line;
checked in the code, holds. M2: WIRE.md §What no in-all bound prevents, /56 = 256 /64s, 16 x 64 = 1024 (*derived*, right).
M3: WIRE.md now says a place is held from the first packet to the handshake's end.

**The unloaded open is a tie with its A/A.** `cell.tsv` recomputed (20 quadruples, release builds, loopback, 19-byte
frame, one session at a time): open medians parent 2.2, tip 2.1, crowded 2.4, parent again 2.1 ms; paired median
differences 0.0, 0.2, 0.0 ms; slower than the parent in 4, 17 and 6 of 20. As written. The host was not saturated.

**Nothing else changed**: the product diff is `Admission::crowded`, the retry branch before `admit`, and the refusal's
log line. `the_half_rtt_flight_...` raising its per-address bound is a test artefact, as the fix says (40 relayed dials
from one address cross half of 64). Comment budget ok.

**Minors (not blockers).** m1: `pr-body.md` names `2e119a6b4` as the logging commit; it is `5ae33fda7` (`2e119a6b4` is
`cell.sh`); corrected in the PR's body. m2: `docs/lines/release.md`'s entry said a draft PR existed while none did; this
review opened it, so the line is now true. m3: a crowded server costs every new dial without a token one round trip,
honest ones too, from half the bound (512 in all, 32 from one address): a large clinic behind one NAT pays it past 32
sessions (*theory*, not measured on a link); fine for guesses, named for the thousand-stalled-sessions run.
