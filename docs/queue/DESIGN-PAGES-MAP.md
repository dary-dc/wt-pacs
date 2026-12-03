state: done
started: 2026-12-02 04:07 UTC
heartbeat: 2026-12-02 04:10 UTC
by: gRvA8EqX
outputs: claude/design-pages-map c7f1caf8a (docs/design/README.md; docs/lines/release.md), draft PR 465 into claude/eval-release

## Resume

Done. Next: DESIGN-PAGES-REVIEW (a session that is not gRvA8EqX) reviews PR 465 with the delivery, client and wire
pages of claude/design-pages, turns the page names in README.md's table into links when it merges them, and merges
PR 465 by the week's rule (gate on the merged tree: this session's gate stopped at its WASM prerequisites).

## Result

* `docs/design/README.md` (72 lines, docs only) on `claude/design-pages-map`, draft PR 465 into `claude/eval-release`:
  what the product does; the map as a link to PR 451's ARCHITECTURE §The system (permalink, PR 451 unmerged), not a
  copy; nine decisions ranked, one line each with its release state and evidence by permalink; what we do not know;
  the open questions.
* The inventory's §C order was overruled where the amendments moved: view worker decided (VIEW-DECISION); the cache
  built as coded bytes (PR 458, in review); window v0 designed, two blockers in its fix loop; three deliveries
  switchable (FIT-SWITCH built, its PR not open: that row is blocked on PR creation); WebSocket switch (PR 464); the
  phone's view fill decode-bound (VIEW-FILL-PHONE-DIAGNOSIS).
* The delivery, client and wire pages do not exist yet, so the table names them in plain text (check_links stays green).
* Checks: check_links 0 unresolved, its test, comment budget, personal paths OK; gate --quick --no-browser stopped at
  prerequisites (the WASM client unbuilt here); no code changed.
* Fixtures and limits: nothing run; every number quoted with its label from a linked source: three timed DBT volumes
  (largest dbts_b1, 107 MB exact), one premium phone on one home link, a 4-core GPU-less cloud host, relay links.

*For the owner:* this is the front door for this release: what the product is for, a link to the drawn system, the nine
choices that shape it most in a sentence each with where it stands for the demo, then what our evidence does not cover
and the open questions. It copies no detail kept elsewhere, so a decision that moves changes only its own page. No
owner decision needed.
