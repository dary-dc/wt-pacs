state: done
started: 2026-12-31 21:10 UTC
heartbeat: 2026-12-31 21:16 UTC
by: rGrsMiMd
outputs: docs/queue/LINKS-BY-WHERE-THE-SERVER-IS-REVIEW/findings.md on the ledger; fix rows appended; reviewed claude/link-data-audit 999c6df38, PR 1106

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

Done 2026-12-31, blind review, reading and recomputation only: `docs/queue/LINKS-BY-WHERE-THE-SERVER-IS-REVIEW/findings.md` (with `sensitivity.py` and its output) on the ledger; nothing merged, no branch written.
Holds: the pins match (tiles, borders, M-Lab, the paper); `by_place.py` and `--options` rerun byte-identical; the Atlas medians recompute from the pair rows; every §4/§5 cell and the arithmetic check; the providers' pages carry each quoted region; CI green on `999c6df38` (PR 1106).
B1: the verdict's "6 MiB fills ≥ 89 % for a server anywhere in South America" holds at the median path only. Uruguay→Santiago is bimodal by target anchor (34–36 against 55–79 ms); at the pair p90, 6 MiB fills 82 % (UY phones) and 81 % (BR phones) of tile-weighted tests (M, derived); a São Paulo server stays ≥ 95 % either way. 6 MiB over 4 MiB does not move.
Minors: m1 Brazil's cellular median (245) is above 6 MiB's 230 Mbit/s floor; m2 the Cubic wait is uncapped by the queue (AR 964 → 490 ms at 6 MiB); m3 BR→São Paulo 2 ms is a reader in São Paulo; m4 f140's 4.8 MiB is 4.7.
Fix rows appended: LINKS-BY-WHERE-THE-SERVER-IS-FIX and its review (page, doc section and proposed spec line corrected in place; the decision stays). §6's links are untouched.
Limits: Ookla tile means, one day of datacenter-to-datacenter Atlas pings; no phone, no loss; the per-test check is single-test tiles only.
Owner: nothing to decide yet; after the fix, the spec line will say ≥ 89 % at the median path and ≥ 81 % at the p90.
