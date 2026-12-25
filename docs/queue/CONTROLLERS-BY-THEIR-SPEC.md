state: done
started: 2026-12-25 22:09 UTC
heartbeat: 2026-12-25 22:26 UTC
by: GiTzUupC
outputs: claude/controllers-by-spec, 4810db5c8, PR 941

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

done 2026-12-25: theory, `docs/transport/controllers.md` with `controllers.py` (derived numbers, check() reproduces RFC 9438 Tables 1–2, six mutations killed) on `claude/controllers-by-spec` 4810db5c8, draft PR 941 into `claude/release-v0`; nothing measured, no product change.
Sources fetched and pinned: RFC 9002, 9438, 9406, 9330–9332, 3819; BBR draft-00 and draft-ietf-ccwg-bbr-07 (newest; -08 absent); Copa NSDI'18; Prague-04; Sprout; Ending the Anomaly; TS 23.501 V18.8.0. Not read: the BBR ACM Queue paper (403), Jiang IMC'12, Huang LTE.
Fixtures: link-conditions.md's cellular p50/p10 and Wi-Fi p50 links, constant rate, iid loss, the 6 MiB credit; dbts_b1's 34.3 MB fill and 2.1 MB frame.
Links: radio ARQ below IP (TS 23.501: PER 10⁻⁶ for 5QI 8/9); random loss at IP is rare (≤0.1 % mostly), a changing rate behind a deep, reader-owned queue is the common case.
Derived: at our RTTs CUBIC is NewReno (Reno-friendly region); with nothing lost it stands 463 ms at the cellular median, a 2.1 MB jump 652 ms against 189 with no queue; at 0.1 % random loss the fill is 15.9 s against 2.7 for BBR/Copa.
Owner's assumption on BBRv3: holds on random loss and against CUBIC on the queue; not shown best on a fall of the rate under a deep buffer, where its loss bound never fires and its filter holds the old rate 2–6 s (theory).
Theory cannot order BBRv1 vs BBRv3 vs Copa on a phone: that is the loss/fall/buffer mix, a measurement.
Gate: not runnable here (wasm-pack missing, not installed); comment budget, line-doc size, personal paths ok by hand; check_links' 3 unresolved are pre-existing, outside this PR. CI not run.
For the owner: loss-based controllers slow down on every lost packet and fill the tower's queue when none is lost, so a jump waits ~0.65 s at a typical cellular link instead of ~0.19; model-based ones (BBR, Copa) send at the measured rate and keep the queue short, but are slow to notice when the phone's link slows. On phones, the radio hides most loss, so the queue and the slow-down matter more than loss; which model-based one is best is for a measurement to say.
