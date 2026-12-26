state: done
started: 2026-12-26 02:51 UTC
heartbeat: 2026-12-26 02:55 UTC
by: p37M1uN3
outputs: claude/controllers-by-spec, ac59e1f0f, PR 941 (reviewed, not merged); findings docs/queue/CONTROLLERS-BY-THEIR-SPEC-FIX-2-REVIEW/findings.md

## Resume

2026-12-26 02:54 UTC: 03:06 findings pushed (no blocker, ready to merge ac59e1f0f); next: ledger.py done
2026-12-26 02:52 UTC: 02:58 reviewing ac59e1f0f: numbers recomputed match; next: quotes vs draft-07, mutants, merged-tree checks, findings
2026-12-26 02:51 UTC: claimed. Next: the brief.

## Result

Done: no blocker. Ready to merge: claude/controllers-by-spec, ac59e1f0f (draft PR 941 into `claude/release-v0`). Not merged: the row says not merged.
B1 closed by the brief's option (a). The "at most 5–6 %" bound is gone from all five places and from the script's column. The reason is quoted verbatim from draft-07 (§5.3.3.6, §5.3.3.9, §5.5.10.2, fetched again, prefix `addbcf4b687b`).
Recomputed here: the floor puts CRUISE at 0.595 BDP, about 41 % of the rate given up, and the short-term cut can go lower. The last review's packet model gives 20–25 % at 1 %, which falls inside the page's range.
The probe-cut figures rerun unchanged: 33–41 %, 22–28 % in one round, 3–8 % at 0.5 %.
m2 closed: the page names the reading its simulation takes. m1 closed: the window mutants die, 17 of the last review's mutants are killed, and the four that live are equivalent.
Three wording minors are in `findings.md` (n1–n3), left for the row that gathers them. n1: the docstring still overclaims by ≤ 0.002 on one surviving mutant.
Nothing else changed. Checked on the tree merged onto release-v0 (no conflict): check_links finds 3 unresolved links, all outside this PR; the comment budget is ok; the line doc is 12 273 B.
CI on ac59e1f0f: lab, native, parts and deploy green; gate (product) was still running at 03:05. The local gate was not run.
Fixtures: the page's three links, iid loss, 4 000 seeded trials; nothing timed.
For the owner: the page no longer claims BBRv3 loses at most 5 % of its speed when one packet in a hundred is lost by chance. That figure assumed a cut lasts one probe, but it lasts several. The page now says the loss lies somewhere between almost nothing and about 40 %. A rough model puts it near 20–25 %. BBRv1 keeps more speed there; at one loss in a thousand neither loses any.
