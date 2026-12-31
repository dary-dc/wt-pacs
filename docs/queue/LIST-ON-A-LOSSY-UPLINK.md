state: done
started: 2026-12-31 02:08 UTC
heartbeat: 2026-12-31 02:27 UTC
by: 1Jya6J5o
outputs: claude/work-ledger 484907bbbc, docs/queue/LIST-ON-A-LOSSY-UPLINK/; no PR

## Resume

2026-12-31 02:26 UTC: page.md pushed (as built; stream per list by ID kept); next: re-check the brief, line doc, done
2026-12-31 02:20 UTC: held.py pushed; running it over fixed-tip rows (b2dc42c546) into scratch; next: page.md §1 recovery, §2 chances, §3 ways, plain prose
2026-12-31 02:11 UTC: read: brief, spec §3, OVERLOAD §3-4, ADR, quinn-proto 0.11.19 and quiche main 55ace91a9 loss constants; next: per-gesture chances from fixed-tip rows on claude/list-losses-traced b2dc42c546, then page.md in docs/queue/LIST-ON-A-LOSSY-UPLINK/
2026-12-31 02:08 UTC: claimed. Next: the brief.

## Result

As built. `docs/queue/LIST-ON-A-LOSSY-UPLINK/page.md`, theory and reading, no run, at `claude/ordered-list` `2b7c5af0da`. Sources: RFC 9000/9002/9221, the WebTransport CR of 30 July 2026, quiche `main` `55ace91a9`, Chromium `web_transport.idl` `d2c5c62b4e`, quinn-proto 0.11.19, wtransport 0.7.2, all quoted.
A lost list holds the later lists on the one ordered control stream. While frames flow, the hold is about one srtt, the network queue included: Chromium's packet threshold fires on its own ACK-only packets. When nothing flows, it is a PTO (105 / 325 / 77 ms at the opening). Today's asks wait the same way.
`held.py` replays the kept rows' send times (`fixed-tip-*` on `claude/list-losses-traced` `b2dc42c546`; dbts_b1 and SMALL; r40 / r150 / c725 under cubic-restart). At 1 % loss, a flick's last list is held 7.9 / 12.1 / 18.2 % of the time, for 63 / 111 / 547 ms. Other gestures: about p, as today's asks. Today's asks are worse on SMALL (3.4–5.6 %) and on JUMPS on c725 (4.0 %).
With whole 2 MB frames, a hold reaches the picture only if a new frame begins during it: 0.6 / 1.6 % of flicks at r40 / r150, one frame (0.84 s) each. With small frames, the hold is felt whole.
The other carriers: a stream per list, ordered by its QUIC stream ID (found here, no field), leaves only the newest list's own loss, about 1 %. It costs about 50 lines (estimate), a second carrier beside the WebSocket, and an accept loop per session. A datagram has no resend and no acknowledgement in the API: a lost one is unbounded until the next gesture. Resetting the old stream gains nothing over a stream per list. A repeat on the same stream gains nothing (ordered delivery).
`generation` was removed for cancelling committed frames; that reason does not hold for ordering lists, but no number is needed.
Corrected in passing, not edited (a done row's page): OVERLOAD §3's "9/8 of a round trip" is about 1 srtt while frames flow, and Chromium's time threshold is 5/4.
Why no fix row: the stream per list removes only the older lists' share, 5–13 ms a flick on average on the fixture, and no uplink loss has been measured.
Owner: keep as built and the spec §3 line proposed in §5, or build a stream per list ordered by its ID (the case for it: flicks over small frames, a long round trip, 1–3 % uplink loss).
