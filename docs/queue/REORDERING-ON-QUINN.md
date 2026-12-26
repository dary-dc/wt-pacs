state: done
started: 2026-12-26 03:46 UTC
heartbeat: 2026-12-26 04:55 UTC
by: XDbRG1ir
outputs: claude/reordering-on-quinn 140a087d9, PR 960

## Plan

Decided by the brief: theory and sources first; a relay run only if they leave it open or common; nothing changed in the product.
1. Read what is here: transport-conclusions §3 (8.22x reordering / 1.01x ordered; thresholds 3/6/12/48 leave 4.2x), rig-limits §3, the quinn-stack page's B1.
2. Sources, quoted verbatim: 3GPP PDCP/RLC in-order delivery (LTE 36.323, NR 38.323/38.322), 802.11 block-ack reorder buffer, handover and dual connectivity; measurement papers on reordering seen above the radio.
3. RFC 9002 s6.1 thresholds, RFC 9438 s4.9 undo, RFC 8985 RACK's adaptive window; quinn 0.11 TransportConfig setters read from the locked crate; quic-go, quiche, msquic, Chromium, Linux TCP from their source.
4. Options simplest first: leave it (if sources say a leg delivers in order and a change is rare); raise a threshold (cost: true loss found later, derived from RFC 9002 formulas); carry the undo (lines and upgrade cost).
5. Run the relay only if step 2 leaves the rate open or common; then pre-register the protocol page and push it before the first counted run.
Checked by: every quote re-read at source, theory/derived/measured labelled, the decision line on the page's top.

## Resume

2026-12-26 04:38 UTC: 04:38 UTC: CI gate (product) was red on the settings guard (two new lab flags unowned); fixed at 140a087d9 (owned by LAB-FLAGS-OWNED). Local gate cannot run: wasm-pack absent (prerequisites). Next: read CI on 140a087d9, then done.
2026-12-26 04:29 UTC: 04:29 UTC: run done (168/168), results+verdict pushed b839efbe7, PR 960. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/REORDERING-ON-QUINN/gate.log), merged-tree line-doc check, done.
2026-12-26 04:10 UTC: 04:10 UTC: counted run 3/7 rounds, no failure; draft PR 960 open into claude/release-v0. Next: results into page §7-§9, gate, line doc, done.
2026-12-26 03:56 UTC: 04:35 UTC: page with sources+protocol pushed at 61407b5fc (pre-registration), lab levers at acc1f4514 on claude/reordering-on-quinn. Counted run started: lab/scripts/radio_link_cells.sh thresholds 7 -> docs/transport/evidence/reordering-on-quinn/2026-12-26/{rows.tsv,summary.raw}. If stalled: rerun that command (a rerun is a new dated section), then fill page §7-§9, draft PR into claude/release-v0, gate, line doc, done.
2026-12-26 03:49 UTC: 04:00 UTC: sources read (RFC 9002/9438/8985, quinn-proto 0.11.19, quic-go v0.67.0, quiche 0.30.2, Google quiche 211fce41, noq-proto 1.7.0, 3GPP 38.322/38.323/36.322/36.323 via ETSI). Next: measurement papers, Wi-Fi reorder buffer, write docs/transport/evidence/reordering-on-quinn.md on claude/reordering-on-quinn (not yet pushed).
2026-12-26 03:46 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26. `docs/transport/evidence/reordering-on-quinn.md` on `claude/reordering-on-quinn` 140a087d9, draft PR 960 into `claude/release-v0`; CI green on 140a087d9 (gate product, native, lab, deploy); the local gate stops at its prerequisites (wasm-pack absent in the container), server tests run here with and without `lab-levers`.
Sources (quoted): LTE's RLC and NR's PDCP hand packets up in order by default (TS 36.322/36.323, 38.322/38.323); NR's out-of-order delivery and dual connectivity are operator options; Wi-Fi's reorder buffer releases in order (mac80211). Field data split: 2014 Finnish 4G showed reordering on most connections for one operator; Google's 2018 QUIC traffic saw none on most. Six stacks compared: quic-go, both quiches adapt their thresholds after a false loss; quinn 0.11 neither adapts nor undoes.
Measured (lab relay, 80 ms, 20 Mbit/s, 1 500-packet queue, per-packet jitter, 40 x 64 KB, 7 interleaved rounds, pre-registered at 61407b5fc): BBR, the release's default, 1.01x at ±2 ms; at ±10 ms 2.67x the fill and 2.66 datagrams sent per one needed, halved by packet_threshold 12 (1.37x, 1.60); no cost on 1 % true loss (within 3 %). Cubic: threshold 12 leaves 4.2x at ±2 ms (one false slow-start exit); time threshold 5/4 is what helps at ±10 ms (35 s -> 14 s); 1 % true loss costs Cubic 7.16x by itself.
Verdict: leave it for the release, provisionally: no source shows readers' links reorder ±10 ms, and threshold 12 is ready if CONTROLLER-TESTS' recorded links do. Cubic needs the undo (restoring slow start), which belongs to the controller decision. Nothing to do across a network change: quinn already keeps old-path losses away from the new path. No fix row: the waste appears only under reordering no source finds common.
Also: two lab levers (`--packet-threshold`, `--time-threshold`, tested and mutated, owned by LAB-FLAGS-OWNED); radio_link_cells.sh's Cubic arms had been running BBR since the default changed, and now pass --congestion cubic.
For the owner: a packet that arrives late can look lost, and then the server slows down for nothing. Phone networks normally put packets back in order, so this should be rare. In the lab, heavy reordering slowed our default controller 2.7x; waiting for 12 later packets instead of 3 halved that and cost nothing elsewhere. Cubic is hurt by any early loss, and only an undo, which quinn lacks, would help it.
