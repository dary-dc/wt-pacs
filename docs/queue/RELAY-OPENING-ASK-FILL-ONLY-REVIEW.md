state: done
started: 2026-12-23 16:16 UTC
heartbeat: 2026-12-23 16:21 UTC
by: kkcSoxw3
outputs: claude/relay-opening-ask-fill-only 239200041 ready to merge (PR 757); findings docs/queue/RELAY-OPENING-ASK-FILL-ONLY-REVIEW/findings.md

## Resume

2026-12-23 16:17 UTC: 16:30: relay test passes at 239200041; frame-arm mutant fails at frame:7; fmt, budget, links (3 old) clean. next: cd /tmp/rv && scripts/gate.sh --quick --brief --parts lab --log /tmp/wt-ledger/docs/queue/RELAY-OPENING-ASK-FILL-ONLY-REVIEW/gate.log, then findings + done
2026-12-23 16:16 UTC: claimed. Next: the brief.

## Result

Done. Blind review of PR 757 (`claude/relay-opening-ask-fill-only` `239200041`, onto `claude/release-wire-asks-trim` `c359e3427`, still the target's tip). No blocker.
Rerun: the relay's test passes. Mutant redone: the `frame` arm put back fails the test at the `frame:7` assertion. The server's parser and `docs/WIRE.md` read only `fill:A-B`, as the relay now does; no lab caller sends `?ask=frame:`.
Nothing outside the brief changed: the relay function, its test, the one evidence line, the line doc (12 287 bytes, under its cap). fmt, comment budget clean; links: the same 3 old misses in `docs/cloud-queue.md`.
Gate `--quick --brief --parts lab` OK in 191 s at the branch (= the merged tree); skipped the fetch's rate test (no pydicom, numpy, FFmpeg) and the netem test (no root); product and browser parts not run, no product code touched. Log and findings in `docs/queue/RELAY-OPENING-ASK-FILL-ONLY-REVIEW/`.
m1 (minor, wording only, for the gathering row): in `switch-designs.md` l. 79 the dated note splits "on since 2026-10-02" from its ", but today's re-dial..." clause.
The line doc is 1 byte under its cap on a branch this review does not own: this status file is the review's entry.
Fixtures: unit tests only; nothing measured; nothing on a phone or the lab host.
In plain words: the fix makes the lab's relay refuse the old one-frame opening ask exactly as the server does, and a test proves it. It is correct and can be merged.
ready to merge: claude/relay-opening-ask-fill-only, 239200041.
