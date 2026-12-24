state: done
started: 2026-12-24 16:48 UTC
heartbeat: 2026-12-24 18:00 UTC
by: WoxmVrG7
outputs: claude/reconnect-cases 8caa3aae8, PR 821

## Resume

2026-12-24 17:28 UTC: CI 51628427281 at 8caa3aae8: lab, parts, deploy success; gate (product), which runs pauses_test, held 38 min in its apt step at 17:28. Next: its result, then ledger done.
2026-12-24 17:19 UTC: CI 51628427281 at 8caa3aae8: parts, deploy, gate (lab) success; gate (product) running. Next: its result, then ledger done.
2026-12-24 17:01 UTC: PR 821 body updated. Waiting on CI run 51628427281 (gate) at 8caa3aae8. Next: its result, then ledger done.
2026-12-24 16:50 UTC: 8caa3aae8: line doc. Local gate stops at prerequisites (no WASM build, named, not installed). CI on claude/release-reconnect-cases at 8caa3aae8. Next: read that run, update PR 821 body, ledger done.
2026-12-24 16:49 UTC: 3139b1f01: B1 (2.1 to 5.2), m1-m4 pushed on claude/reconnect-cases. Next: line doc native.md, gate --quick --no-browser, merged-tree line-doc size, CI read, PR 821 body, ledger done.
2026-12-24 16:48 UTC: claimed. Next: the brief.

## Result

Done: RECONNECT-CASES-HOW-OFTEN-REVIEW's B1 and m1 to m4 fixed in place on `claude/reconnect-cases` (`3139b1f01`, line doc `8caa3aae8`), PR 821's body updated. Sources only; no product code.
* B1: [Y24] gives medians for three kinds only ("phone was 1 min and 52 s, in-person was 1 min and 12 s, and Teams was 49 s"; 179 of 225), so pauses past 30 s, app in front: **2.1 to 5.2 an hour** (*derived*: 0.5 × 179/225 × 5.2 = 2.07; at most 5.2), was 2.6 to 5.2. Changed in answer 1, §1's table, §3's rank 2, §4's battery (now about 280 to 680 J an hour at 10 s, from the same lower bound), the owner's paragraph ("many", not "most") and `docs/native/design.md` Open 2. The 0 to 1.6 s an hour bound and the ranking do not move.
* m1: §1 and §4 name the screen lock as the split between a pause in front and an absence; its share **not known**; the keep-alive priced on the whole pause, said so.
* m2: `pauses_test.py`'s later reports carry `fillMs` as the page's do, and the summary's per-hour rate is checked; both named mutants (`front`→`hidden` in the rate; the last `fillMs` report taken for the fill) survived the old test and fail the new (*measured*). §5 names the narrow window where a hide during `sendFilled` is taken for the fill (*theory*).
* m3: rank 1 says its two populations, neither readers: RFC 9308's 3–5 % networks, [L17]'s 4.4 % video clients, MTU failures included.
* m4: Android 15 and 16 fall under [AOSP]'s "14 and higher"; iOS 18 and 26 left **not read** per version (Apple's background text is unversioned), said in §Fixtures.
* Gate: this container stops at prerequisites (no WASM build, named, not installed); `pauses_test.py`, comment budget, line-doc size (native.md 11 582 B), links (3 unresolved, `claude/release-v0`'s own) pass locally; CI run 51628427281 on `claude/release-reconnect-cases` at `8caa3aae8`: parts, deploy, gate (lab), gate (product) success. `claude/release-v0` is contained in the branch, so the merged tree is the branch's.
Plain words: the review was right that the study gives typical lengths for only three of its four kinds of interruption, so the safe statement is two to five pauses an hour longer than 30 seconds, not two and a half to five. Nothing that follows changes: they still cost a reader at most about a second and a half an hour, and a network that blocks the product's traffic is still the case that matters.
