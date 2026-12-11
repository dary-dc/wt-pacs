state: done
started: 2026-12-11 17:15 UTC
heartbeat: 2026-12-11 17:24 UTC
by: uoLK7Em3
outputs: claude/h3-outage 2dec46556 (docs/transport/evidence/h3-fetch.md §Outages and network changes; docs/lines/transport.md), from claude/small-xfer-cause c67f703cf; not merged, no PR; claude/work-ledger docs/queue/H3-OUTAGE/sources.txt (verbatim, sha256 prefixes)

## Resume

2026-12-11 17:24 UTC: done. Nothing to resume. Written, not run: nothing touched the host or a runner, HOST-LOCK never taken. Docs only, so
`scripts/gate.sh` was not run (no code, test or bundle changed). The DONE.log line pushed just before without its time (a shell
slip) is corrected in place in this push.
2026-12-11 17:21 UTC: sources read and saved in `docs/queue/H3-OUTAGE/sources.txt`. Claimed 2026-12-11 17:15 UTC.

## Result

1. **Theory, sourced** (Chromium 159.0.8154.59 and its quiche, nginx 1.29.8, nginx.org, WHATWG Fetch; quoted in
   `H3-OUTAGE/sources.txt`), in `claude/h3-outage:docs/transport/evidence/h3-fetch.md` §Outages and network changes.
2. **A cut, the network unchanged**: Chromium gets no signal. S's pooled connection is kept through a cut shorter than about
   15-30 s (quiche's 15 s PING and 5-timeout black hole, the 30 s idle timeout, nginx's 75 s keepalive lowered to 30) and
   resumes at nginx's next PTO after R (*derived*: 0-3.2 s after a 3 s cut). A longer cut kills it: with headers in, the body
   errors with a TypeError and Chromium does not retry; the page must ask for the rest. A page cannot force a new connection.
3. **A network change**: Chromium migrates pooled HTTP/3 by default on Android only, and only a connection with a request in
   flight (`migrate_idle_sessions = false`); an idle one is closed, ERR_NETWORK_CHANGED. nginx needs `quic_bpf` (off) to follow
   a move across workers; S runs two with `reuseport`, so about half the moves would be lost (*theory*).
4. **Rules fixed before any row**: cell O, W and S, 3/60/300 s, 3 cuts an arm a length, checks by intervention from the net
   log; the phone's migration and H1-H3 cells with S (one worker), outcomes moved/died/kept/fell back, a two-worker control
   block; predictions and verdicts written. Owed builds: `outage.py trigger=access`, `h3.mjs` cell O, the phone page's fetch arm.
5. **Fixtures and limits**: dbts_b1 (cell O), usb_cine (lossy-sourced, phone); host ceiling ~53 Mbit/s; runners force QUIC
   (no TCP fallback seen); one phone; Chrome 158 and Chromium 141 ran, 159 read; field trials not read; no Safari or Firefox.
6. For the owner: queue cell O with S (about 2 h of host after the queued host rows) and the phone cells for a local sitting.

**For the owner, in plain words**: a short drop should not even be noticed by an ordinary HTTP/3 download: it carries on once
the line is back, where ours reconnects after 3 s. A drop of a minute or more ends the ordinary connection within 15 to 30 s
and the page must ask again, as ours already does. On a phone changing network, Chrome can carry an ordinary HTTP/3 download
over to the new network while it is downloading, if the server follows (our nginx setup would lose about half); our session
never moves. Nothing has run: the two tests are written and say whether that difference is real on your phone.
