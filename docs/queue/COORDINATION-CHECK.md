# COORDINATION-CHECK

The cloud check's log (`docs/queue-2026-11-30.md` Amendment 4): one dated entry a run, at most 12 lines.

## 2026-12-02 05:51 UTC
* Done since 12-02 00:00: SIMPLIFY-BUILD-ONE, RELEASE-PORT-378, RELEASE-WS-SWITCH, QUIC-TCP-SOURCES, WINDOW-V0-DESIGN and -REVIEW, VIEW-FILL-PHONE-DIAGNOSIS, LINK-PROFILES-MAP, DESIGN-PAGES-MAP (PR 465), SIMPLIFY-BUILD-VIEW (PR 466), SYSTEM-FLOW-REVIEW, DOCS-SYNC-RELEASE (PR 467), LARGE-SERIES-FIND, DESIGN-PAGES-DELIVERY.
* At risk: FIT-SWITCH `blocked` since 03:01, its PR not open (`claude/fit-switch` 8a95e52c1, body in its status file; an owner action): PREVIEW-RUN needs that PR merged, so FIT misses the release review unless the PR opens and is reviewed by Thursday 04:00.
* At risk: the window v0 chain (FIX 10:00, FIX-REVIEW 13:00, BUILD 22:00, TIMED 03:00, SWAP 05:00) also needs PR 458 merged; none of its prerequisites was started.
* At risk: no open PR is merged yet (451, 453, 458-467); their nine review rows are unstarted, seven due by 12:00-18:00, and RELEASE-REVIEW (04:00) takes only what merged. PR 466's 1.26x page-fill finding may go to the owner, away today.
* At risk: PREVIEW-PROTOCOL (latest 12:00) and DEMO-METRICS (18:00, plus its own review) unstarted.
* Every open PR into `claude/eval-release` has a reviewing row (465 by DESIGN-PAGES-REVIEW). No row `started` without a commit for 3 h.
* Changed: WINDOW-V0-DESIGN-FIX, -FIX-REVIEW, CACHE-BUILD-MINIMAL-REVIEW and WINDOW-REFETCH-DIAGNOSIS-REVIEW moved up to just below WINDOW-V0-DESIGN-REVIEW (WINDOW-V0-BUILD needs each). Nothing held.
