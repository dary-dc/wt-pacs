state: done
started: 2027-01-02 12:03 UTC
heartbeat: 2027-01-02 12:06 UTC
by: iq6RH41v
outputs: claude/work-ledger, docs/queue/RESEND-FINAL-EVALUATION-REVIEW/findings.md (409b583d8c), no PR

## Plan

Decided: blind review (queue-measure §Reviews), reading and arithmetic only; nothing built or run, nothing merged.
(1) WIRE.md table (`claude/ordered-list-only` c62644292a, PR 1110): each case against RESEND-HOW-OFTEN/page.md, its
style, "removable by the page" justified, nothing else in the diff.
(2) page.md §2: every quota quote reopened at MDN today; the 1/4/10 GB kept/not-kept shares recomputed; the code lines
cited (`cache.js`, the 256 MiB memory copy) reopened at `5eef317407`.
(3) §3 alternatives: all four of the brief present, each with cost, bytes a byte needed, code both sides, server state.
(4) §4 present; scope (no fixture, no run) said; plain-prose explanation for the owner present.
(5) The STORE-FREES-OLD-SERIES finding read in the code. Ends "holds" or fix rows (review fix loop).
Checked by: each finding names the line and the source; minors only for wording.

## Resume

2027-01-02 12:05 UTC: read done (WIRE diff, page §1-4, cache.js/downloader.js at 5eef317407, MDN reopened, arithmetic recomputed): holds, minors only. Next: findings.md, line doc, done.
2027-01-02 12:03 UTC: claimed. Next: the brief.

## Result

Holds, no blocker, no fix row: `docs/queue/RESEND-FINAL-EVALUATION-REVIEW/findings.md` (409b583d8c). Reading and arithmetic only; nothing built or run.
Checked: the WIRE.md table (c62644292a, PR 1110) matches RESEND-HOW-OFTEN's C1–C8 and its removable set, nothing else changed; every figure of §2–§3 recomputed (shares not kept, per-origin quotas, Firefox series counts, 84 MB view window, code counts); every MDN quote verbatim at `mdn/content` main; `cache.js` and `downloader.js` lines reopened at 5eef317407. The STORE-FREES-OLD-SERIES finding is right: no eviction, no `persist()`, no `estimate()` in the client.
Minors (none moves a conclusion; for the closing row and the decision page): m1 Firefox's persistent mode (50 % of disk, no group limit, a permission prompt) left out, a second remedy beside freeing old series; m2 WebKit's 60 %/15 % hold from iOS 17, before it 1 GiB an origin; m3 ≤ 1.007×, not 1.006×; m4 code counts omit the TS carrier and `common/fod`; m5 a web view's 9.6 GB is under a 10 GB series, Incognito's small store left out; m6, m7 wording.
For the owner: the evaluation is sound and its main find is real. Two facts it left out make the several-GB case more common on older iPhones and point to a second fix (asking for persistent storage, which in Firefox prompts the reader); the decision page should carry both.
