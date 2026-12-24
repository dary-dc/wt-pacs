state: done
started: 2026-12-24 02:19 UTC
heartbeat: 2026-12-24 02:27 UTC
by: 8ZPKiUWU
outputs: claude/switch-cases 6bf157237, PR 762

## Resume

2026-12-24 02:25 UTC: Pushed 6bf157237 on claude/switch-cases: docs/native/evidence/switches-how-often.md, switch-cases.md §2, design.md, line doc. Next: line-doc size check in a scratch merge onto claude/native-first-version, comment budget, PR 762 body, done.
2026-12-24 02:20 UTC: Claimed 02:20; on claude/switch-cases (PR 762). Next: search sources per case, write docs/native/evidence/switches-how-often.md, update switch-cases.md §2 and design.md line, line doc.
2026-12-24 02:19 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: `docs/native/evidence/switches-how-often.md` on `claude/switch-cases` 6bf157237 (PR 762 updated); sources and derived numbers, nothing built or run.
Rates (source): 0.74-2.53 Wi-Fi <-> mobile switches an hour, all hours (97 iPhones 2010, derived from Wi-Fi stays; 89 Android phones 2016, now quoted from the abstract). No study gives reading hours, abrupt vs fading, or switches inside a transfer.
Other cases mostly keep the address (IPv6 temporary addresses kept for established connections; layer-2, tunnel and layer-3 roaming) or are passive moves in both orders (NAT idle timeouts 10-200 s, cellular median 65 s).
Operators: a search app saw 7.87 % of connections closed by a network change and 0.7-1.4 % fewer failed searches with migration (2019), against no migration, not against a reconnect.
Seconds per reading hour (derived, switch_cases.py): the move saves 0.000-0.042 s over make-before-break at the published rates (0.134 s at an unsourced 8 an hour); either saves 0.003-0.34 s over the plain reconnect.
Frequency scales both orders and cannot change which wins; that is decided per wait (link, failed moves, family, iOS, balancer: switch-cases.md section 5). The move would need about 18 owed switches a reading hour at 8 Mbit/s to save 1 s an hour.
Visit records: about one reading hour of them tests that threshold; the rates to +-20 % take 38-130 reading hours. They cannot see a survived switch, Wi-Fi vs mobile outside Chromium, abrupt vs fading, or move failures.
No defect or waste found, so no fix row. Gate: the container stops at prerequisites (no WASM build); comment budget and line-doc size pass on a scratch merge onto claude/native-first-version; no CI check runs on the branch.
For the owner: how often switches happen does not argue for building the move first; the order stays decided by what one switch costs and how often a move fails.
