state: started
started: 2026-12-20 19:09 UTC
heartbeat: 2026-12-20 19:13 UTC
by: 7CvumxRP
outputs: (none yet)

## Plan

Decided by the brief: one evidence file, documents only, extending (not repeating) connection-migration.md, h3-fetch.md
§Outages, quic-compared.md §4.5/§8.5 and the phone's 2026-12-10 e-migration rows.
1. Read the four inputs and the code paths a reconnect touches (client transport, session/login, server session state).
2. (1) Survival question from code: list each state that dies with the connection, file:line; answer yes/no per item.
3. (a) Differences reconnect vs migration, each sourced (RFC 9000/9002/9308, WebTransport drafts, the code).
4. (b) Switch table: address changes? old path alive? both directions; measure/derive/discard with reason.
5. (c) Wait formulas per kept switch × {idle, reading pace, half frame, download} × five transports; bands from
   sourced or measured terms only, each term labelled.
6. (d) The phone rows split into switch/detection/dial/first frame; what they cannot show.
7. (e) Fewest decision-changing measurements, each with its refuting result.
Simplest shape: one file, tables plus formulas; no new code. Checked by: every number labelled measured/derived/
source/theory, quotes verbatim with fetch date; no measured claim without rows; no transport recommendation.

## Resume

2026-12-20 19:13 UTC: 19:40 UTC: inputs read, phone rows split (/tmp script, rebuilt in the evidence file's appendix), sources fetched (RFC 9000/9002/9308, Chromium 159 quic_context.h, features.cc, dedicated_web_transport_http3_client.cc, Android NetworkCallback, WICG netinfo). Next: write docs/transport/evidence/network-change.md on claude/network-change-theory (from claude/migration-official 265ba3a7b), push, draft PR.
2026-12-20 19:09 UTC: claimed. Next: the brief.

## Result
