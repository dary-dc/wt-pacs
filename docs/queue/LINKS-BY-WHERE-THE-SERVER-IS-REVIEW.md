state: started
started: 2026-12-31 21:10 UTC
heartbeat: 2026-12-31 21:13 UTC
by: rGrsMiMd
outputs: (none yet)

## Plan

Blind review (§Reviews of `queue-measure-2026-12-22.md`) of LINKS-BY-WHERE-THE-SERVER-IS: `page.md` on the ledger,
`lab/link-conditions/` and §By where the server is on `claude/link-data-audit` at `999c6df38` (PR 1106). Reading and
recomputation only; nothing measured.
1. Pins: `SHA256SUMS` against the files fetched again where they can be (Ookla 2026 Q3 tiles, Natural Earth borders).
2. Rerun `by_place.py`, `atlas_rtt.py` on the committed pair rows, `out-options.txt`'s script; diff against the committed outputs.
3. Recompute by hand: W needed formula, §4 rate ceilings, memory, uplink queue, rule 3 figures; each §4/§5 cell quoted in the verdict against `out-*.txt`.
4. Sources: the provider pages and the quoted paper sentence checked verbatim where reachable.
5. Claims inside the fixtures (tile means, datacenter anchors, one day); the verdict's "≥ 89 %" over every cell it names; the six links' figures against §3.
6. Doc section and design.md line on the branch match the page; nothing outside the brief changed; gate/CI read.
Ends "holds" or fix rows (each with its review) appended to `docs/queue-list-2026-12-30.md`. Not merged.

## Resume

2026-12-31 21:13 UTC: 2026-12-31 21:20 UTC: plan pushed; sources fetched to scratch (tiles, borders, M-Lab, surrounded.pdf match SHA256SUMS; three older audit PDFs differ, not this row's); by_place.py and --options rerunning. Arithmetic of §4 and §5 recomputed: holds. Next: diff reruns, path sensitivity (anchor p90 vs median), tile-mean vs per-test, provider pages, findings
2026-12-31 21:10 UTC: claimed. Next: the brief.

## Result
