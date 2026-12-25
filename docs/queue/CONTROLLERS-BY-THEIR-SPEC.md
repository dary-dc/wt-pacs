state: started
started: 2026-12-25 22:09 UTC
heartbeat: 2026-12-25 22:20 UTC
by: GiTzUupC
outputs: claude/controllers-by-spec c3a96e943

## Plan
Decided here: each controller's behaviour from its specification alone, against wireless links and our traffic; no choice (CONTROLLER-DECISION makes it).
1. Fetch the specs verbatim with revision: RFC 9002 §7/App. B, RFC 9438, RFC 9406, draft-cardwell-iccrg-bbr-congestion-control-00 and the BBR paper (ACM Queue 2016), draft-ietf-ccwg-bbr newest, Copa (NSDI'18), L4S RFC 9330/9331/9332 and draft Prague.
2. Read what is on file (transport-conclusions §1, sent-bytes, congestion-controller, quic-compared §3, link-conditions, tcp-controllers, bbr-cost wherever it lives) and extend, not redo.
3. One frame per controller: signal, state/equations, settled rate and queue vs p and RTT (derived), one loss / burst / RTT jitter / fall / rise, ramp from start and after idle, share vs CUBIC, authors' own limits.
4. Links: standards and measurement papers on Wi-Fi/LTE/5G loss, delay, rate below IP; test the owner's assumption about BBRv3.
5. Our traffic: opening fill, stepped scroll, overtaking jump, quiet read, two sessions; cost per controller in time, bytes, queue; say where theory cannot order.
6. Write docs/transport/controllers.md §The specifications on claude/controllers-by-spec from claude/release-v0, line doc, gate, draft PR into claude/release-v0.
Checked by: every quote with source and revision; every number labelled theory/derived/measured; the review row redoes the derivations.
## Resume

2026-12-25 22:20 UTC: Page and script pushed on claude/controllers-by-spec c3a96e943; next: gate (line-doc size on merged scratch tree), draft PR into claude/release-v0, done
2026-12-25 22:14 UTC: Sources fetched and read (RFC 9002/9438/9406/9330-9332/3819, BBR draft-00 and ccwg-07, Copa, Prague-04, Sprout, Anomaly, TS 23.501 v18.8.0); next: branch claude/controllers-by-spec from claude/release-v0, derive script and docs/transport/controllers.md
2026-12-25 22:09 UTC: claimed. Next: the brief.

## Result
