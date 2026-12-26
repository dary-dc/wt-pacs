state: done
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:38 UTC
by: qn7anjgm
outputs: claude/links-and-needs f8fd30ad0, PR 950

## Plan
Decided by the brief: theory and sources only, nothing timed; one page `docs/transport/links-and-needs.md` on `claude/links-and-needs` (from `claude/controllers-by-spec`), extending `controllers.md` §The links, `link-conditions.md`, `transport-conclusions.md` and correcting them in place, not repeating them.
1. Read the three pages and the transport design's Rules for what is already sourced and pinned.
2. Fetch the primary sources (standards, measurement papers, OS/vendor docs) that fill (1)'s cells per link: rate and its change, RTT and jitter, loss split, queue depth and owner, prevalence; pin each by SHA-256; "not known" where nothing was read.
3. (2) the needs as quantities a controller is judged by, from the product's own fixtures (frame sizes, ranks, idle share).
4. (3) a threat matrix (link behaviour x need), what a controller must do, each of the six by its specification; Cubic on wireless apart; the least property set; the two or three facts only a measurement gives.
5. Plain prose for the owner. Line doc `docs/lines/transport.md`; draft PR into `claude/controllers-by-spec`; gate run and line-doc size step on a scratch merge.
Checked by: every figure carries (S)/(D)/(M)/theory, source, year, limits; a derived figure reproducible from the page's inputs.

## Resume

2026-12-26 01:36 UTC: Page pushed: claude/links-and-needs e706ed1a5 docs/transport/links-and-needs.md; next: extend link-conditions.md rows (5G handover, LTE idle timers, policer), pointers in controllers.md and design.md T1, line doc, gate, draft PR into claude/controllers-by-spec
2026-12-26 01:33 UTC: Sources fetched and pinned in the session (Hassan 2022, Huang thesis 2013, Flach 2016, Mishra 2003, WireGuard, RFC 7661/8290/9000, plus controllers.md's pins re-matched); next: write docs/transport/links-and-needs.md on claude/links-and-needs (from claude/controllers-by-spec 4810db5c8), push, extend link-conditions.md rows
2026-12-26 01:28 UTC: claimed. Next: the brief.

## Result

done 2026-12-26: `docs/transport/links-and-needs.md` on `claude/links-and-needs` f8fd30ad0, draft PR 950 into `claude/controllers-by-spec`. Theory and sources, nothing timed; new sources pinned in its §Read, `controllers.md`'s pins re-fetched and matching.
(1) The links per endpoint: home and hospital Wi-Fi (hospital: no measurement; roaming only from a 2003 study), LTE/5G (handover 76 ms LTE, 167 NSA, 110 SA, one every 0.4–0.9 km; 5G to 4G ~8.8x fall; LTE idle after ~11.5 s, ~260 ms promotion, 2012 data), wired, VPN (1.056x bytes, packet size), a policer (20–28 % loss on policed flows), the server's shared uplink; "not known" where nothing was read.
(2) Seven needs, each a quantity. (3) Threat table, the six controllers by specification, CUBIC on wireless apart (fair on steady Wi-Fi and behind a short queue; poor behind a cellular buffer, a loss tail, a fall); new theory: a 167 ms handover with lost packets falls inside QUIC's 156–309 ms persistent-congestion period at an awake cellular RTT.
Least set: five properties (queue bounded by own estimate; loss response no larger than the loss, with a bound; pacing at the path's rate; a fall found without loss in bounded time; a rate kept through a quiet read). No controller of the six has all five. Measurement owed: the loss mix; how often and how far the rate falls; a real radio's delay noise when app-limited.
Extended in place: three `link-conditions.md` rows; pointers in `controllers.md` and `design.md` T1; line doc trimmed to 12 278 B. Nothing found wrong to correct.
No fix row: every finding is theory and feeds CONTROLLER-DECISION; the radio's wake is already `transport-conclusions.md` §3 *The idle radio*.
Gate: product part stops at its WASM prerequisite in this container (wasm-pack absent); docs steps run alone pass but the link check's 3 unresolved, also on the base 4810db5c8. CI did not run.
