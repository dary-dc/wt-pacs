# DECISIONS-WITH-A-HOME-REVIEW: findings (2026-12-23)

Blind (this session wrote none of the row). Read: PR 756, `claude/decisions-with-a-home` `a1b8c294f` against
`claude/release-v0` `987a442d2`; the table `docs/queue/DECISIONS-WITH-A-HOME/page.md` (ledger); PR 740's
`docs/design/deploy-from-zero.md` at `aac8a5790`; the owner's lines in `docs/lines/coordination.md`,
`queue-2026-11-30.md` (Amendment 24) and `queue-2026-11-14.md`:257. Everything here is *read*; nothing is measured.

## What holds

* `two-programs.md` against the study: A, A + B and C set aside with the study's own goals and conditions (§3 A, B, C;
  its *Decided* line 8); D and B-with-nginx left open as the study's *Open* has them; no figure of the study repeated;
  the owner's three reasons as in coordination 12-23 13:45 ("nginx stays, two programs"). Links resolve
  (`udp-443.md`, `deploy/nginx/`, `deploy/check_equivalence.sh`, which the gate runs).
* The three other homes each answer a (b) or (c) cost the table names; the 12-18, 12-23 and 11-23 quotes are verbatim
  (coordination :244-245, :86; `queue-2026-11-14.md`:257 on `claude/gate-no-daemon-procedure`); the 12-06 withdrawal
  is coordination :443 and Amendment 24 :431. ADR form, four at most five, nothing deleted.
* Table rows re-read at their cited lines on `987a442d2`: 1 (`defaults.md`:29), 3 (`client/design.md`:328),
  4 (`decode/hardware.md`:863), 6 (`transport/design.md`:115), 7 (`design/README.md`:39, `frames-over-http3.md`:60),
  8 (`client/design.md`:102, :287), 9 (:278), 14 (`stale-client-code.md`:64), 18 (`pacs-receive-design.md`:516),
  24 (`lines/release.md`:114), 25 (`client/design.md`:368), 27 (`lines/release.md`:132): each says what the table says.
* On a scratch merge onto `claude/release-v0` (`0704e0b2e`, no conflict): `check_links.py` 3 unresolved, all the
  base's; comment budget ok; `docs/lines/release.md` 12 265 bytes, under 12 288.

## Blockers (for DECISIONS-WITH-A-HOME-FIX, which takes these first; no new row)

* **B1.** `docs/adr/on-demand-waits-for-a-goal.md` §Decision names on demand as "`?fill=0`". The product refuses
  `?fill=` since 2026-12-22: `client/view/presets.js`:16 `const RETIRED = ["fill", "window"];` and its test
  (`presets.test.mjs`:19); `client/README.md`:652 "a link with `?fill=` or `?window=` is refused by name (*corrected
  2026-12-22*)"; the owner, 12-15 (coordination :346): "no aliases". A decision page written to stop stale text carries
  a link the product refuses. Fix: `?preset=on-demand`.
* **B2. A (c) line the sweep missed.** `docs/defaults.md`:167 "`?fill=0` and `?window=v0` its aliases, two at once
  refused" and :212 "`?window=v0`" contradict the owner's "no aliases" (12-15) and the code above. Add it to the table
  (the presets' names, the owner 12-15, home `client/README.md` §presets / `presets.js`) and correct both lines in place.

## Minors (gathered, no fix row for them alone)

* m1. `hardware-view-unchecked.md` cites `dcc98c8b2` for "the arm and its phone cells were pre-registered"; that commit
  is §21.4 corrected in place. The pre-registration is `a110a99a6` (§23, §23.1-23.2), the arm `2c7e27482`, `9aff2b1bd`
  (`docs/queue/DBT-HW-TRY.md` outputs).
* m2. `two-programs.md` §Consequences states that nginx's HTTP/3 and the transport cannot share UDP 443 unlabelled; the
  study and `udp-443.md` call it *derived* (socket(7) `SO_REUSEPORT`), provisional. Label it.
* m3. The brief's "both pages point at one another": PR 740's pointer back is owed on `claude/deploy-from-zero` and no
  row owns it. One line when PR 740 is next touched.
* m4. The Result says "CI's run is the one to read"; `gate.yml` runs on pushes to `claude/release-*` and PRs into
  `main` and three others, so no CI ran on `a1b8c294f`. The gate stops here at its prerequisites (the WASM client is not
  built; not built here either: `gate.log`); a docs-only diff, its doc steps run by hand above.
* m5. `docs/lines/release.md`'s trim drops the T3 line's source "(`ingest-optimal-quality` 1)"; harmless for size, but
  the claim now has no source on the page.
* m6. Table row 16: the 10-12 slip is `ingest/design.md`:331, not :330.

## Verdict

Not ready to merge: B1 and B2 go to DECISIONS-WITH-A-HOME-FIX (queued, "Take the review's findings first"); then its
review. The rest of the row stands.
