state: done
started: 2026-12-21 22:39 UTC
heartbeat: 2026-12-21 22:48 UTC
by: QaXEATm5
outputs: claude/product-lab-boundary e4c90544a, PR 598

## Resume

2026-12-21 22:46 UTC: both sweeps done (second by a subagent, other words); check_lab_absent.sh running; next: write §Product and lab in docs/paths-inventory.md and push
2026-12-21 22:42 UTC: sweep done for server crates, features, Containerfile, web set, ingest/demo-series, checks; second search by a subagent running; next: write §Product and lab, then compare with the second search
2026-12-21 22:39 UTC: branch claude/product-lab-boundary at f88d52c96 (release-v0 aa8e4958e + paths-inventory merged); next: sweep crossings, write §Product and lab in docs/paths-inventory.md
2026-12-21 22:39 UTC: claimed. Next: the brief.

## Result

Done. `docs/paths-inventory.md` has a new section, *Product and lab*, on `claude/product-lab-boundary` at e4c90544a (draft PR 598, into claude/release-v0, PR 595 merged in). Documents only.
It lists 16 crossings (B1–B16), each with: whether it reaches the shipped image (measured: check_lab_absent.sh OK, check_telemetry_absent.sh OK, and `strings` finds 3 lab-lever names in the default binary), what breaks, git evidence, and one proposal with its cost and the argument against.
A second search by a sub-agent, using mechanisms rather than the string "lab/", re-found every row. It alone found B5, B13, stale-port.mjs and the other twelve lab patches.
Proposals with a failure or risk behind them: move lab/server-telemetry to server/telemetry (B1, today's clash); cut cubic-classify (B2, rejected 10-14); move frame_cache.rs into server/src/media (B3, broke the dev build on 12-11); move noise-ingest to ingest/ (B4); cut the reply-repeated-initial quinn-proto patch, which is in the prod binary (B6); cut the gate step for closed-arm patches (B7); move stale-port.mjs into client/viewer (B11); move ingest_coded.py and size.Set into ingest/ (B12); move the deploy agent's runner out of lab/host (B13).
Measured: three lab tools are already broken by product changes no gate step saw (B15).
Not run: the full gate (documents only). check_links shows no new unresolved path. The clone is shallow (1 156 commits).
Owner decisions: which of B1–B4, B6, B7 and B11–B13 to take, and whether check_lab_absent.sh adds the three greps that would hold the rule.
In plain words: the product and the lab cross in sixteen places. Most are harmless or caught by the gate. A few are code the server compiles, or the deploy and the demo data rely on, that sits in lab/ and caused today's clash. Moving or cutting those takes a few files each.
