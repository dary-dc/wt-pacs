state: done
started: 2026-12-20 19:09 UTC
heartbeat: 2026-12-20 19:18 UTC
by: 7CvumxRP
outputs: claude/network-change-theory, b09888154, PR 576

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

Done 2026-12-20: `docs/transport/evidence/network-change.md` on `claude/network-change-theory` b09888154, draft PR 576 into `claude/migration-official`. Documents only; nothing run.
(1) From the code: nothing in the client or server needs the same connection to survive. A reconnect loses time and a half-received frame's bytes (`request_frame` has no offset). It gains a re-check of the series digest and following a restarted server. No login exists today.
(a) 15 differences, each sourced. (b) 9 switches: Wi-Fi lost, Wi-Fi back and Wi-Fi fading are marked measure; carrier NAT, device address, IPv4/6 and VPN are derive; AP-to-AP and cell-to-cell are discard. (c) Formulas and bands for 5 transports × 4 reader states.
(d) Phone rows: switch to re-dialled session 1.77–2.90 s off Wi-Fi and 6.35–6.64 s back (measured). The dial is 0.10–0.28 s (theory). The rest (1.5–2.8 s) is the phone's switch plus detection, which the rows cannot split. The rows' −721 ms clock offset is mostly the check's own delay.
New, from code: the viewer fetches its transport file before every re-dial, adding R–3R that the lab page never measured.
(e) Five measurements, each with the result that refutes it. Quotes were re-checked against the text fetched 2026-12-20. Gate: the link check passes; the full gate stops at a missing WASM build in the container.
In plain words: most of the 1.6–2.7 s wait on your phone is the phone switching networks and the browser noticing, and a "moved" connection would wait for that too. A move would save about a round trip plus a half-downloaded frame. Two cheaper changes look worth more: skip the settings-file fetch before a reconnect, and connect over Wi-Fi before letting go of mobile when Wi-Fi returns.
Owner: choose which of §6's measurements to queue. The first one (splitting the phone's switch, the browser's noticing and the dial) decides the others.
