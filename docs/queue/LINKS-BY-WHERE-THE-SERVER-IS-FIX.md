state: done
started: 2026-12-31 21:23 UTC
heartbeat: 2026-12-31 21:58 UTC
by: hBYQgaPs
outputs: claude/link-data-audit d19da30fd2 (92bd02612 script, 0124990164 doc), PR 1106; ledger page corrected in place

## Resume

2026-12-31 21:49 UTC: CI on d19da30fd2: lab, parts, deploy green; product gate running; then ledger.py done with scratchpad result
2026-12-31 21:31 UTC: local gate stops at prerequisites (no WASM build in this container; named, not worked around); waiting on CI for d19da30fd2, then ledger.py done
2026-12-31 21:30 UTC: all edits pushed (link-data-audit d19da30fd2, ledger page); reruns byte-identical; gate --quick running into docs/queue/LINKS-BY-WHERE-THE-SERVER-IS-FIX/gate.log; next: commit log, ledger.py done
2026-12-31 21:29 UTC: script 92bd02612, doc 0124990164 on claude/link-data-audit; ledger page corrected; next: line doc, gate --quick on claude/link-data-audit, PR 1106 body, done
2026-12-31 21:27 UTC: B1 script done: by_place.py p90 paths + reruns pushed to claude/link-data-audit 92bd026123; next: doc section §By where the server is + design line, then the ledger page
2026-12-31 21:23 UTC: claimed 21:23; plan is the brief's; next: by_place.py p90 paths on claude/link-data-audit (worktree /tmp/wt-lda), rerun outputs, then page + doc section
2026-12-31 21:23 UTC: claimed. Next: the brief.

## Result

Done 12-31. B1 and m1–m4 of the review's findings fixed in place; the choice (6 MiB), the rules compared and §6's links unchanged.
B1: `by_place.py` prints each South American place's pair p90 path (from `out-atlas.txt`; PY from its probes) beside the median; `out-by-place.txt`, `out-options.txt` rerun and committed, a second rerun byte-identical; the p90 cells equal the review's `sensitivity-out.txt` (UY cellular to Santiago 0.818, BR 0.809, UY to São Paulo 0.948). The page (§4 table rows, §5 rule 1, verdict, proposed LIST-DESIGN §W line, plain words), `docs/transport/link-conditions.md` §By where the server is and the `design.md` line now say: 6 MiB fills ≥ 89 % of tile means at the median path, ≥ 81 % at the p90 (80.9 % unrounded), ≥ 95 % for a server in São Paulo at either (94.8 % unrounded); 4 MiB 71 % · 38 %. No source placed a provider's Santiago region at an anchor group, so the p90 stands.
m1 Brazil's 245 Mbit/s and its 200 Mbit/s cap to Frankfurt stated; m2 the Cubic wait an upper bound, capped figures beside it; m3 BR–São Paulo 2 ms is a reader in São Paulo; m4 f140 4.7 MiB, uplink queue 1.27 · 0.72 · 0.32 s by (W − R·m) ÷ R.
Fixtures: Ookla tiles 2026 Q3 (pinned, hashes match), Natural Earth borders, one day of RIPE Atlas mesh (2026-12-30); public data only, nothing run on our machines.
Seen, outside the brief, for the fix's review: several medians in `by_place.py`'s PATH_MS differ from `out-atlas.txt` (AR–São Paulo 38 vs 40.2, BO–Montevideo 63 vs 65.6; larger for CO and EC, outside Mercosur) — not changed.
Gate: the local `gate.sh --quick` stops at its prerequisites (no WASM build in this container); CI on `d19da30fd2` all green (gate product, gate lab, parts, deploy, gate-passed); the local log is `docs/queue/LINKS-BY-WHERE-THE-SERVER-IS-FIX/gate.log`.
For the owner, in plain words: the earlier page said a 6 MiB window serves at least 89 % of readers for a server anywhere in South America, but that used the typical distance only. The distance to Santiago varies a lot, and we cannot tell which datacenter a cloud region there sits closest to, so at the slow end of the measured distances the figure is at least 81 %. For a server in São Paulo, where all four big providers have a region, it is about 95 % either way. 6 MiB stays the proposal; only its stated margin changed.
