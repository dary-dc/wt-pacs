# RECONNECT-CASES-HOW-OFTEN-FIX-REVIEW: findings

2026-12-24, blind (this session wrote none of the work). Reviewed: PR 821, `claude/reconnect-cases` `a10c465ab..8caa3aae8`
(`3139b1f01`, `8caa3aae8`), against RECONNECT-CASES-HOW-OFTEN-FIX's brief, the findings of RECONNECT-CASES-HOW-OFTEN-REVIEW and
§Reviews of `docs/queue-measure-2026-12-22.md`. Not merged (the brief).

## Scope: nothing else changed

Four files, 23 lines in, 19 out: the page `docs/native/evidence/reconnect-only-cases.md`, `docs/native/design.md` Open 2's one
line, `docs/lines/native.md`'s one entry, `lab/visit-report/pauses_test.py` (two fixture lines, one assertion, its docstring).
`pauses.py`, the gate, the workflows: unchanged. Every hunk maps to B1 or m1 to m4.

## B1: closed

* No "2.6", "340" or "every kind's median" left on the page, `design.md` or the line doc; "most longer" is now "many longer".
* Recomputed (*derived*): 43 + 47 + 89 = 179 named-kind interruptions; 0.5 × 179/225 × 5.2 = 2.07 → 2.1 an hour; each of the
  three medians (112 s, 72 s, 49 s) is over 30 s, so the bound holds; 2.1 × 125 s × 1.05 W = 276 J → "about 280", 5.2 × 125 ×
  1.05 = 683 J → 680. The 0 to 1.6 s bound and the ranking do not move, as the findings said.
* Source: [Y24]'s abstract refetched 2026-12-24 from Europe PMC's REST record of PMC11522212: "Two hundred twenty-five
  interruptions (43 Teams, 47 phone, 89 in-person, 46 other) occurred, averaging 2 min and 5 s with 5.2 interruptions per
  hour." The median sentence is in the body only; PMC served this container a challenge page, so it was **not refetched**
  here: it stands on the first review's verbatim check of its fetched copy.

## Minors: taken

* **m1** §1's row and §4 name the screen lock as the split between the pause in front and the absence, its share **not
  known**, and say the keep-alive is priced on the whole pause.
* **m2** Both named mutants redone on this tree (*measured*): `front / hours` → `hidden / hours`, and the fill taken from
  the last `fillMs` report: each passes the old test (`a10c465ab`) and fails the new. Five more redone, each failing old
  and new: fill = the first report; no fill excluded; `>` → `>=` at the bound; `<=` → `<` at a hide; the first report
  taken for the steps. The new test passes on the unmutated code. §5 names the `sendFilled` window as *theory*.
* **m3** Rank 1 now says its two populations, neither readers: RFC 9308's networks, [L17]'s video clients with the MTU
  failures included.
* **m4** Android 15 and 16 under [AOSP]'s "14 and higher" (refetched: "In Android 14 (API level 34) and higher, the cached
  apps freezer includes …" holds); iOS 18 and 26 **not read** per version, with the reason, in §Fixtures. Said why not: ok.

## Checks

* `pauses_test.py` passes; comment budget ok; `docs/lines/native.md` 11 582 B (under 12 288); links: the 3 unresolved are
  `claude/release-v0`'s own, as before. `claude/release-v0` (`c5089e005`) is contained in the branch, so the merged tree is
  the branch's.
* CI run 51628427281 (`gate`, on `claude/release-reconnect-cases` at `8caa3aae8`): parts, deploy, gate (lab), gate
  (product) success; gate (native) not selected, as `scripts/gate-parts.sh` selects it only when a native path changes,
  and none did.
* PR 821's body carries 2.1 to 5.2; open, draft, into `claude/release-v0`.

## Verdict

No blocker, no new minor. Ready to merge: `claude/reconnect-cases`, `8caa3aae8` (not merged by this row).
