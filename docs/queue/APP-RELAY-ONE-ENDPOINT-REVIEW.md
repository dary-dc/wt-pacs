state: done
started: 2026-12-26 16:17 UTC
heartbeat: 2026-12-26 16:46 UTC
by: ZMTC2HNn
outputs: claude/work-ledger docs/queue/APP-RELAY-ONE-ENDPOINT-REVIEW/ (findings.md, gate.log); reviewed claude/app-relay-one-endpoint 7268ee38d, PR 1001

## Plan

Decided: a blind review of PR 1001 (claude/app-relay-one-endpoint 7268ee38d into claude/app-studies-gather); nothing merged.
1. One way to dial: grep the relay and native code on the branch for Endpoint::client / Endpoint::new / bind; only native_client's endpoint may remain.
2. Both studies' checks on the joined relay: read run 51964006947 and A/B run 51968441799 (jobs, commit they ran, artifacts), match the committed rows; the predictions pushed (21e2436b6) before the first counted run.
3. Rerun here: relay_checks.sh whole and its 5 mutants; the native-client socket test and its mutant.
4. No earlier number restated as the joined relay's: read the diff of docs against the merge base.
5. Nothing outside the brief changed; the simpler form looked for; scratch merge onto claude/app-studies-gather and the gate's line-doc size step.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-26 16:39 UTC: 17:10: findings pushed (docs/queue/APP-RELAY-ONE-ENDPOINT-REVIEW/findings.md): no blocker, m1-m4. Mutants redone (5 of 5 as the page), unit tests + 2 mutants caught. Running: gate --quick --no-browser --parts lab,native on the scratch merge. Next: gate log, done.
2026-12-26 16:28 UTC: 16:45: relay_checks.sh here on the joined relay 10 of 10 (m2: page says 9 of 9); scratch merge onto app-studies-gather clean, line docs within size; mutants rerunning (scratchpad mutants.py). Next: mutants' result, cargo test -p loopback-relay and native client socket test + mutants, findings, done.
2026-12-26 16:19 UTC: 16:35: read the relay diff (one way to dial in loopback-relay: native_client::transport::endpoint), runs 51964006947 and 51968441799 (predictions 21e2436b6 pushed before; A/B seeded order and rows recomputed, match), docs diff (m1: README's '56 of 56 on 18.6 and 26.2' is run 51932889018's, the parent relay). Next: rerun relay_checks.sh + 5 mutants, cargo test loopback-relay and native client socket test + mutants, scratch merge + line-doc size step.
2026-12-26 16:17 UTC: claimed. Next: the brief.

## Result

Done, blind: no blocker. ready to merge: claude/app-relay-one-endpoint, 7268ee38d (PR 1001 into claude/app-studies-gather); not merged.
One way to dial: the relay makes its endpoint only by native_client::transport::endpoint; Endpoint::client is gone from it.
Both studies' checks ran on the joined relay: predictions pushed at 21e2436b6 before run 51964006947 at that commit; the A/B pre-registered in 087853a50 before run 51968441799; counts, the seeded order and the loss-before-active times recomputed from the rows and they match.
Rerun here (this container, Linux, root, loopback): relay_checks.sh 10 of 10; its 5 mutants each fail the checks the page names; the rebind test and the socket test pass, and each fails on a mutant.
Scratch merge onto claude/app-studies-gather is clean. Line docs are within size. gate --quick --no-browser --parts lab,native is green there (log in this row's folder); browser, decoders and the product part not run; CI's gate did not run.
Earlier numbers restated: m1 (README's "56 of 56 on 18.6 and 26.2" is run 51932889018's, the parent relay) and m2 (the page says relay_checks "9 of 9", the rows hold 10 of 10). Also m3, theory: network_changed wakes the sessions before it swaps the endpoint. And m4: the A/B rows' round field. All in findings.md; no fix row (§Rules: minors are gathered at the end).
Darwin checked: XNU's sbreserve caps SO_RCVBUF at sb_max rather than refusing it, so an iPhone's relay still starts (sourced).
In plain words: the joined iPhone and Android trial apps now open their server connection one way only, the way the rest of our native code does. Every check was rerun or recomputed and holds. Two docs quote counts from before the join and should be corrected. Nothing blocks the merge.
