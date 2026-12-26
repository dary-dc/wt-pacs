state: started
started: 2026-12-26 05:10 UTC
heartbeat: 2026-12-26 05:10 UTC
by: USYqsSDd
outputs: (none yet)

## Plan

Decided: one emulator harness for all three arms, `lab/native-gain/native_gain.py` (1f6ab321c, page, reconnect,
migrate; read and fill) given the change's kind; the page arm is `claude/release-v0` with `claude/page-dials-at-change`
(a115ef76b) merged at run time; the switch client is this branch's (the fix, 099f0482b).
1. Corrections first: every number from an Android run of `switch-client --mode reconnect` where a change could read as
   Wi-Fi appearing with the old path dead (the defect's precondition), by grep on the branches that hold them; corrected
   in place on this branch, listed with its corrected figure for files on other branches.
2. Kinds, simplest first, each one shell step on the emulator: Wi-Fi off (mobile up), Wi-Fi on, Wi-Fi silent (root
   iptables DROP on wlan0, no notice), both down 5 s, the port changed (a host UDP relay that takes a new source port:
   a stand-in for a NAT, labelled), each in a read (on demand) and a fill. A kind the emulator cannot make: theory.
3. One CI job per kind (matrix), 15 rounds, arms x cycles in a seeded order; the reader gives per kind and cycle the
   paired difference move - reconnect and page - reconnect, against the 0.1 s bar.
4. Protocol pushed in `docs/native/evidence/reconnect-after-a-loss.md` before the counted run; a 2-round dry run first.
Checked by: the harness's tests (each kind's step, the reader), a mutant each; the dry run's rows show each kind's change.

## Resume

2026-12-26 05:10 UTC: claimed. Next: the brief.

## Result
