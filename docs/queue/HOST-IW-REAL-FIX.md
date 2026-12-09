# HOST-IW-REAL-FIX

state: done
started: 2026-12-09 12:46 UTC
heartbeat: 2026-12-09 12:51 UTC
by: im3wXxc9
outputs: claude/host-iw-real 72f9c2ca4 (m2: lab/net-client/jump.test.mjs, scripts/gate.sh), ffe6a56aa (B1, m1, n1, n2: docs/transport/design.md, docs/transport/evidence/host-iw-real.md, docs/lines/transport.md); claude/work-ledger: docs/queue/HOST-IW-REAL.md items 1 and 6 and plain words corrected. No PR (the brief names none), nothing merged, nothing run against the host.
## Resume
2026-12-09 12:46 UTC: claimed (HOST-IW-REAL-REVIEW done at 46f97d668, 12:21). Next: read the review, fix B1, m1, m2, n1, n2 on claude/host-iw-real.
2026-12-09 12:50 UTC: m2 done on claude/host-iw-real 72f9c2ca4 (jump.test.mjs, two mutants fail, in the gate's browser steps). Next: B1, m1, n1, n2 in the docs.
2026-12-09 12:51 UTC: done. Next: HOST-IW-REAL-FIX-REVIEW (a session that wrote none of HOST-IW-REAL, its review or this fix).

## Result

1. **B1 closed**: no line says the default moves. `docs/transport/design.md`'s Decided line restores the owner's 2026-10-13 call
   (12 000 B default, 38 400 B opt-in) with the real-path win beside it and a dated correction quoting the old text;
   `docs/lines/transport.md` T2, the evidence's Verdict (now with RFC 9002 §7.2 quoted verbatim, as `docs/lines/proposals.md`
   P4 quotes it) and HOST-IW-REAL's Result items 1 and 6 and plain words say the default is a trade-off for the owner's word
   (the relay's +11.8 % on a 250 KB ask behind a 10-packet queue, *measured*, untested on a real path) or waits for the queued
   case on the host with a 38 400 B arm. Old text kept in each correction line.
2. **m1**: the A/A at most 1.1 % is scoped to the first picture wherever it is summarised; D2's fill A/A +1.7 % [+1.0, +2.6] named.
3. **m2**: `lab/net-client/jump.test.mjs` serves a local page that throws "Opening handshake failed" and asserts jump.mjs exits 1
   with `error: "page error: Opening handshake failed"` within 30 s (0.5 s here). Mutated twice (the race removed; the reject
   not called): both hang until the test's 30 s kill and fail. Run in the gate's browser steps (skipped under --no-browser).
   The review's note that any uncaught page error ends a visit is left as built: a page that throws during a check is a failed
   check either way; said here, not changed.
4. **n1**: the evidence's Protocol states `fillMs` is from the fill's issue on the view worker's clock, `firstShownMs` from navigation.
5. **n2**: the Scope says `dbts_b1-q8-g8` is one run in centralus, `usb_cine` two in us-west-2.
6. Fixtures: none new; nothing re-run against the host (no HOST-LOCK taken). Checks run: the new test, `check_links.py`,
   `check_personal_paths.sh`, `comment_budget.sh`; the whole gate not run (docs and one lab test changed).

**For the owner, in plain words**: the test of a bigger first burst (38 400 bytes instead of 12 000) still stands: on the lab
host's real path it showed the first picture 8-10 % sooner and loading 7-11 % sooner. What changed is the conclusion's
reach. The documents now say the default stays 12 000 bytes, as you decided in October, because the one case where the
bigger burst was measured slower (about 12 % on a request squeezing through a small network buffer) was not part of
today's test, and the internet standard recommends the smaller start. The choice is yours: move it knowing that trade, or
let the queued-request test on the host run a 38 400-byte arm first. I also added the missing test for the test driver's
fix (it now stops at once when the page fails, instead of waiting three minutes).
