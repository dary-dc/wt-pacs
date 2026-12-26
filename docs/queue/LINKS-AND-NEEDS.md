state: started
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:36 UTC
by: qn7anjgm
outputs: claude/links-and-needs e706ed1a5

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
