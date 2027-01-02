# 2026-12-30: the ordered list, its spec and what it lost

Opened by the list's session at the owner's word. The spec is [`queue/LIST-DESIGN/page.md`](queue/LIST-DESIGN/page.md), at its newest draft; a row that finds it wrong says so and proposes the line, it does not edit the page.
The rules of [`queue-measure-2026-12-22.md`](queue-measure-2026-12-22.md) §Rules of this file and what it refers to hold here unchanged. The list is built on its own branch, off by default; nothing is merged and no default changes.

Closes 2027-01-31 23:59 UTC.

*Dates:* the readers take `MM-DD` in the current year, so a December date read in January waits eleven months. Every row here is `01-01 00:00` (past in either year) and `12-31 23:59` (never past): order comes from `needs` alone.

*The links that count (the owner, 2026-12-31):* the design is judged on the links our readers commonly have. Extremely slow ones (5 Mbit/s with a deep queue) and rare events are not targets: they may be studied, but nothing is built or documented at length for them (corrected the same day).

*A review that appends a fix* also adds the fix's review, as `NAME done`, to the needs of every row here that waits on what it reviewed, so that nothing is built or measured on a known blocker.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| LIST-LOSSES-TRACED | 01-01 00:00 | — | `docs/queue/LIST-LOSSES-TRACED/page.md` on the ledger; the model on `claude/list-losses-traced` from `claude/list-under-cubic` | 12-31 23:59 |
| LIST-LOSSES-TRACED-REVIEW | 01-01 00:00 | LIST-LOSSES-TRACED done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-LOSSES-TRACED-FIX (appended by LIST-LOSSES-TRACED-REVIEW, 12-30) | 12-30 18:00 | — | B1 and m1–m4 of `docs/queue/LIST-LOSSES-TRACED-REVIEW/findings.md` on `claude/list-losses-traced`, PR 1098 updated; the ledger page copied again | 12-31 16:00 |
| LIST-LOSSES-TRACED-FIX-REVIEW (appended by LIST-LOSSES-TRACED-REVIEW, 12-30) | 12-30 18:00 | LIST-LOSSES-TRACED-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 22:00 |
| LIST-FINISH-OR-CANCEL | 01-01 00:00 | LIST-LOSSES-TRACED done | `docs/queue/LIST-FINISH-OR-CANCEL/page.md` on the ledger; the model's arms on `claude/list-finish-or-cancel` from `claude/list-losses-traced` | 12-31 23:59 |
| LIST-FINISH-OR-CANCEL-REVIEW | 01-01 00:00 | LIST-FINISH-OR-CANCEL done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-FINISH-OR-CANCEL-FIX (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30) | 12-30 18:00 | — | B1 and m1–m5 of `docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md` on `claude/list-finish-or-cancel`, PR 1099 updated; the ledger page copied again | 12-31 16:00 |
| LIST-FINISH-OR-CANCEL-FIX-REVIEW (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30) | 12-30 18:00 | LIST-FINISH-OR-CANCEL-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 22:00 |
| LIST-TWO-GAINS | 01-01 00:00 | LIST-LOSSES-TRACED-FIX-REVIEW done | `docs/queue/LIST-TWO-GAINS/page.md` on the ledger; the model on `claude/list-two-gains` from `claude/list-finish-or-cancel` | 12-31 23:59 |
| LIST-TWO-GAINS-REVIEW | 01-01 00:00 | LIST-TWO-GAINS done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-TWO-GAINS-FIX (appended by LIST-TWO-GAINS-REVIEW, 12-30) | 12-30 19:50 | — | B1 and m1–m4 of `docs/queue/LIST-TWO-GAINS-REVIEW/findings.md` on `claude/list-two-gains`, PR 1100 updated; the ledger page copied again | 12-31 16:00 |
| LIST-TWO-GAINS-FIX-REVIEW (appended by LIST-TWO-GAINS-REVIEW, 12-30) | 12-30 19:50 | LIST-TWO-GAINS-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 22:00 |
| ORDERED-LIST-BUILD | 01-01 00:00 | LIST-FINISH-OR-CANCEL-FIX-REVIEW done | `claude/ordered-list` from `claude/release-v0`; draft PR into it | 12-31 23:59 |
| ORDERED-LIST-LEANER | 01-01 00:00 | ORDERED-LIST-BUILD done | `claude/ordered-list`, in place; PR 1101 | 12-31 23:59 |
| ORDERED-LIST-BUILD-REVIEW | 01-01 00:00 | ORDERED-LIST-BUILD done, ORDERED-LIST-LEANER done | blind, §Reviews; ends "ready for the trial: branch, commit" or fix rows; not merged | 12-31 23:59 |
| ORDERED-LIST-BUILD-FIX (appended by ORDERED-LIST-BUILD-REVIEW, 12-30) | 01-01 00:00 | — | B1–B3 and m1–m4 of `docs/queue/ORDERED-LIST-BUILD-REVIEW/findings.md` on `claude/ordered-list`, in place; PR 1101 | 12-31 23:59 |
| ORDERED-LIST-BUILD-FIX-REVIEW (appended by ORDERED-LIST-BUILD-REVIEW, 12-30) | 01-01 00:00 | ORDERED-LIST-BUILD-FIX done | blind, §Reviews; ends "ready for the trial: branch, commit" or blocked for the owner; not merged | 12-31 23:59 |
| ORDERED-LIST-TRIAL | 01-01 00:00 | ORDERED-LIST-BUILD-REVIEW done, ORDERED-LIST-BUILD-FIX-REVIEW done, LIST-TWO-GAINS-REVIEW done, LIST-TWO-GAINS-FIX-REVIEW done, ORDERED-LIST-LIMITS-BUILD-REVIEW done | `docs/queue/ORDERED-LIST-TRIAL/page.md` on the ledger; rows on `claude/ordered-list-trial` from `claude/ordered-list` | 12-31 23:59 |
| ORDERED-LIST-TRIAL-REVIEW | 01-01 00:00 | ORDERED-LIST-TRIAL done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| ORDERED-LIST-TRIAL-FIX (appended by ORDERED-LIST-TRIAL-REVIEW, 12-31) | 01-01 00:00 | — | B1 and m1–m5 of `docs/queue/ORDERED-LIST-TRIAL-REVIEW/findings.md` on `claude/ordered-list-trial`, PR 1109 updated; the ledger page copied again | 12-31 23:59 |
| ORDERED-LIST-TRIAL-FIX-REVIEW (appended by ORDERED-LIST-TRIAL-REVIEW, 12-31) | 01-01 00:00 | ORDERED-LIST-TRIAL-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |
| LIST-UNDER-WAY-LIMIT | 01-01 00:00 | — | `docs/queue/LIST-UNDER-WAY-LIMIT/page.md` on the ledger; the model on `claude/list-under-way-limit` from `claude/list-two-gains` | 12-31 23:59 |
| LIST-UNDER-WAY-LIMIT-REVIEW | 01-01 00:00 | LIST-UNDER-WAY-LIMIT done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-UNDER-WAY-LIMIT-FIX (appended by LIST-UNDER-WAY-LIMIT-REVIEW, 12-30) | 12-30 21:38 | — | B1, B2 and m1–m3 of `docs/queue/LIST-UNDER-WAY-LIMIT-REVIEW/findings.md` on `claude/list-under-way-limit`, PR 1103 updated; the ledger page copied again | 12-31 16:00 |
| LIST-UNDER-WAY-LIMIT-FIX-REVIEW (appended by LIST-UNDER-WAY-LIMIT-REVIEW, 12-30) | 12-30 21:38 | LIST-UNDER-WAY-LIMIT-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 22:00 |
| LIST-MESSAGES-UNDER-OVERLOAD | 01-01 00:00 | ORDERED-LIST-LEANER done | `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD/page.md` on the ledger; any model on `claude/list-messages-under-overload` from `claude/list-two-gains` | 12-31 23:59 |
| LIST-MESSAGES-UNDER-OVERLOAD-REVIEW | 01-01 00:00 | LIST-MESSAGES-UNDER-OVERLOAD done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-MESSAGES-UNDER-OVERLOAD-FIX (appended by LIST-MESSAGES-UNDER-OVERLOAD-REVIEW, 12-30) | 12-30 22:00 | — | B1 and m1–m3 of `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD-REVIEW/findings.md` in `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD/page.md` on the ledger, the probe with it | 12-31 16:00 |
| LIST-MESSAGES-UNDER-OVERLOAD-FIX-REVIEW (appended by LIST-MESSAGES-UNDER-OVERLOAD-REVIEW, 12-30) | 12-30 22:00 | LIST-MESSAGES-UNDER-OVERLOAD-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 22:00 |
| LIST-ONLY-MESSAGE | 01-01 00:00 | ORDERED-LIST-LEANER done | `docs/queue/LIST-ONLY-MESSAGE/page.md` on the ledger | 12-31 23:59 |
| LIST-ONLY-MESSAGE-REVIEW | 01-01 00:00 | LIST-ONLY-MESSAGE done | blind, §Reviews; ends "holds" or fix rows | 12-31 23:59 |
| LIST-ONLY-MESSAGE-FIX (appended by LIST-ONLY-MESSAGE-REVIEW, 12-30) | 12-30 21:52 | — | B1 and m1–m3 of `docs/queue/LIST-ONLY-MESSAGE-REVIEW/findings.md` in `docs/queue/LIST-ONLY-MESSAGE/page.md` on the ledger | 12-31 16:00 |
| LIST-ONLY-MESSAGE-FIX-REVIEW (appended by LIST-ONLY-MESSAGE-REVIEW, 12-30) | 12-30 21:52 | LIST-ONLY-MESSAGE-FIX done | blind, §Reviews; ends "holds" or blocked for the owner | 12-31 22:00 |
| ORDERED-LIST-LIMITS-BUILD | 01-01 00:00 | ORDERED-LIST-BUILD-REVIEW done, ORDERED-LIST-BUILD-FIX-REVIEW done, LIST-UNDER-WAY-LIMIT-REVIEW done, LIST-UNDER-WAY-LIMIT-FIX-REVIEW done, LIST-MESSAGES-UNDER-OVERLOAD-REVIEW done, LIST-MESSAGES-UNDER-OVERLOAD-FIX-REVIEW done | `claude/ordered-list`, in place; PR 1101 | 12-31 23:59 |
| ORDERED-LIST-LIMITS-BUILD-REVIEW | 01-01 00:00 | ORDERED-LIST-LIMITS-BUILD done | blind, §Reviews; ends "ready for the trial: branch, commit" or fix rows; not merged | 12-31 23:59 |
| WIDER-AND-WHOLE-REMOVAL-DRAFT | 01-01 00:00 | — | `claude/wider-and-whole-removal` from `claude/release-v0`, draft PR into it; the count in `docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT/page.md` on the ledger | 12-31 23:59 |
| WIDER-AND-WHOLE-REMOVAL-DRAFT-REVIEW | 01-01 00:00 | WIDER-AND-WHOLE-REMOVAL-DRAFT done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-IN-THEORY | 01-01 00:00 | — | `docs/queue/LIST-IN-THEORY/page.md` on the ledger | 12-31 23:59 |
| LIST-IN-THEORY-REVIEW | 01-01 00:00 | LIST-IN-THEORY done | blind, §Reviews; ends "holds" or fix rows | 12-31 23:59 |
| LIST-IN-THEORY-FIX (appended by LIST-IN-THEORY-REVIEW, 12-31) | 12-31 02:25 | — | B1, B2 and m1–m5 of `docs/queue/LIST-IN-THEORY-REVIEW/findings.md` in `docs/queue/LIST-IN-THEORY/page.md` on the ledger, `regions.py` and `regions.txt` with it | 12-31 20:00 |
| LIST-IN-THEORY-FIX-REVIEW (appended by LIST-IN-THEORY-REVIEW, 12-31) | 12-31 02:25 | LIST-IN-THEORY-FIX done | blind, §Reviews; ends "holds" or blocked for the owner | 12-31 23:00 |
| LIST-ON-A-LOSSY-UPLINK | 01-01 00:00 | — | `docs/queue/LIST-ON-A-LOSSY-UPLINK/page.md` on the ledger | 12-31 23:59 |
| LIST-ON-A-LOSSY-UPLINK-REVIEW | 01-01 00:00 | LIST-ON-A-LOSSY-UPLINK done | blind, §Reviews; ends "holds" or fix rows | 12-31 23:59 |
| LIST-ON-A-LOSSY-UPLINK-FIX (appended by LIST-ON-A-LOSSY-UPLINK-REVIEW, 12-31) | 01-01 00:00 | — | B1 and m1–m4 of `docs/queue/LIST-ON-A-LOSSY-UPLINK-REVIEW/findings.md` in `docs/queue/LIST-ON-A-LOSSY-UPLINK/page.md` on the ledger, `held.py` and its outputs with it | 12-31 23:59 |
| LIST-ON-A-LOSSY-UPLINK-FIX-REVIEW (appended by LIST-ON-A-LOSSY-UPLINK-REVIEW, 12-31) | 01-01 00:00 | LIST-ON-A-LOSSY-UPLINK-FIX done | blind, §Reviews; ends "holds" or blocked for the owner | 12-31 23:59 |
| WIDER-AND-WHOLE-WORTH | 01-01 00:00 | — | `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` on the ledger | 12-31 23:59 |
| WIDER-AND-WHOLE-WORTH-REVIEW | 01-01 00:00 | WIDER-AND-WHOLE-WORTH done | blind, §Reviews; ends "holds" or fix rows | 12-31 23:59 |
| WIDER-AND-WHOLE-WORTH-FIX (appended by WIDER-AND-WHOLE-WORTH-REVIEW, 12-30) | 12-30 19:45 | — | B1, m1, m2 of `docs/queue/WIDER-AND-WHOLE-WORTH-REVIEW/findings.md` in `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` on the ledger | 12-31 16:00 |
| WIDER-AND-WHOLE-WORTH-FIX-REVIEW (appended by WIDER-AND-WHOLE-WORTH-REVIEW, 12-30) | 12-30 19:45 | WIDER-AND-WHOLE-WORTH-FIX done | blind, §Reviews; ends "holds" or blocked for the owner | 12-31 22:00 |
| LIST-SIMPLEST-SERVER | 01-01 00:00 | — | `docs/queue/LIST-SIMPLEST-SERVER/page.md` on the ledger | 12-31 23:59 |
| LIST-SIMPLEST-SERVER-REVIEW | 01-01 00:00 | LIST-SIMPLEST-SERVER done | blind, §Reviews; ends "holds" or fix rows | 12-31 23:59 |
| LIST-SIMPLEST-SERVER-FIX (appended by LIST-SIMPLEST-SERVER-REVIEW, 12-31) | 12-31 15:10 | — | B1 and m1–m7 of `docs/queue/LIST-SIMPLEST-SERVER-REVIEW/findings.md` in `docs/queue/LIST-SIMPLEST-SERVER/page.md` on the ledger | 12-31 23:59 |
| LIST-SIMPLEST-SERVER-FIX-REVIEW (appended by LIST-SIMPLEST-SERVER-REVIEW, 12-31) | 12-31 15:10 | LIST-SIMPLEST-SERVER-FIX done | blind, §Reviews; ends "holds" or blocked for the owner | 12-31 23:59 |
| LIST-LIMIT-AND-CONTROLLER | 01-01 00:00 | — | `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` on the ledger | 12-31 23:59 |
| LIST-LIMIT-AND-CONTROLLER-REVIEW | 01-01 00:00 | LIST-LIMIT-AND-CONTROLLER done | blind, §Reviews; ends "holds" or fix rows | 12-31 23:59 |
| BBR-HELD-STARTUP-FIX (appended by LIST-LIMIT-AND-CONTROLLER, 12-31) | 12-31 18:25 | — | `claude/bbr-held-startup` from `claude/release-v0`, draft PR into it; the model's rows in `docs/queue/BBR-HELD-STARTUP-FIX/` on the ledger | 01-01 23:59 |
| BBR-HELD-STARTUP-FIX-REVIEW (appended by LIST-LIMIT-AND-CONTROLLER, 12-31) | 12-31 18:25 | BBR-HELD-STARTUP-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 01-01 23:59 |
| LIST-LIMIT-AND-CONTROLLER-FIX (appended by LIST-LIMIT-AND-CONTROLLER-REVIEW, 12-31) | 01-01 00:00 | — | B1 and m1–m5 of `docs/queue/LIST-LIMIT-AND-CONTROLLER-REVIEW/findings.md` in `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` on the ledger, a mode trace per BBR run beside it; BBR-HELD-STARTUP-FIX's premise replaced or the row withdrawn | 12-31 23:59 |
| LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW (appended by LIST-LIMIT-AND-CONTROLLER-REVIEW, 12-31) | 01-01 00:00 | LIST-LIMIT-AND-CONTROLLER-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |
| BBR-BANDWIDTH-SAMPLE-FIX (appended by LIST-LIMIT-AND-CONTROLLER-FIX, 12-31) | 01-01 00:00 | — | `claude/bbr-bandwidth-sample` from `claude/release-v0`, draft PR into it; the model's rows in `docs/queue/BBR-BANDWIDTH-SAMPLE-FIX/` on the ledger; not merged | 12-31 23:59 |
| BBR-BANDWIDTH-SAMPLE-FIX-REVIEW (appended by LIST-LIMIT-AND-CONTROLLER-FIX, 12-31) | 01-01 00:00 | BBR-BANDWIDTH-SAMPLE-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| BBR-BANDWIDTH-SAMPLE-FIX-2 (appended by BBR-BANDWIDTH-SAMPLE-FIX-REVIEW, 12-31) | 01-01 00:00 | — | on `claude/bbr-bandwidth-sample` (PR 1108); the model's rows in `docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2/` on the ledger; not merged | 01-01 23:59 |
| BBR-BANDWIDTH-SAMPLE-FIX-2-REVIEW (appended by BBR-BANDWIDTH-SAMPLE-FIX-REVIEW, 12-31) | 01-01 00:00 | BBR-BANDWIDTH-SAMPLE-FIX-2 done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 01-01 23:59 |
| LINK-DATA-AUDIT | 01-01 00:00 | — | `docs/transport/link-conditions.md` corrected in place on `claude/link-data-audit` from `claude/release-v0`, draft PR into it; the findings in `docs/queue/LINK-DATA-AUDIT/page.md` on the ledger | 12-31 23:59 |
| LINK-DATA-AUDIT-REVIEW | 01-01 00:00 | LINK-DATA-AUDIT done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-NEVER-TWICE | 01-01 00:00 | — | `docs/queue/LIST-NEVER-TWICE/page.md` on the ledger; any model on `claude/list-never-twice` from `claude/list-two-gains` | 12-31 23:59 |
| LIST-NEVER-TWICE-REVIEW | 01-01 00:00 | LIST-NEVER-TWICE done | blind, §Reviews; ends "holds" or fix rows | 12-31 23:59 |
| LIST-NEVER-TWICE-FIX (appended by LIST-NEVER-TWICE-REVIEW, 12-31) | 01-01 00:00 | — | B1, B2 and m1–m3 of `docs/queue/LIST-NEVER-TWICE-REVIEW/findings.md` in `docs/queue/LIST-NEVER-TWICE/page.md` and its `check/` on the ledger | 12-31 23:59 |
| LIST-NEVER-TWICE-FIX-REVIEW (appended by LIST-NEVER-TWICE-REVIEW, 12-31) | 01-01 00:00 | LIST-NEVER-TWICE-FIX done | blind, §Reviews; ends "holds" or blocked for the owner | 12-31 23:59 |
| LIST-A-STREAM-EACH | 01-01 00:00 | — | `docs/queue/LIST-A-STREAM-EACH/page.md` on the ledger; the trial's build and rows on `claude/list-a-stream-each` from `claude/ordered-list` | 12-31 23:59 |
| LIST-A-STREAM-EACH-REVIEW | 01-01 00:00 | LIST-A-STREAM-EACH done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-STREAM-EACH-SLOWER-CAUSE (appended by LIST-A-STREAM-EACH, 12-31: a stream each, its list on time, slower than one stream on FLICK r40 and BURST c725 at 3 %) | 01-01 00:00 | — | a cause section in `docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md`; a fix on `claude/list-a-stream-each` if the cause is in the carrier, a draft PR into `claude/ordered-list`; not merged | 12-31 23:59 |
| LIST-STREAM-EACH-SLOWER-CAUSE-REVIEW | 01-01 00:00 | LIST-STREAM-EACH-SLOWER-CAUSE done | blind, §Reviews; the cause reproduced on one visit; ends "holds" or fix rows; not merged | 12-31 23:59 |
| RESTART-AFTER-IDLE-FIX (appended by LIST-STREAM-EACH-SLOWER-CAUSE, 12-31: the first flight after an idle overflows r40's 170-packet queue, L 5/21, S 21/21; a drop in the stop frame's tail costs ~1 srtt) | 01-01 00:00 | — | `claude/restart-after-idle` from `claude/release-v0`, draft PR into it; timed interleaved against its parent; not merged | 12-31 23:59 |
| RESTART-AFTER-IDLE-FIX-REVIEW (appended by LIST-STREAM-EACH-SLOWER-CAUSE, 12-31) | 01-01 00:00 | RESTART-AFTER-IDLE-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| RESTART-AFTER-IDLE-FIX-2 (appended by RESTART-AFTER-IDLE-FIX-REVIEW, 01-01: the restart's cap overflowed 2/32 and was too slow 3/32 on the rerun; CI red) | 01-01 00:00 | — | `claude/restart-after-idle` in place, PR 1113 updated; timed interleaved against its parent; not merged | 12-31 23:59 |
| RESTART-AFTER-IDLE-FIX-2-REVIEW (appended by RESTART-AFTER-IDLE-FIX-REVIEW, 01-01) | 01-01 00:00 | RESTART-AFTER-IDLE-FIX-2 done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |
| LIST-A-STREAM-EACH-FIX (appended by LIST-A-STREAM-EACH-REVIEW, 12-31: the reader's tail rests on the one seed; the pin) | 01-01 00:00 | LIST-STREAM-EACH-SLOWER-CAUSE-REVIEW done | on `claude/list-a-stream-each`: the pin, the page's newest-only open, the TWO and verdict lines corrected in place, the tail rerun on fresh seeds; draft PR into `claude/ordered-list`; not merged | 12-31 23:59 |
| LIST-A-STREAM-EACH-FIX-REVIEW (appended by LIST-A-STREAM-EACH-REVIEW, 12-31) | 01-01 00:00 | LIST-A-STREAM-EACH-FIX done | blind, §Reviews; the tail recomputed from the new rows; ends "holds" or fix rows; not merged | 12-31 23:59 |
| ORDERED-LIST-ONLY-BUILD | 01-01 00:00 | LIST-NEVER-TWICE-REVIEW done, LIST-NEVER-TWICE-FIX-REVIEW done, LIST-LIMIT-AND-CONTROLLER-FIX done | `claude/ordered-list-only` from `claude/ordered-list`; draft PR into `claude/release-v0` | 12-31 23:59 |
| ORDERED-LIST-ONLY-BUILD-REVIEW | 01-01 00:00 | ORDERED-LIST-ONLY-BUILD done | blind, §Reviews; ends "ready for a trial: branch, commit" or fix rows; not merged | 12-31 23:59 |
| ORDERED-LIST-ONLY-BUILD-FIX (appended by ORDERED-LIST-ONLY-BUILD-REVIEW, 12-31) | 01-01 00:00 | — | B1, B2 and m1–m4 of `docs/queue/ORDERED-LIST-ONLY-BUILD-REVIEW/findings.md` on `claude/ordered-list-only`, PR 1110 updated; the build's page corrected in place | 12-31 23:59 |
| ORDERED-LIST-ONLY-BUILD-FIX-REVIEW (appended by ORDERED-LIST-ONLY-BUILD-REVIEW, 12-31) | 01-01 00:00 | ORDERED-LIST-ONLY-BUILD-FIX done | blind, §Reviews; ends "ready for a trial: branch, commit" or blocked for the owner; not merged | 12-31 23:59 |
| WIDER-AND-WHOLE-REMOVAL | 01-01 00:00 | — | `claude/wider-and-whole-removal`, its base brought to `claude/release-v0`'s tip; PR 1102 into `claude/release-v0` | 12-31 23:59 |
| WIDER-AND-WHOLE-REMOVAL-REVIEW | 01-01 00:00 | WIDER-AND-WHOLE-REMOVAL done | blind, §Reviews; ends "ready to merge: branch, commit" or fix rows; the review does not merge | 12-31 23:59 |
| LINKS-BY-WHERE-THE-SERVER-IS | 01-01 00:00 | — | `docs/queue/LINKS-BY-WHERE-THE-SERVER-IS/page.md` on the ledger; the data and scripts in `lab/link-conditions/` and a section of `docs/transport/link-conditions.md` on `claude/link-data-audit`, PR 1106 | 12-31 23:59 |
| LINKS-BY-WHERE-THE-SERVER-IS-REVIEW | 01-01 00:00 | LINKS-BY-WHERE-THE-SERVER-IS done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LINKS-BY-WHERE-THE-SERVER-IS-FIX (appended by LINKS-BY-WHERE-THE-SERVER-IS-REVIEW, 12-31) | 01-01 00:00 | — | the page corrected in place on the ledger; `by_place.py`, its outputs and §By where the server is on `claude/link-data-audit`, PR 1106 | 12-31 23:59 |
| LINKS-BY-WHERE-THE-SERVER-IS-FIX-REVIEW (appended by LINKS-BY-WHERE-THE-SERVER-IS-REVIEW, 12-31) | 01-01 00:00 | LINKS-BY-WHERE-THE-SERVER-IS-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |
| ORDERED-LIST-ONLY-RESEND | 01-01 00:00 | — | `claude/ordered-list-only`, in place; PR 1110 | 12-31 23:59 |
| ORDERED-LIST-ONLY-RESEND-REVIEW | 01-01 00:00 | ORDERED-LIST-ONLY-RESEND done | blind, §Reviews; ends "ready for the trial: branch, commit" or fix rows; not merged | 12-31 23:59 |
| ORDERED-LIST-ONLY-TRIAL | 01-01 00:00 | ORDERED-LIST-ONLY-BUILD-REVIEW done, ORDERED-LIST-TRIAL-FIX-REVIEW done, ORDERED-LIST-ONLY-RESEND-REVIEW done | `docs/queue/ORDERED-LIST-ONLY-TRIAL/page.md` on the ledger; rows on `claude/ordered-list-only-trial` from `claude/ordered-list-only` | 12-31 23:59 |
| ORDERED-LIST-ONLY-TRIAL-REVIEW | 01-01 00:00 | ORDERED-LIST-ONLY-TRIAL done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| ORDERED-LIST-ONLY-TRIAL-FIX (appended by ORDERED-LIST-ONLY-TRIAL-REVIEW, 01-02) | 01-01 00:00 | — | B1, B2 and m1–m3 of `docs/queue/ORDERED-LIST-ONLY-TRIAL-REVIEW/findings.md`, in the page in place on `claude/ordered-list-only-trial` (PR 1114) and its ledger copy; no new run | 12-31 23:59 |
| ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW (appended by ORDERED-LIST-ONLY-TRIAL-REVIEW, 01-02) | 01-01 00:00 | ORDERED-LIST-ONLY-TRIAL-FIX done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| ORDERED-LIST-ONLY-TRIAL-FIX-2 (appended by ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW, 01-02) | 01-01 00:00 | — | B1, m1, m2 of `docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW/findings.md`, in the page in place on `claude/ordered-list-only-trial` (PR 1114) and its ledger copy; no new run | 12-31 23:59 |
| ORDERED-LIST-ONLY-TRIAL-FIX-2-REVIEW (appended by ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW, 01-02) | 01-01 00:00 | ORDERED-LIST-ONLY-TRIAL-FIX-2 done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| RESEND-HOW-OFTEN | 01-01 00:00 | — | `docs/queue/RESEND-HOW-OFTEN/page.md` on the ledger | 12-31 23:59 |
| RESEND-HOW-OFTEN-REVIEW | 01-01 00:00 | RESEND-HOW-OFTEN done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| RESEND-HOW-OFTEN-FIX (appended by RESEND-HOW-OFTEN-REVIEW, 01-01) | 01-01 00:00 | — | B1 and m1–m4 of `docs/queue/RESEND-HOW-OFTEN-REVIEW/findings.md`, the page corrected in place on the ledger | 12-31 23:59 |
| RESEND-HOW-OFTEN-FIX-REVIEW (appended by RESEND-HOW-OFTEN-REVIEW, 01-01) | 01-01 00:00 | RESEND-HOW-OFTEN-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |
| LIST-ONLY-W-DEFAULT | 01-01 00:00 | ORDERED-LIST-ONLY-TRIAL-REVIEW done, ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW done, ORDERED-LIST-ONLY-TRIAL-FIX-2-REVIEW done | `claude/ordered-list-only`, in place; PR 1110 | 12-31 23:59 |
| LIST-ONLY-W-DEFAULT-REVIEW | 01-01 00:00 | LIST-ONLY-W-DEFAULT done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-W-CAUSE | 01-01 00:00 | — | `docs/queue/LIST-W-CAUSE/page.md` on the ledger | 12-31 23:59 |
| LIST-W-CAUSE-REVIEW | 01-01 00:00 | LIST-W-CAUSE done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| RESEND-FINAL-EVALUATION | 01-01 00:00 | — | `docs/queue/RESEND-FINAL-EVALUATION/page.md` on the ledger; the scenarios in `docs/WIRE.md` on `claude/ordered-list-only`, in place, PR 1110 | 12-31 23:59 |
| RESEND-FINAL-EVALUATION-REVIEW | 01-01 00:00 | RESEND-FINAL-EVALUATION done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-W-ARMS | 01-01 00:00 | LIST-W-CAUSE-REVIEW done | `docs/queue/LIST-W-ARMS/page.md` on the ledger; rows on `claude/list-w-arms` from `claude/ordered-list-only-trial`, draft PR | 12-31 23:59 |
| LIST-W-ARMS-REVIEW | 01-01 00:00 | LIST-W-ARMS done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-DECISION-PAGE | 01-01 00:00 | RESEND-FINAL-EVALUATION-REVIEW done, LIST-W-ARMS-REVIEW done | `docs/queue/LIST-DECISION-PAGE/page.md` on the ledger | 12-31 23:59 |
| LIST-DECISION-PAGE-REVIEW | 01-01 00:00 | LIST-DECISION-PAGE done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-UNDER-CUBIC-AGAIN | 01-01 00:00 | — | `docs/queue/LIST-UNDER-CUBIC-AGAIN/page.md` on the ledger; rows on `claude/list-under-cubic-again` from `claude/ordered-list-only-trial`, draft PR | 12-31 23:59 |
| LIST-UNDER-CUBIC-AGAIN-REVIEW | 01-01 00:00 | LIST-UNDER-CUBIC-AGAIN done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-ONLY-NATIVE-PORT | 01-01 00:00 | — | `claude/ordered-list-only`, in place; PR 1110 | 12-31 23:59 |
| LIST-ONLY-NATIVE-PORT-REVIEW | 01-01 00:00 | LIST-ONLY-NATIVE-PORT done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-SMALL-FRAMES | 01-01 00:00 | — | `docs/queue/LIST-SMALL-FRAMES/page.md` on the ledger | 12-31 23:59 |
| LIST-SMALL-FRAMES-REVIEW | 01-01 00:00 | LIST-SMALL-FRAMES done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-SMALL-FRAMES-FIX (appended by LIST-SMALL-FRAMES-REVIEW, 01-02) | 01-01 00:00 | — | m1–m6 and the nits of `docs/queue/LIST-SMALL-FRAMES-REVIEW/findings.md`: `LIST-SMALL-FRAMES/page.md` and its Result in place on the ledger; `docs/client/evidence/frame-store-owner.md` l. 75 on `claude/small-frames-fix` from `claude/release-v0`, draft PR into it; no run | 12-31 23:59 |
| LIST-SMALL-FRAMES-FIX-REVIEW (appended by LIST-SMALL-FRAMES-REVIEW, 01-02) | 01-01 00:00 | LIST-SMALL-FRAMES-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |
| BBR-OVER-A-SHORT-QUEUE (appended by LIST-SMALL-FRAMES, 01-02: every r150 visit of both trials overflowed the relay's queue under `bbr-bound`) | 01-01 00:00 | — | `docs/queue/BBR-OVER-A-SHORT-QUEUE/page.md` on the ledger; a fix, if any, on its own branch from `claude/ordered-list-only`, draft PR | 12-31 23:59 |
| BBR-OVER-A-SHORT-QUEUE-REVIEW | 01-01 00:00 | BBR-OVER-A-SHORT-QUEUE done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| BBR-OVER-A-SHORT-QUEUE-FIX (appended by BBR-OVER-A-SHORT-QUEUE-REVIEW, 01-02) | 01-02 12:00 | — | B1 and m1–m5 of `docs/queue/BBR-OVER-A-SHORT-QUEUE-REVIEW/findings.md` on `claude/bbr-bound-delivered`, PR 1117 updated; the ledger page corrected; no code change | 12-31 23:59 |
| BBR-OVER-A-SHORT-QUEUE-FIX-REVIEW (appended by BBR-OVER-A-SHORT-QUEUE-REVIEW, 01-02) | 01-02 12:00 | BBR-OVER-A-SHORT-QUEUE-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |
| LIST-ON-A-WEBSOCKET | 01-01 00:00 | — | `docs/queue/LIST-ON-A-WEBSOCKET/page.md` on the ledger | 12-31 23:59 |
| LIST-ON-A-WEBSOCKET-REVIEW | 01-01 00:00 | LIST-ON-A-WEBSOCKET done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| WEBSOCKET-UNSENT-MARK (appended by LIST-ON-A-WEBSOCKET, 01-02) | 01-01 00:00 | LIST-ON-A-WEBSOCKET-REVIEW done | `server/src/transport/websocket.rs` and its test on `claude/websocket-unsent-mark` from `claude/ordered-list-only`, draft PR into it | 12-31 23:59 |
| WEBSOCKET-UNSENT-MARK-REVIEW (appended by LIST-ON-A-WEBSOCKET, 01-02) | 01-01 00:00 | WEBSOCKET-UNSENT-MARK done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| LIST-EXACT-PRESS | 01-01 00:00 | LIST-ONLY-NATIVE-PORT-REVIEW done | `docs/queue/LIST-EXACT-PRESS/page.md` on the ledger; rows on `claude/list-exact-press` from `claude/ordered-list-only-trial`, draft PR | 12-31 23:59 |
| LIST-EXACT-PRESS-REVIEW | 01-01 00:00 | LIST-EXACT-PRESS done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| STORE-FREES-OLD-SERIES (appended by RESEND-FINAL-EVALUATION, 01-02) | 01-02 12:30 | — | `client/transport/cache.js` and its test on `claude/store-frees-old-series` from `claude/ordered-list-only`, draft PR into it | 12-31 23:59 |
| STORE-FREES-OLD-SERIES-REVIEW (appended by RESEND-FINAL-EVALUATION, 01-02) | 01-02 12:30 | STORE-FREES-OLD-SERIES done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:59 |
| STORE-FREES-OLD-SERIES-FIX (appended by STORE-FREES-OLD-SERIES-REVIEW, 01-02) | 01-02 12:45 | — | B1, m1, m2 of `docs/queue/STORE-FREES-OLD-SERIES-REVIEW/findings.md` on `claude/store-frees-old-series`, PR 1121 updated | 12-31 23:59 |
| STORE-FREES-OLD-SERIES-FIX-REVIEW (appended by STORE-FREES-OLD-SERIES-REVIEW, 01-02) | 01-02 12:45 | STORE-FREES-OLD-SERIES-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 23:59 |

## Briefs

### LIST-LOSSES-TRACED

*Found (derived, 12-30, by the list's session):* the causes in `LIST-DESIGN/page.md` §7, from the landing order alone. The burst and the bytes sent twice are not explained.
*Question, one:* in each case where the built list was worse than today, which of its rules caused it, and does any loss remain under the spec's rules?
*Decides:* a loss that remains is the design's own, and the owner hears it before anything is built; one that goes is the build's.
*Plan, simplest first.*
(1) Rows only, nothing run: every kept visit of every cell where L is over T in `fixed-tip-gestures.jsonl` and `fixed-tip-small.jsonl` at `b16e123c4` (TURN-CLOCK r40 and r150; FLICK, JUMPS, BURST at c725; the bytes twice of SMALL c725 and of the three gesture visits):
the frames ahead of the stop's frame, and why each was, by the code (`server.rs` `steps`, `link.rs` `walk_priority` and `begin_after`, `planner.rs` `walk_step`, `open_frames.rs`). Correct §7's causes where they are wrong. Say which cells lost visits to VOID.
(2) A model: the page's real want code (`client/view/controller.js`, `store.js`, the downloader's `sendWant`) with a pretend link (rate, round trip, buffer) and a server loop written from the rules. **It must first give the landing orders of the rows** for today and for the build, or
it proves nothing: say where it does not. Predictions pushed before it is run. Then the build with one rule changed at a time: ranks first written first sent; begin only under the limit after a message; a shallow limit; `again` for the timer. Then the spec's §4 whole.
(3) The page: one table, case by rule, the loss gone or not; then what remains under the spec, by gesture and link, in frames ahead and in time *derived*. The gestures where the list won are run too: a rule that loses them is named.
*Limits to state:* `dbts_b1` padded and 600 small frames, three simulated links, `cubic-restart` and not the deployed `bbr-bound`, no loss, no phone. No time from the model is a reader's.
Ends with the plain-prose explanation for the owner.

### LIST-LOSSES-TRACED-FIX (appended by LIST-LOSSES-TRACED-REVIEW, 12-30)

*Plan.* Decided: nothing is rerun; the page's claims are scoped to what was shown. Simplest first: (1) §4 gains SMALL's row from `arms.txt` (r40 T 139, L 136, L+fifo 262, S 162; r150 T 236, L 232, L+fifo 444, S 264; c725 all 625) with the rows' medians beside it and the line that the model does not give today's SMALL (`check.txt` has none); (2) §5's "No stop under S is slower than today's", "none lost under S against today", the Result and the owner's prose scoped to the six gesture cells, and the list's SMALL wins (r40 126 against 1 160 ms; bytes 1.000–1.001 against 1.074–1.078 at r40 and r150) said not shown under S; (3) §4 names the second change after the predictions (SMALL's stop, the first step, as `under_cubic.py` `measure`); (4) m1–m4. Ruled out: making the model's SMALL match today's — only if (1)–(4) cannot be written without it. Checked by: the fix review recomputing each added number from `arms.txt` and the rows. Ends with the plain-prose explanation for the owner.

### LIST-LOSSES-TRACED-FIX-REVIEW (appended by LIST-LOSSES-TRACED-REVIEW, 12-30)

Blind, §Reviews: B1 and m1–m4 closed by the findings' words, each added number recomputed, nothing else changed. Ends "holds" or, the second round, blocked for the owner.

### LIST-FINISH-OR-CANCEL

*Decided by the owner, 12-30, to be tested:* a frame written is finished even if the reader has left it, since a shallow buffer should make that short, and a cancel wastes a disk read, a copy and the bytes sent.
*Question, one:* is there a link, a frame size and a gesture where pausing or cancelling saves the reader enough to be worth its code?
*Decides:* finish stays the rule; or pause, or cancel, replaces it, named with the case that pays and how common it is.
*Plan.* (1) Theory: the wait after a jump under each, from rate, round trip, frame size and L; then what each costs: server memory, disk read again, bytes sent for nothing when the reader comes back, code (what a reset or a changed rank needs of quinn, by its source at the
version we carry). Frame sizes from the series the repository names, lossy and exact; rates 5, 20, 100, 300 Mbit/s. (2) L: the least that keeps the link full, by the time to refill (wake, disk read cold and warm from the numbers in `docs/adr/disk-access.md`), and what the congestion window's growth asks of it;
whether the server must count the buffer itself (`quinn-proto-0.11.19-unsent-stream-bytes.patch`) or quinn's own send window can hold it, the simpler named. (3) The model of LIST-LOSSES-TRACED with the three as arms, all gestures. (4) Only if theory and model leave the choice open: a pre-registered trial on
the server, written and not run. Whether a shallow buffer alone takes most of the gain is answered with a share, not a word. Limits as above. Ends with the plain-prose explanation for the owner.

### LIST-FINISH-OR-CANCEL-FIX (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30)

*Plan.* Decided: nothing already run is rerun; the 0.5 MB rows stand as pushed. Simplest first: (1) §5 states how §3's rule reads "no other cell", per frame size or across sizes, with the reason; per size, the case that pays is named (pause, 0.5 MB, r40 FLICK −221 and JUMPS −122 ms, no 0.5 MB cell slower, 1.000 bytes a byte, held 4.40–6.00 MB against 0.85–1.09) and the verdict changes accordingly, or says why that memory or a size-gated pause's code makes it not worth it; across sizes, it says a pause gated on frame size was not tried and what it would need (a mixed-size fixture); the Result, the owner's prose ("under a fifth" is false at 0.221 s) and the proposed §8 lines follow; (2) m1–m5, m4's two arms cited as the reviewer's, not pre-registered, or rerun from `review-arms.patch` and committed with their rows. Ruled out: a new pre-registered model run, unless (1) cannot be written without one; then its predictions are pushed first. Checked by: the fix review recomputing each added number from the `.txt` and rows. Ends with the plain-prose explanation for the owner.

### LIST-FINISH-OR-CANCEL-FIX-REVIEW (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30)

Blind, §Reviews: B1 and m1–m5 closed by the findings' words, each added number recomputed, nothing else changed. Ends "holds" or, the second round, blocked for the owner.

### LIST-TWO-GAINS

*The owner, 12-30 (theory):* a shallow QUIC send buffer is a gain of its own; the list alone should be about the same as today's independent asks on a jump, whatever the network queue. *Question, one:* what does each of the two give without the other, by gesture and link?
*Decides:* whether they go in together or apart, and which bound the list needs. *Plan.* (1) Theory first: for each gesture, the frames ahead of the stop's frame under the four arms of `LIST-DESIGN/page.md` §5, from the rules; where the list alone should equal today, and why it would not. Pushed before any run.
(2) The model of `claude/list-finish-or-cancel`, the four arms, every cell and link, plus a scroll during the opening fill (today's double send: `claude/fill-frames-twice-release`, `docs/transport/evidence/fill-frame-asked-in-the-page.md`; the model must show it). Then with the network queue short, as `bbr-bound` keeps it
(its measured queue: `docs/queue/CONTROLLERS-SAME-START/page.md`), to see whether c725's lost frame stays. (3) SMALL: find why the model gives neither arm of the rows, or say what it lacks. (4) The two ways of §4, *acknowledged* and `again`, in both the usual order and a list that crosses a delivery: frames sent twice, frames that never come;
by Chromium's and quinn's source, when a frame is acknowledged against when the page's code sees it. Name the better and why.
Limits as LIST-LOSSES-TRACED's. Ends with the plain-prose explanation for the owner.

### LIST-TWO-GAINS-FIX (appended by LIST-TWO-GAINS-REVIEW, 12-30)

*Plan.* Decided: words and two old pages; no run is owed and none already run is rerun but to commit rows. Simplest first: (1) B1: where the list alone is slower than today (r150 OPEN-SCROLL, +498 ms) and why, from the rows, in the Result, §7, the owner's prose and the proposed `LIST-DESIGN` §5 line; say whether it moves "they go in together"; (2) m1: `list-losses-traced.md` §2 and §5's lines on frames twice corrected in place (`docs/adr/disk-access.md` §2's form), §3's "none moves a figure" corrected, the tip's rows for the corrected `list-finish-or-cancel.md` cells committed or their command named beside them; (3) m2: the 2 MB window named as under one frame of the fixture, BURST's figure given; (4) m3: §3, 4's two ranges labelled or dropped; (5) m4: the opening frame's late landing under T+shallow named, and from `planner.rs` `next` whether today's server would do it. Checked by: each number recomputed from the committed rows; the gate's repo steps by hand where its prerequisites stop it.

### LIST-TWO-GAINS-FIX-REVIEW (appended by LIST-TWO-GAINS-REVIEW, 12-30)

Blind, §Reviews: B1 and m1–m4 closed by the findings' words, each added number recomputed, nothing else changed. Ends "holds" or, the second round, blocked for the owner.

### ORDERED-LIST-BUILD

*Decides nothing; it makes the trial possible.* Build `LIST-DESIGN/page.md` (draft 3) as it is written, the simplest code that does it, from the release and not from `claude/list-under-cubic`: read that branch for what can be taken (the `want` message, the switch, the count of unsent bytes), and leave its bands, its delivery timer and its wait on the congestion window.
Two switches, both off by default, off meaning today's product byte for byte on the wire: **the list**, and **the shallow QUIC send buffer**, which also works with today's asks. Lab only: the list's bound as *four frames written and not acknowledged*, and the *acknowledged* way of §4 beside `again`. *wider* and *whole series* keep today's requests. The WebSocket: the list if it is simple there, else today's
requests, said so. *Tests:* §9's model test, random gestures against the server's real loop over a pretend link, each promise with its mutant; the build's three faults put back one at a time and caught; both switches off, today's messages unchanged. `docs/WIRE.md` holds the message, `docs/glossary.md` the words of §1. Where the spec is unclear or wrong, stop at that point, say so in the
status file with the proposed line, take the simplest reading and go on. State the lines added and removed, product and test apart.

### ORDERED-LIST-LEANER

*The owner, 12-30:* the list was started to simplify the messages and the transport; a new message or a state in the server needs to be shown to be the only way. *Question, one:* can the list do without `again`, a lost frame being asked by `request_frame` as today (`LIST-DESIGN/page.md` draft 4, §3 and §4)?
*Plan.* (1) By reading, on `claude/ordered-list`: every case where the page has received a frame's bytes in this connection and needs them once more (a failed decode, a dead decoder, a refused or missing kept copy, no store or a full one, a frame that lands outside the window, a stream cut short, the last frames of a group), each with what the page does today and what it would do.
A frame that is finished after the reader left it must be kept, not dropped, or coming back asks for it: say which happens. If a case needs a list to resend, stop, name it and propose the least; the owner decides. (2) If none does: take `again` out of the message, the page and the server; take out the lab-only bound of four frames and the *acknowledged* way (LIST-TWO-GAINS answered both); keep the tests
of the promises, and add one: a lost frame asked by name arrives, once, whatever the list says. (3) Is there a still simpler server? Say what it must remember and why, the smallest form in code; and which of today's messages (`stream_frames`, `end_stream`, `request_frame`) and which page code would go if the list became the only way for *nearby* and *on demand*, in lines. Listed, not removed.
Ends with lines added and removed, product and test apart, and the plain-prose explanation for the owner.

### ORDERED-LIST-BUILD-FIX (appended by ORDERED-LIST-BUILD-REVIEW, 12-30)

*Plan.* Decided: tests for three lines that carry the spec's promises, and four minors; no design changes, no new flag, nothing taken out but m4's box. Simplest first: (1) B1: a test in `client/transport/ts/test/run.ts` that a frame the newest `want` does not name, arriving after it, reaches `want`'s `onFrame` (`frame-session.ts` `takesAny`); (2) B2: a test in the quinn-proto patch's own test harness, or the server's raw-QUIC room test, where bytes are sent and not yet acknowledged (the client's acknowledgements held, or a link that delays them) and `unsent_stream_bytes` reads 0, so `self.offset` in place of `self.offset - self.unsent` fails it; (3) B3: a page test that a re-dial is sent the whole list once adopted; (4) m1, m2: page tests of `listed()` beside a keep part and of `landedHere` per connection; m3: `docs/WIRE.md`'s words to what `list_frames` names, or the code to the words, whichever is shorter; m4: `list_frames` without the boxed iterator. Each new test mutated: the findings' surviving mutants, each failing. Checked by: the server and page suites, `scripts/gate.sh` where its prerequisites allow, CI on PR 1101 read.

### ORDERED-LIST-BUILD-FIX-REVIEW (appended by ORDERED-LIST-BUILD-REVIEW, 12-30)

Blind, §Reviews: B1–B3 and m1–m4 closed by the findings' words, the seven surviving mutants of the findings redone and each caught, nothing else changed. Ends "ready for the trial: branch, commit" or, the second round, blocked for the owner.

### ORDERED-LIST-TRIAL

*Amended 2026-12-30 (the owner: no work on what the model answered).* Three arms, not four: today as deployed; today with the shallow QUIC send buffer; the list with it. The list alone, `again` against *acknowledged*, and the `cubic-restart` cells are dropped; everything on them below is void. `bbr-bound` throughout; c725 stays, since there the deployed controller's real queue decides whether the design wins (the model fixed that queue, it did not run the controller).
*Amended again 2026-12-30 (the owner: the design must not depend on the congestion controller).* The design is the branch after ORDERED-LIST-LIMITS-BUILD. On c725, today and the design run also under `cubic-restart`, flick and jumps: a gain that is there under one controller only is reported as a failure of the design.


*Question, one:* is the design, whole and in its two parts, faster than today for a reader, and slower anywhere? *Decides:* which of the two goes to the owner for adoption; a loss is named with its gesture and link. *Arms:* today as deployed (`8f4e57e66`, `--congestion bbr-bound --initial-window-bytes 240000`); the build with the shallow buffer alone; the list alone (four frames);
both. Only in the cells noted: `again` against *acknowledged* (small frames, the link with a long network queue); today with `claude/fill-frames-twice-release` (the scroll during the fill); today and both under `cubic-restart` (that link's flick and jumps, against the earlier rows). *Cells:* those of `docs/design/evidence/list-under-cubic.md` §2 on `claude/list-under-cubic`, the opening, and a scroll during the opening
fill. *Links:* r40, r150, c725, and one fast and steady (100 Mbit/s, 20 ms). *Plan.* Protocol with predictions from LIST-TWO-GAINS pushed before the first counted row; arms interleaved, seeded; every burst and stop reported apart, never only a cell's mean (a mean hid 9.4 s before). Report the wait at each stop, whether it was a paint from memory or a frame from the server, bytes sent for each
byte needed, frames twice, frames that never came, the time the link was idle. *Rule:* §9's. A gain or loss is judged by the pairs' interval, and the visits a cell needs are set by a pilot, not by habit. *Limits to state:* fixtures, simulated links, no phone. Ends with the plain-prose explanation for the owner.

### ORDERED-LIST-TRIAL-FIX (appended by ORDERED-LIST-TRIAL-REVIEW, 12-31)

*Plan.* From `docs/queue/ORDERED-LIST-TRIAL-REVIEW/findings.md`. Decided: the trial's protocol, rig, trees and flags unchanged; no new VOID rule. (1) B1: at c725, T-cubic and D-cubic only, cells FLICK, OPEN-SCROLL and SMALL, with f20 SMALL (T, TS, D) beside them; new rounds from 200, seeded and interleaved by `lab/order.mjs` as before, each cell until it has 6 non-VOID pairs; rows in their own file. Simplest first: nothing else runs in the container while a visit runs. Ruled out when T-cubic is VOID in more than one in four of its visits after 6 rounds: stop, name the relay's lateness, and write the controller check on FLICK as **not measured**, with the verdict provisional on it. (2) m1–m5 in place in the page, the rerun in a dated section; §5, the Result and the plain-prose paragraph changed only where a figure moves. Checked by: `against_today.py` on the new rows, its output committed; the page pushed before the first rerun row with the cells, the stop rule and the predictions (B1: D-cubic gains on T-cubic on FLICK). Limits as the trial's.

### ORDERED-LIST-TRIAL-FIX-REVIEW (appended by ORDERED-LIST-TRIAL-REVIEW, 12-31)

Blind, §Reviews: the addendum pushed before the rerun's first row; the new rows recomputed by the reviewer's own script; the stop rule applied as written; m1–m5 closed in the page's words. Ends "holds" or blocked for the owner.

### LIST-UNDER-WAY-LIMIT

*The owner, 12-30:* the design must not depend on the congestion controller. Today's page holds itself to four asks not yet landed; the list has no limit on what is **under way** (written and not acknowledged: in the QUIC send buffer, in the network's queue or on the link). They ask for four frames under way to be looked at first.
*Known (LIST-TWO-GAINS §7):* L limits only the unsent part, so where the controller fills a long network queue (Cubic on c725) L never binds and the list is one frame behind today. Four frames tie with today there and leave the link idle on small frames. quinn's send window at 2 MB gave the short queue's figures, but it is under one frame of the fixture.
*Question, one:* which limit on what is under way gives the reader the wait of a short network queue and keeps the link full, whatever the controller and the frame's size, with the least code? *Decides:* the spec's §4, and what ORDERED-LIST-LIMITS-BUILD builds.
*Plan.* (1) Theory first: how much must be under way for a full link, how much is only waiting, and what each candidate does at a jump, by frame size (50 KB, 0.25, 2 and 4.8 MB), rate and round trip. Candidates, none preferred: a count of frames; a count of bytes, fixed; bytes that follow the link's rate and shortest round trip; a limit the QUIC library already has; none, with L alone; any better one found.
Say for each what the server must measure or remember, whether it can be done without a patch, what happens when the rate falls or the round trip changes, and whether it duplicates or fights the controller. Quote the specifications and the library's documentation. (2) Then LIST-TWO-GAINS's model with the survivors, predictions pushed first: its gestures and links, under a Cubic-like and a short queue, with
the frame sizes above, plus a rate that drops to a fifth in the middle of a gesture and some loss. Report each stop's wait, the link's idle time and the bytes under way. (3) Name the simplest that is never behind today on a gesture and never idles the link; if none, say what each gives up. Ends with the plain-prose explanation for the owner, with one worked example of a jump under each.

### LIST-UNDER-WAY-LIMIT-FIX (appended by LIST-UNDER-WAY-LIMIT-REVIEW, 12-30)

*Plan.* Decided: a limit on what is under way beside L; open again: whether quinn's send window is it, as quinn-proto 0.11.19 counts it. Simplest first: (1) B1: the model's `Quic.room()` counting as 0.11.19 does (a written segment until it is acknowledged whole; the review's `quinn-count.patch` is a start, loss holes to add), the 0.11.19 quotes verbatim in §1; then two window arms in the page's grid: the frame written whole as `link.rs:305` writes it, and in pieces (`Bytes::slice`, the piece size from `window − piece ≥ R × (m + a)`, theory first, predictions pushed before the run); (2) B2: with that count, the size scan of `size-scan.md` (0.5–4 MB, `ACKDELAY` 0 and 25); (3) §4, §6, the Result, the owner's prose and the proposed `LIST-DESIGN` §2.5 and §4 lines restated from the rows; if no form keeps the link full, what each gives up; (4) m1: `docs/rig-limits.md`'s +17.8 % CPU per MB at 768 KB cited, its bearing labelled, CPU per MB through `--send-window-bytes` named as owed to the trial; m2: c725's 8 MB named the model's fitted window, quinn's own 10 MB; m3: one line on the earlier figures greped. Ruled out: a new kind of limit, or a quinn patch, before the pieces are run. Checked by: each number recomputed from the committed rows; a mutant of the segment count killed by the rows; the gate's repo steps by hand where its prerequisites stop it.

### LIST-UNDER-WAY-LIMIT-FIX-REVIEW (appended by LIST-UNDER-WAY-LIMIT-REVIEW, 12-30)

Blind, §Reviews: B1, B2 and m1–m3 closed by the findings' words, the count read against quinn-proto 0.11.19's source, the predictions pushed before the rows, the rows recomputed, nothing else changed. Ends "holds" or, the second round, blocked for the owner.

### LIST-MESSAGES-UNDER-OVERLOAD

*The owner, 12-30:* today's page has at most four asks in flight, so a slow server or network gets no more of them. A list sent at every gesture could mean more messages than today just when the server or the network is overloaded, and sending fewer requests is one of the reasons for the list. Is it a real problem? If so, does a cap on lists in flight solve it without a cost, or is there something better?
*Question, one:* under overload, what do the list's messages cost, against today's, and what is the least rule that keeps that harmless? *Decides:* the spec's §3 on when the page sends, and what ORDERED-LIST-LIMITS-BUILD builds.
*Plan.* (1) Read on `claude/ordered-list` and `claude/release-v0`: when a message is sent in each (each want, each paint, merged or not), its bytes, and what the server does for one: parsing, state, disk, frame bytes started. Count messages and bytes for each gesture from the rows kept on `claude/list-under-cubic` and `claude/list-losses-traced`. Keep apart the *number of messages* and the *work each commits the server to*.
(2) Theory, then a model or a loopback count where theory does not decide: a server short of CPU or disk; many sessions at once; a congested or lossy uplink, where messages share one reliable ordered stream and an old one lost holds back the newest; a long round trip. What waits behind what, and is a stale list ever acted on? (3) The ways, none preferred: nothing; one list in flight, the newest replacing the one that waits;
a cap of more; at most one for each painted frame, or for a time; only when the list says something the server would act on; another carrier for the message (a datagram, a stream each) with what it costs when lost; any better one found. For each: the messages sent, the delay added at a jump on r40, r150 and c725, what it needs back from the server, its code. A way that needs a new message from the server is weighed as such.
Ends "not a problem", with the numbers, or the one rule proposed; and the plain-prose explanation for the owner.

### LIST-MESSAGES-UNDER-OVERLOAD-FIX (appended by LIST-MESSAGES-UNDER-OVERLOAD-REVIEW, 12-30)

*Plan.* The page's verdict on the page side stands. Its rule for the server does not reach the newest list through the server's own channel. B1 of `docs/queue/LIST-MESSAGES-UNDER-OVERLOAD-REVIEW/findings.md`: with `probe.diff` applied, `channel-probe.diff` still writes frame 35 first. Decided: the rule has to get the newest list to the planner whatever waits ahead of it. Simplest first: (a) the reader task keeps lists out of the bounded channel, in a slot of one that replaces itself, with their order against the asks kept; (b) the reader replaces a list still waiting in the channel, rather than blocking behind it; (c) a larger channel, only to rule it out. A way is ruled out if it reorders a list against a `Fill` or a `Frame` read after it, or if it needs a new message on the wire. Checked by: `channel-probe.diff` made to assert that the first write after the slow serve is 95 or later; it must fail on `36a13101a6` and on `probe.diff` alone, and pass with the way chosen (a probe on a scratch tree, as the page's). `cargo test --lib` passes. Then §3, §4's last row, §5's spec text and build line, and the owner's paragraph state the rule that holds, corrected in place with a dated note. Also m1 to m3. No branch or PR: ORDERED-LIST-LIMITS-BUILD builds it.

### LIST-MESSAGES-UNDER-OVERLOAD-FIX-REVIEW (appended by LIST-MESSAGES-UNDER-OVERLOAD-REVIEW, 12-30)

Blind, §Reviews: B1 and m1–m3 closed by the findings' words, the asserting probe rerun on the way chosen and on its two mutants (`36a13101a6`, and `probe.diff` alone), nothing else on the page changed. Ends "holds" or, the second round, blocked for the owner.

### LIST-ONLY-MESSAGE

*The owner, 12-30:* the list was proposed to simplify the messages and all the code behind them, in the client and the server. `request_frame` kept beside it for lost frames is not that. *Question, one:* can the list be the only message that asks for frames, and what is the simplest way for the cases it does not cover today?
*Known (ORDERED-LIST-LEANER §1, §3):* the cases left are a frame whose bytes arrived and were lost on the page (a failed decode, a dead decoder, a refused kept copy, no store or a full one), an exact frame (`askExact`), and the WebSocket. The server keeps one bit a frame, since only it knows what is on its way.
*Plan, reading and theory.* (1) How often each case can happen and what the reader sees if nothing is asked again. (2) The ways, none preferred, and more if found: `request_frame` stays; the server forgets a frame once it is acknowledged, or once the page says so in some form it already sends; the list says it; the page avoids the case (keeps the bytes until the frame is safe, decodes them again); a new connection, which forgets everything;
the exact frame as an entry of the list, or as a frame number or address of its own. Per way: what is on the wire, what each side remembers, what can go wrong (a frame twice, a frame never), and the lines that go and come in the page, `ts/` and the server. (3) The end state for *nearby* and *on demand* with the simplest way: every message on the wire before and after, and the state each side holds, side by side.
Nothing is built. Ends with one proposal, what it gives up, and the plain-prose explanation for the owner.

### LIST-ONLY-MESSAGE-FIX (appended by LIST-ONLY-MESSAGE-REVIEW, 12-30)

*Plan, reading only.* Decided: the page's answer and proposal C′ stay; only what B1 and m1–m3 of
`docs/queue/LIST-ONLY-MESSAGE-REVIEW/findings.md` name changes, corrected in place with a dated note. (1) B1: row C, §3's
page row and §4 say the page keeps `landedHere` (a frame is named in `forget` once, when it is in it and wanted back, and
leaves it then) and hold no other set for `forget`. (2) m1: §1's table gains the exact decoder's loss (`replace` → `fail`
lost → the controller's ask again), needing `forget` under C′. (3) m2: the transport contract (`client/contract/`) and
`client/telemetry/wrap-session.ts` named in §2 *Others found* and §4. (4) m3: row C and *For the owner* say `forget`
restores the `again` field removed on 12-30, with the once-after-landing rule, and why it no longer doubles. Checked by:
each change cited to its line at `claude/ordered-list` `36a13101a6`; a diff of the page shows only these.

### LIST-ONLY-MESSAGE-FIX-REVIEW (appended by LIST-ONLY-MESSAGE-REVIEW, 12-30)

Blind, §Reviews: each of B1, m1–m3 closed against the code it cites, nothing else on the page changed. Ends "holds" or
blocked for the owner.

### ORDERED-LIST-LIMITS-BUILD

*Question, one:* does the branch hold the spec's promises with the limit on what is under way and the sending rule the two reviewed rows name? *Plan.* On `claude/ordered-list`, off by default as the rest: exactly what LIST-UNDER-WAY-LIMIT and LIST-MESSAGES-UNDER-OVERLOAD propose after their reviews, and no more; a row that ends "nothing needed" adds nothing. If one of them ends without one proposal, stop and say so.
Tests: the model test checks the limit after every write, with frames of 50 KB to 4.8 MB, and that the link is never idle while the list has frames; each new test mutated. Lines added and removed, product and test apart. Not timed.

### LIST-IN-THEORY

*The owner, 12-31:* they want the theory of today against the ordered list first; measurements support it, since an implementation or a rig can be wrong, and do not decide alone.
*Question, one:* by theory alone, where is the ordered list (`LIST-DESIGN/page.md`, newest draft) better than today, where worse, and what decides each? *Decides:* whether the design stands without the trial, and W's size (§4).
*Rule of evidence:* specifications, the QUIC library's documentation and source, our code as read, and arithmetic shown. No figure from our models, rows or trial supports a claim, and **ORDERED-LIST-TRIAL's rows are not opened**; the page is pushed before that trial ends if it can be.
*Plan.* (1) Each design as a small set of quantities (rate, round trip, acknowledgement delay, frame size, frames asked at once, L, W, the controller's window, the network queue): who paces, the page or the server, and what each of the page, the server and the controller is answerable for. Say plainly whether today's four asks are pacing, flow control or something else, by the specifications' words.
(2) A formula for each, today and the list: the wait at a jump; at a scroll that outruns the link; at a turn back; during the opening fill; the link's idle time; bytes never looked at; what one session, and a thousand, commit the server to; what is lost when the controller is Cubic, a BBR with a short queue, or a perfect one that keeps no queue. With the perfect one, is any limit still needed, and which?
(3) The same by link and frame: 5 to 1 000 Mbit/s, 10 to 200 ms, 50 KB to 5 MB; give the regions where each wins, ties or loses, not chosen cells. (4) W: the sizes that keep each link full against the wait they add, a fixed one against one set from what the server can read at no patch, and what happens on a fast long link. (5) What would refute each claim, as a prediction with its sign and size, for the trial's reader to check.
Then, last and apart, compare with LIST-TWO-GAINS and LIST-UNDER-WAY-LIMIT: each disagreement explained, by the theory's fault or the model's. Ends with the plain-prose explanation for the owner, one worked example in it.

### LIST-IN-THEORY-FIX (appended by LIST-IN-THEORY-REVIEW, 12-31)

*Plan, theory and reading only, the rule of evidence of LIST-IN-THEORY unchanged (no figure from a model, a row or the trial; ORDERED-LIST-TRIAL's rows not opened).* Decided: §1 to §5's formulas stand; only what the findings name changes, in place with a dated note. (1) B1: §7 and the owner's explanation say that by the theory the design fails spec §9 on the jump from rest while the window fills, by (F/2 + L) ÷ R on every link, that the finish rule was weighed against the baseline A9 corrects, and put the choice to the owner (accept the loss and amend §9, or let the newest list's first frame pass the frame being written there); gains kept with their scope. (2) B2: W derived from a stated bound (today's 10 MB, its memory and ceilings, or a smaller W with the budget named as the owner's); §4, §7, P5 and proposed line 3 follow. (3) m1: today's ceiling with whole-frame chunks (W_t − F to W_t) in §2.5, §4, `regions.py`. (4) m2: today's fill and the list at rest bounded by min(W, D·F), D an input; §2.6, §2.7, §2.8, §3's Cubic jump-from-rest row and A6. (5) m3, m4, m5 as written. Checked by: `regions.py` rerun and `regions.txt` pushed with it; each changed figure shown with its arithmetic; a diff of the page shows only these.

### LIST-IN-THEORY-FIX-REVIEW (appended by LIST-IN-THEORY-REVIEW, 12-31)

Blind, §Reviews: each of B1, B2, m1–m5 closed against its source, `regions.py` rerun, nothing else on the page changed. Ends "holds" or blocked for the owner.

### LIST-ON-A-LOSSY-UPLINK

*The owner, 12-31:* a lost old list that holds back the newest is a real problem; is there a counter or a generation? *Known (read):* there is none. Lists share one reliable, ordered stream, so the last to arrive is the newest. `LIST-MESSAGES-UNDER-OVERLOAD/page.md` §3 and §4 name the wait and two other carriers, without their chances or costs worked out; no run had a loss on the way up. The owner refuses a cap on lists in flight.
*Question, one:* how often, and for how long, does a reader wait because an older list was lost, and is there a carrier for the list whose gain is worth its code? *Decides:* the spec's §3.
*Plan, theory and reading.* (1) From RFC 9000 and 9002: what happens when the packet with an older list is lost, when the last one is, and when a burst of packets is; the wait in round trips and probe timeouts. (2) The chance for each gesture from the messages counted there, at 0.1, 1 and 3 % loss, single and in bursts, at 20 to 200 ms; and what the server writes from the older list meanwhile, a whole frame included. The same for today's asks.
(3) The ways, none preferred: as built; a stream for each list with a number; a datagram with a number, and what repeats the last one; the older list's stream reset once a newer is sent; the list repeated once after a gesture; better ones found. Quote what the WebTransport specification and Chromium allow. For each: the wait left, what is new on the wire, the state and the lines on both sides, and what the WebSocket does. Why the wire's earlier `generation` was removed (`docs/adr/reject-server-cancel.md`) and whether that reason holds here.
Ends "as built", with the numbers, or one way proposed; and the plain-prose explanation for the owner.

### LIST-ON-A-LOSSY-UPLINK-FIX (appended by LIST-ON-A-LOSSY-UPLINK-REVIEW, 12-31)

*Plan, theory and reading only, the rule of evidence of LIST-ON-A-LOSSY-UPLINK unchanged (no new run).* Decided: §1's recovery model and §4's ways stand; only what the findings name changes, in place with a dated note. (1) B1: §2 to §5 and the owner's explanation compare the list with today's asks per gesture and link, mean and tail, the c725 rows included; the Answer's "the same wait" says it comes more often on flicks and bursts; the verdict is weighed against spec §9 ("no gesture on any link is slower than today beyond the spread between rounds") and ends "as built" with why the excess is inside §9 or put to the owner to accept, or the stream per list proposed. (2) m1: §1's ACK rate from quiche's decimation and `held.py`'s busy constant from it; `held.py` rerun, its outputs pushed with it, every moved figure shown. (3) m2: §4's Chromium reading without `waitUntilAvailable`, the rejection path and the wtransport clause in the stream-per-list row. (4) m3: a dated correction line under `LIST-MESSAGES-UNDER-OVERLOAD/page.md` §3's 9/8 sentence. (5) m4 as written. Checked by: `held.py`'s outputs equal to a rerun; a diff of the page shows only these.

### LIST-ON-A-LOSSY-UPLINK-FIX-REVIEW (appended by LIST-ON-A-LOSSY-UPLINK-REVIEW, 12-31)

Blind, §Reviews: each of B1, m1–m4 closed against its source, `held.py` rerun, nothing else on the page changed. Ends "holds" or blocked for the owner.

### LIST-SIMPLEST-SERVER

*The owner, 12-31:* they have not accepted that the server remembers what it has sent, nor the field `forget` (LIST-ONLY-MESSAGE). The loop they describe: one place for the newest list, each arrival replacing what is there; what is already being written gets sent; once there is room the newest list starts to be written; repeat. They ask what is built instead, whether it is correct, efficient, and how it scales.
*Question, one:* if the list is the only message that asks for frames, what is the least the server must hold for the promises of `LIST-DESIGN/page.md` §2, and is the owner's loop, as described, enough? *Decides:* the spec's §4 and what replaces `asks.rs`, `written` and `forget`.
*Plan, theory and reading, on `claude/ordered-list`.* (1) The owner's loop with no memory of what was sent: what goes wrong, in which gestures, with how many bytes and seconds, by frame size, rate and round trip, as formulas. Is there a way for the *page* alone to avoid it, and what does that cost?
(2) What the server could hold, none preferred, and better ones if found: nothing; the frames written in this connection; only those written and not acknowledged; those until a list leaves them out, with or without the acknowledgement; only what is in its own or the QUIC library's buffers; the page saying what it has received instead of what it lacks. For each: its size, who sets and clears it, how each goes wrong (a frame twice, **a frame never**), what a frame lost on the page after it arrived needs, whether anything new is on the wire, and the lines.
Work each through these orders of events: the list leaves before the frame is seen by the page's code; a list replaced in the server before it is read; a frame left out, then wanted again while on its way; a frame received and lost at once; a new connection. (3) The place for the newest list: a single slot against today's queue of eight with the list beside it (tokio's `watch` or an equivalent, quoted); what else still uses the queue once the list is the only message.
(4) Correct: each promise argued from the loop's steps. Efficient: work and memory for each list and each frame. Scale: 1, 100 and 1 000 sessions, series of 50 to 5 000 frames. (5) One proposal, as the whole loop in at most twenty lines of pseudocode, against the build line by line: what goes, what comes. Nothing is built. Ends with the plain-prose explanation for the owner, with one flick followed step by step.

### LIST-SIMPLEST-SERVER-FIX (appended by LIST-SIMPLEST-SERVER-REVIEW, 12-31)

*Plan, reading and arithmetic only.* Decided: the page's answer and proposal 3a stay; only what B1 and m1–m7 of
`docs/queue/LIST-SIMPLEST-SERVER-REVIEW/findings.md` name changes, corrected in place with a dated note. (1) B1: a lines
column in §2.1 for ways 0, 1, 2, 3a, 3b and 7 at least, server and page, about, by function at `claude/ordered-list`
`2b7c5af0da` as §5 counts 3a; §5 and *For the owner* restate the choice with 3a's and 7's lines. (2) m1: "1 to 5 frames"
wherever "1 to 4" stands, the Result included. (3) m2: §1's c725 cell made consistent with ⌈B ÷ S⌉. (4) m3: the
pseudocode's page sends the list as today, when the want changes but by landing. (5) m4: proposed lines for spec §2.1 and
for §4's `asks.rs` count. (6) m5: the no-fix sentence cites the build with `request_frame`. (7) m6: way 6's cell corrected
or argued. (8) m7: 3b's and way 2's never-come counts labelled as the model's ack order, RFC 9000 §13.2 quoted. Checked by:
the model's rows unchanged (no rerun needed but for a new count); a diff of the page shows only these.

### LIST-SIMPLEST-SERVER-FIX-REVIEW (appended by LIST-SIMPLEST-SERVER-REVIEW, 12-31)

Blind, §Reviews: each of B1, m1–m7 closed against the code, rows or source it cites, the line counts redone by function,
nothing else on the page changed. Ends "holds" or blocked for the owner.

### LIST-LIMIT-AND-CONTROLLER

*The owner, 12-31:* W, the limit on what is under way (`LIST-DESIGN/page.md` §4), is sized to keep the link full even when acknowledgements come late. Does that fight the congestion controller's job, keeping the network's queue short included?
*Question, one:* with a fixed W and L beside each controller, who decides what is under way at each moment, and does one ever undo the other's work? *Decides:* whether W stays, its size, and what the spec may promise about the network queue.
*Plan, theory and reading; a model only where theory does not decide.* (1) From the specifications (RFC 9002, RFC 9438, the BBR drafts) and quinn's source: what each of Cubic, `cubic-restart`, quinn's BBR, `bbr-bound` and BBRv3 does when the sender is held by W or by L and not by the window: when it counts as application-limited, how its window or its rate estimate moves then and after, pacing included, and in a quiet read.
(2) The three regions, as formulas: W under what the link needs, between that and the controller's window, and above it. In each, who binds, the network queue left, the link's idle time. Say plainly on which links W keeps the queue short, and on which it does not (a slow link with a deep queue, where 4 MB is seconds). (3) Late acknowledgements: the 25 ms, acknowledgements thinned or compressed by a radio, a loss (quinn frees a piece only once it is acknowledged whole).
(4) Rate falls and rises, a longer round trip, two sessions on one link. (5) Without W, with L alone, what is lost and under which controller. (6) W at 2, 4 and 10 MB and one better way if found, side by side. Ends with one proposal and the plain-prose explanation for the owner.

### BBR-HELD-STARTUP-FIX (appended by LIST-LIMIT-AND-CONTROLLER, 12-31)

*Found (read and model, 12-31):* `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` §1.2: when W holds the sender, quinn's BBR (the default, and `bbr-bound`'s inner) counts every acknowledgement as application-limited, so `check_if_full_bw_reached` never lets it leave Startup, and Startup's `self.cwnd += bytes_acked` (`congestion/bbr/mod.rs:309`, its guard compares a gain with bytes) grows the window without end; losses do not shrink it there. W is then the only limit (model: c725 at 2 MiB, 63 MB of window, 11 % loss at near-short).
*Plan, simplest first.* (1) A patch beside quinn-proto's two (`patches/`, `patched/quinn-proto/build.rs`): Startup grows the window only on acknowledgements not application-limited, as RFC 9002 §7.8 asks; `on_end_acks` has the flag. Nothing else of BBR changes. (2) Only if (1)'s test cannot run in the gate: the same rule as a wrapper over the public `Controller` trait in `server/src/transport/`, as `loss_bound.rs` is. Ruled out: changing W, or a W that follows the window (the owner, 12-31).
*Checked by:* a test that fails without the change (held Startup: application-limited acknowledgements grow no window), mutated; `wsim.rs` of LIST-LIMIT-AND-CONTROLLER rerun with the patch, interleaved with the unpatched crate, on its seven links: held Startup gone at c725 2 MiB, and no link's queue, loss or use worse by more than the unpatched run's spread. Rows to `docs/queue/BBR-HELD-STARTUP-FIX/` on the ledger. Fixtures and limits as that page's §0; no time is a reader's. Ends with the plain-prose explanation for the owner.

*Note (LIST-LIMIT-AND-CONTROLLER-REVIEW, 12-31):* the premise is not what the model does: `docs/queue/LIST-LIMIT-AND-CONTROLLER-REVIEW/findings.md` B1. With a mode trace, quinn's BBR leaves Startup through its first-acknowledgement ProbeRtt before W binds, on every link named, and its window grows in ProbeBw through `max_ack_height`; a Startup-only patch changes nothing there. Read B1 before building; LIST-LIMIT-AND-CONTROLLER-FIX replaces this premise or withdraws the row.

*Premise replaced (LIST-LIMIT-AND-CONTROLLER-FIX, 12-31; the row was done, PR 1107):* the mode trace (`docs/queue/LIST-LIMIT-AND-CONTROLLER/modes.tsv`, `modes.txt`) shows held Startup on one run of the model's 80 BBR session-runs: two sessions on slow-deep (5 Mbit/s, 40 ms, B 2 MB), W 2 MiB, the second session, in Startup from 0.27 s, held by W from 4.49 s, still in Startup at 10 s with a 5.4 MB window. The patch moves that run alone (window peak 5 431 → 3 307 kB, `BBR-HELD-STARTUP-FIX/compare.txt`) and is kept: it is RFC 9002 §7.8's rule, and its loopback test shows held Startup on quinn's stack. The growth on every other link is the bandwidth sample's, not Startup's: BBR-BANDWIDTH-SAMPLE-FIX.

### BBR-HELD-STARTUP-FIX-REVIEW (appended by LIST-LIMIT-AND-CONTROLLER, 12-31)

Blind, §Reviews, by a session that wrote neither LIST-LIMIT-AND-CONTROLLER nor the fix: the patch read against `congestion/bbr/mod.rs` and RFC 9002 §7.8, the test mutated again, the model's rows recomputed from `wsim.rs`. Ends "holds" or fix rows; not merged.
*Re-pointed (LIST-LIMIT-AND-CONTROLLER-FIX, 12-31):* the model's held Startup is slow-deep-two at 2 MiB, session s1 (`LIST-LIMIT-AND-CONTROLLER/modes.tsv`), not c725; check the patch there, with the trace (`WSIM_MODES=1`, `run.sh`).


### BBR-HELD-STARTUP-FIX-2 (appended by BBR-HELD-STARTUP-FIX-REVIEW, 12-31)

*Withdrawn 2026-12-31, both rows taken out of the table; nothing had started:* the owner does not want edge cases served, and this one shows on 1 of 80 modelled runs, a second session on a slow link already queued, where the network sees no difference. PR 1107 stays a draft. BBR-BANDWIDTH-SAMPLE-FIX, which every link meets, goes on.

*Plan, simplest first.* On `claude/bbr-held-startup` (PR #1107), from `docs/queue/BBR-HELD-STARTUP-FIX-REVIEW/findings.md`. (1) B1: `bbr_held_in_startup_by_the_send_window_grows_no_window` asserts `cwnd == initial` in place of `cwnd < 2 * initial`, the claim its doc comment already makes; nothing else in the test changes. (2) m1, m2: `docs/transport/evidence/bbr-held-startup.md` §3 corrected in place (one moved row is session s0), and §3, §4 and the Decided line of `docs/transport/design.md` say, from the review's mode trace (`rows.tsv`), that at slow-deep-two W 2 MiB s1 BBR stays in Startup while W holds in both arms, the patch keeping its window flat at 3 307 kB (5 431 kB growing without), queue, loss and use unchanged. Ruled out: changing the patch, W, or a W that follows the window (the owner, 12-31).
*Checked by:* the review's surviving mutant (`mutants.txt`, gate on the first disjunct only) killed by the new assertion, the inverted gate still killed, the fix as pushed passing, each run named; gate or its named steps green.

### BBR-HELD-STARTUP-FIX-2-REVIEW (appended by BBR-HELD-STARTUP-FIX-REVIEW, 12-31)

Blind, §Reviews, by a session that wrote none of BBR-HELD-STARTUP-FIX, its review or the fix: both mutants redone, the evidence's new lines checked against `BBR-HELD-STARTUP-FIX-REVIEW/rows.tsv`. Ends "holds" or fix rows; not merged.

### LIST-LIMIT-AND-CONTROLLER-FIX (appended by LIST-LIMIT-AND-CONTROLLER-REVIEW, 12-31)

*Plan, simplest first.* (1) `wsim.rs` with `LIST-LIMIT-AND-CONTROLLER-REVIEW/bbr-trace.patch` (or its equal): BBR's mode, `is_at_full_bandwidth`, gain × BDP and `max_ack_height` per run, rows beside the page. (2) The page corrected in place, §2 of `docs/adr/disk-access.md` as the model: §1.2's BBR row and paragraph, §4, §6's table row and better way, the Proposal, the Verdict and the owner's prose, saying what bounds quinn's BBR in the model with W and without, and whether held Startup is shown on any link (theory if not). (3) §0's "distrusted" settled against B1's theory (quinn's `on_ack` per packet halves the ack rate), or kept with its reason. (4) m1–m5. (5) BBR-HELD-STARTUP-FIX: its brief re-pointed to the mechanism the trace shows, with that row's review, or the row withdrawn in this file with the reason; if it has pushed a patch, say what that patch changes in the traced model. Ruled out: changing W, or a W that follows the window (the owner, 12-31). *Checked by:* the trace rows reproduce from the committed files; every BBR figure on the page names its mode. Fixtures and limits as the page's §0. Ends with the plain-prose explanation for the owner.

### LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW (appended by LIST-LIMIT-AND-CONTROLLER-REVIEW, 12-31)

Blind, §Reviews, by a session that wrote neither LIST-LIMIT-AND-CONTROLLER nor its fix: B1 and m1–m5 closed, the trace rows recomputed, nothing else on the page changed but what they move. Ends "holds" or blocked for the owner.
### BBR-BANDWIDTH-SAMPLE-FIX (appended by LIST-LIMIT-AND-CONTROLLER-FIX, 12-31)

*Found (read and model, 12-31):* `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` §1.2. quinn's `BandwidthEstimation::on_ack` (`congestion/bbr/bw_estimation.rs`) takes an ack rate per packet: that packet's bytes ÷ the time since the previous `on_ack`. quinn calls `on_ack` once per packet an ACK frame covers, all with one `now` (`connection/mod.rs` 1529, 1620), so the frame's first packet reads one packet ÷ the gap between frames and the rest read 0. The estimate is about R ÷ k with k packets a frame (model: R/2 on every link at every 2, 10.3 of 103 Mbit/s at every 10, 0.5 Mbit/s = a packet per 20 ms when frames come every 20 ms). Acknowledgements then outrun the estimate, `update_ack_aggregation_bytes` never resets its epoch, `max_ack_height` grows at about R − R/k, and in ProbeBw and Drain the window target is gain × BDP + `max_ack_height` (63 MB at c725 by 10 s, with W or without).
*Plan, simplest first.* (1) A patch beside quinn-proto's others (`patches/`, `patched/quinn-proto/build.rs`): the ack rate taken once per ACK frame, the bytes the frame acknowledged ÷ the time since the previous frame, in `BandwidthEstimation` (packets of one frame share `now`). Nothing else of BBR changes. (2) Only if (1) leaves the ack height growing in the model: a delivery-rate sample per packet as draft-ietf-ccwg-bbr-07 describes it, quoted with its section. Ruled out: changing W, or a W that follows the window (the owner, 12-31); gating ProbeBw's growth on the application-limited flag (`BBR-HELD-STARTUP-FIX/exploratory_probebw_gated_regions.tsv`: 99 of 320 BBR rows move, both ways).
*Checked by:* a test that fails without the change (ACK frames of 2 packets at a steady rate: the estimate within 10 % of that rate), mutated; `wsim.rs` with `bbr-modes.patch` (LIST-LIMIT-AND-CONTROLLER's `run.sh`, `WSIM_MODES=1`), published and patched crates interleaved, all 416 rows and 208 mode rows side by side: the estimate per link, the ack height, the window and its mode, and the queue, loss and use per row; say which rows get worse. Fixtures and limits as that page's §0 (the model's receiver, not Chromium's; MTU 1 200); no time is a reader's. Ends with the plain-prose explanation for the owner.

### BBR-BANDWIDTH-SAMPLE-FIX-REVIEW (appended by LIST-LIMIT-AND-CONTROLLER-FIX, 12-31)

Blind, §Reviews, by a session that wrote neither LIST-LIMIT-AND-CONTROLLER-FIX nor the fix: the patch read against `bw_estimation.rs` and `connection/mod.rs`, the test mutated again, the model's rows recomputed. Ends "holds" or fix rows; not merged.

### BBR-BANDWIDTH-SAMPLE-FIX-2 (appended by BBR-BANDWIDTH-SAMPLE-FIX-REVIEW, 12-31)

*Found:* B1 and B2 of `docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-REVIEW/findings.md`. `min(send_rate, ·)` does not bound the per-frame ack rate when sends share a `now` (a GSO batch, `connection/mod.rs` 934–937; the model's pacer burst, `wsim.rs` 234): with frames released in bunches the patched estimate reads 20× the link, the published 10× (`compressed_acks.txt`, a unit stand-in). The test passes an overestimating mutant (`mutants.txt`, M3).
*Plan, simplest first.* On `claude/bbr-bandwidth-sample`, in the same patch. (1) The frame's interval taken as the larger of the ack interval (as now) and the send interval: the newest acknowledged packet's `sent` (already passed to `on_ack`, unused) less that of the previous frame's newest; quote draft-ietf-ccwg-bbr's delivery-rate interval with its section. Nothing else of BBR changes. (2) Only if (1) leaves the probe above the link by 10 %: the draft's per-packet delivery-rate sample, quoted. (3) The test sends the two packets of a frame at one `now` (`bw_estimation_paired_sends.rs`), and a second test is the review's probe (`compressed_acks_probe.rs`): within 10 % of the link. (4) The evidence's §1 risk line and m1 corrected in place. Ruled out: changing W; the send rate's own computation (it is quinn's, untouched).
*Checked by:* both tests failing on the published update and on M3, mutated again and named; `wsim.rs` with a receiver that releases frames in bunches added beside the even ones, the published, per-frame and (1) arms interleaved, all rows side by side, the estimate per link against its rate; say which rows get worse. Fixtures as BBR-BANDWIDTH-SAMPLE-FIX's (the model's receiver, MTU 1 200); no time is a reader's. Ends with the plain-prose explanation for the owner.

### BBR-BANDWIDTH-SAMPLE-FIX-2-REVIEW (appended by BBR-BANDWIDTH-SAMPLE-FIX-REVIEW, 12-31)

Blind, §Reviews, by a session that wrote none of BBR-BANDWIDTH-SAMPLE-FIX, its review or the fix: the interval read against `bw_estimation.rs` and the draft's section, both tests mutated again, the model's rows recomputed. Ends "holds" or blocked for the owner; not merged.

### LINK-DATA-AUDIT

*The owner, 12-31:* the design's limits are sized from `docs/transport/link-conditions.md` (Ookla's open tiles, M-Lab's NDT and papers). Is that data reliable, recent, and valid for us? Then act on the answer.
*Question, one:* which figures of §Link profiles may size a design for our readers, with what correction? *Decides:* the target links, W's size (`LIST-DESIGN/page.md` §4) and the lab's links.
*Plan.* (1) For each source in use: who measured, when, how, what it leaves out, its publisher's own warnings quoted; pins checked, the summary scripts rerun on the pinned files. (2) *Valid for us:* a phone or a workstation reading images over one connection from one server, often far away, for minutes, not a short test with many connections to a near server. What each figure overstates or understates, and by how much where a source says so. Medians of tiles are not a spread of readers; the 90th percentile of the rate and that of the round trip are not the same link: is a joint figure to be had?
(3) *Recent and better:* search for sources newer or closer to us (regulators, M-Lab's later data, crowdsourced studies, academic measurements of loaded latency, loss and one-flow rate), Latin America and Spain apart if data exists. Take only those with a method and a date. (4) Rebuild the profiles: rate, idle and loaded round trip, loss, queue, by link kind, each with its confidence, and "not known" where it is. (5) *Act:* correct the page in place on the branch; list every place that uses a changed figure (the spec's W table, the lab's r40, r150, c725 and fast link, `controllers.md`, `links-and-needs.md`), with the new value; append a fix row for each that would change a decision.
No figure from our own devices or sites goes into the page. Ends with the plain-prose explanation for the owner.

### LIST-NEVER-TWICE

*The owner, 12-31:* LIST-SIMPLEST-SERVER proposes a mark on each entry of the list in its place; it still sends a frame twice when the reader jumps away and back while the frame is on its way. That is not good enough yet; more rounds are needed. They want few messages, little state, and the loop they described.
*Question, one:* what is the simplest design, page and server together, in which no frame is sent twice while on its way and none is ever missing? *Decides:* the spec's §4 and what ORDERED-LIST-ONLY-BUILD builds.
*Known (`LIST-SIMPLEST-SERVER/page.md` §2, reviewed):* a server that reads only writes, lists and acknowledgements cannot tell "left out and back" from "landed and lost". So look at what the page may do differently, not only at the server. *Plan.*
(1) How often each event happens and its cost: a jump away and back within a frame's trip; a frame lost after landing, by cause (`LIST-ONLY-MESSAGE/page.md` §1). Can a cause be removed at its root, so that a landed frame is never needed again on the same connection (its compressed bytes kept until it is decoded and stored; a device with no store told apart)?
(2) The ways, none preferred, and better ones if found: the page goes on naming a frame that may be on its way, at the end of its list, until it lands; the same only once its first bytes have come; the marks cleared only with the acknowledgement; every frame written remembered and a lost one asked on a new connection, or by a field, or by two lists; a count; the page never needing a landed frame again. For each: twice, never, bytes nobody wanted, messages, fields, state on each side, lines, the WebSocket.
(3) Prove the survivors: write the page's and the server's rules as a small state machine and check **every** order of events exhaustively for a few frames and lists (a lost, late or replaced list; a landing; a loss; an eviction; a reconnection), not random runs only; then LIST-TWO-GAINS's model for bytes and waits, AWAY-BACK included. Put each known fault back and see it caught.
(4) One proposal, or two if the choice is the owner's, each as at most twenty lines of pseudocode. If nothing gives both without a field, say so with the smallest field. Nothing is built in the product. Ends with the plain-prose explanation for the owner, with the jump away and back followed step by step.

### LIST-NEVER-TWICE-FIX (appended by LIST-NEVER-TWICE-REVIEW, 12-31)

*Plan, a checker run and the page.* Decided: the answer, proposals A (`forget`) and B (a new connection) and the
recommendation stay; only what B1, B2 and m1–m3 of `docs/queue/LIST-NEVER-TWICE-REVIEW/findings.md` name changes,
corrected in place with a dated note. (1) B1: `check/orders.py` gets the cut event (a frame on its way that never lands)
and both pages' rule for it, from the review's `orders_rev.py`; A's and B's pseudocode, §1's table row and §2's state
column treat a frame failed on its way as had. (2) B2: A's page keeps the frames let go since their last `forget` and
names those the list names, once each; the checker's 7′ becomes that rule, the "every listed frame once had" reading kept
as a fault put back. (3) m1–m3 as written. Checked by: `results.txt` and `results-wider.txt` rerun with `CUT=1`, the new
counts in §3's table; a diff of the page shows only these. Simplest form: two lines of the page's rules, no new field.

### LIST-NEVER-TWICE-FIX-REVIEW (appended by LIST-NEVER-TWICE-REVIEW, 12-31)

Blind, §Reviews: the checker rerun, both fixes caught by their faults put back, the pseudocode still under twenty lines,
nothing else on the page changed. Ends "holds" or blocked for the owner.

### LIST-A-STREAM-EACH

*The owner, 12-31:* evaluate by theory and by a run whether a stream for each list makes a difference on an uplink that loses packets. The design keeps the one ordered stream meanwhile. *Known:* `LIST-ON-A-LOSSY-UPLINK/page.md`, reviewed: the theory and a replay of send times; no run ever lost a packet on the way up.
*Question, one:* on a real QUIC connection with loss on the uplink, how much later is the stop's frame with one ordered stream than with a stream for each list, against today's asks? *Decides:* whether the carrier changes.
*Plan.* (1) Gather the theory's predictions, per gesture, link and loss, with sign and size, and push them before any counted run. (2) Build the carrier on the branch behind a lab switch, off by default: a unidirectional stream for each list, the newest told by QUIC's stream number, what Chromium does when no stream is free handled; tests, each mutated. (3) Check first that the relay loses packets on the way up alone, and that a lost list does hold back the next (an intervention: drop that one packet).
(4) Arms interleaved and seeded: today's asks, the list on one stream, the list on a stream each. Uplink loss 0, 0.1, 1 and 3 %, single and in bursts; FLICK, BURST, TURN-CLOCK and JUMPS; frames of 50 KB and 2 MB; r40, r150 and c725. A pilot sets the visits. Report how often the last list is late, by how much, and what the reader waits, the distribution and not the mean alone. (5) Against the theory: each disagreement explained. Limits stated: a relay, no phone. Ends with the plain-prose explanation for the owner.

### LIST-STREAM-EACH-SLOWER-CAUSE (appended by LIST-A-STREAM-EACH, 12-31)

*Plan.* Decided: what a stream for each list costs the reader when its own list is on time. *Seen*
(`docs/transport/evidence/list-a-stream-each.md` §3 on `claude/list-a-stream-each`): FLICK r40 3 %, S's stop p50 1626 ms
against L's 1515 (9 visits each, 8 of S's above L's slowest, one held); BURST c725 3 %, 3 of 8 S stops a frame late with
no hold, L 1 of 8; r40 at 0 %, the same. Options, simplest first: (1) chance in the frame in hand: rerun the two cells
interleaved, 12 rounds, the server's frame begins logged (`RUST_LOG` with the planner's target), and read which frame was
in hand at the stop's list; (2) the older lists' resends, read late and dropped, change what the server writes between
(read `read_lists` against the `list read` lines and the begins); (3) Chromium's stream credit (`MAX_STREAMS`) or the
10 ms retry under loss (count rejected opens in the page). Checked by one visit that shows the cause, and, if the carrier
is at fault, its fix timed interleaved against its parent. Rig: `FX=target/fx lab/want-message/stream-each.sh` and
`against-today.mjs` as there (`LOSS=3`, `ARMS=D,DS`).

### LIST-STREAM-EACH-SLOWER-CAUSE-REVIEW (appended by LIST-A-STREAM-EACH, 12-31)

Blind, §Reviews: the cause reproduced on one visit from the rows and the rig named; a fix, if any, timed interleaved against its parent.

### RESTART-AFTER-IDLE-FIX (appended by LIST-STREAM-EACH-SLOWER-CAUSE, 12-31)

*Plan.* Decided: whether the server's first flight after an idle can stay inside the path's queue. *Seen*
(`docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md` §3 on the ledger): FLICK r40 3 %, after the ~4 s idle before the
gesture, `bbr-bound`'s first flight fills r40's 170-packet down queue to within 2–23 packets with the list on one stream
and over it in 5 of 21 visits (21 of 21 with a stream each); a drop in the stop frame's last 300 ms made the stop 80–270
ms late in 15 of 17 visits, none without. Today's asks overflow there too (TS 3 of 9 in `stream-each.jsonl`). Options,
simplest first: (1) read whether quinn's BBR (`BbrConfig`, a port of quiche's BBRv1) restarts from idle as BBR specifies
(pacing at the estimated rate, the window not released at once) and whether `loss_bound.rs` bypasses it; (2) on an idle
longer than an srtt, start the flight at the pacing rate of the bandwidth estimate (BBR's restart from idle), in
`loss_bound.rs`; (3) cap the window after an idle (RFC 7661). The simplest that gives the behaviour, removing what it
replaces. Checked: FLICK r40 at 3 % and 0 %, arms D and DS, against the parent, interleaved, 12 rounds: no overflow in the
400 ms after the restart and no stop later; c725 FLICK and JUMPS unchanged; tests mutated. Rig and diagnostics as the page
names (`diagnostic.patch`).

### RESTART-AFTER-IDLE-FIX-REVIEW (appended by LIST-STREAM-EACH-SLOWER-CAUSE, 12-31)

Blind, §Reviews: the overflow after the idle reproduced on the parent from the rig named and gone on the fix; the fix
timed interleaved against its parent.

### RESTART-AFTER-IDLE-FIX-2 (appended by RESTART-AFTER-IDLE-FIX-REVIEW, 01-01)

*Plan.* From `docs/queue/RESTART-AFTER-IDLE-FIX-REVIEW/findings.md`. Decided: whether a restart that paces one round and
then lets go keeps the first flight after an idle inside r40's queue without the slow restarts. On
`claude/restart-after-idle`, first: B2, `run.sh`'s paths from the environment; B1, the evidence's §4, §5 and owner
paragraph corrected in place as `docs/adr/disk-access.md` §2 does (overflow 2 of 80 on the fix, not gone). Then,
simplest first, each removing what it replaces: (1) BBR's restart held one round: the rate's cap (no BBR-window floor)
only for the round begun at the restart, then the cap held before it restored; `growth_linear` removed, and the BDP
term if it never binds (m2's M12); (2) if (1) refills the queue when it lets go, the cap from the largest in-flight a
clean round reached before the idle, held one round; (3) RFC 7661's cap. Tests pin m2's M9 and M10. Checked: r40 FLICK
0 % and 3 %, D and DS, against the parent `65bd28db8d`, interleaved, 12 fresh rounds by the branch's `run.sh`: no
overflow in the 400 ms after the restart, no fix visit under the parent's fewest packets in those 400 ms (535), late
stops not more than the parent's; c725 FLICK and JUMPS at 3 %, 6 rounds, unchanged; tests mutated; CI green on PR 1113.
Rig and readers: the branch's, and the review's `read.py`. What it gives a reader (theory): on a 20 Mbit/s link with a
170-packet queue, fewer stops a recovery (~100–270 ms) late after a pause; nil elsewhere.

### RESTART-AFTER-IDLE-FIX-2-REVIEW (appended by RESTART-AFTER-IDLE-FIX-REVIEW, 01-01)

Blind, §Reviews: the overflow and the slow restart counted from the new rows by a reader of the reviewer's own; the
fix timed interleaved against its parent on fresh seeds; mutants redone; CI read. Ends "holds" or blocked for the owner.

### LIST-A-STREAM-EACH-FIX (appended by LIST-A-STREAM-EACH-REVIEW, 12-31)

*Plan.* From `docs/queue/LIST-A-STREAM-EACH-REVIEW/findings.md`. Decided: the server-side claim (a lost list holds the
next on one stream, not on a stream each) holds on fresh seeds; the reader's tail does not yet (2 of 27 against 0 of 27
frame-late stops on own seeds; 3 of the 5 are one-seed rounds). On `claude/list-a-stream-each`, after the cause row's
fix if any, simplest first: (1) `client/transport/ts/manifest.sha256` repinned, and `docs/lines/transport.md` given this review's line to the rebuilt `dist/session.js`;
(2) `sendList` takes the waiting list after the open resolves, so only the newest is sent, as `docs/WIRE.md` says
(`aSlowOpenIsNeverOvertaken` then wants `uni:3`; mutated); (3) corrected in place, as `docs/adr/disk-access.md` §2
does, in the evidence page and `page.md`: TWO's L holds 88–116 ms from the second list's own write; r40 0 % L n = 4;
the verdict's tail condition and the owner paragraph's "5 of 40" restated as one-seed-dependent; (4) a pre-registered
section, pushed before its first visit: FLICK c725 at 1 % and 3 %, L and S only, 24 rounds each, every round its own
seed, the same for both arms, interleaved; predicted (theory, from §4's holds): L a frame late on 10–15 % of flicks, S
on ~0; refuted if L's frame-late share is not above S's by one-sided Fisher p < 0.05 over the 48 visits of each arm;
then §6 restated with every figure's run named. Rig as there (`FX=target/fx lab/want-message/stream-each.sh`).
Checked by: `recount.py` from the review run on the new rows; the gate's pin step; tests and the one new mutant.

### LIST-A-STREAM-EACH-FIX-REVIEW (appended by LIST-A-STREAM-EACH-REVIEW, 12-31)

Blind, §Reviews: the section pushed before its rows; the tail recomputed from the new rows by a script of the
reviewer's own; the pin and the newest-only open checked by the gate's steps and a mutant. Ends "holds" or fix rows.

### ORDERED-LIST-ONLY-BUILD

*The owner, 12-31:* the new version has lists only: no queue for asks, one place for the newest list. The two kinds of message live side by side in `claude/ordered-list` only because today's asks were kept there to be compared. *Question, one:* does the design hold with the list as the only message that asks for frames?
*Settled for this branch, 2026-12-31 (the coordinator, so that it does not stop; the owner may still change either):* what the server remembers and a lost frame are LIST-NEVER-TWICE §5's **A**, `forget`, kept in as few places as it allows so that it can be taken out; W is 4 MiB, a setting. LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW ended blocked on the wording of one claim, applied to the page the same day; the proposal did not move.
*Plan.* On its own branch: the server keeps the one place for the newest list and the loop of `LIST-DESIGN/page.md` §4; what it remembers, and what a lost frame does, is exactly LIST-NEVER-TWICE's reviewed proposal, and W is LIST-LIMIT-AND-CONTROLLER's. `request_frame`, `stream_frames`, `end_stream`, the channel of eight, `asks.rs`, the server's fill and the page's four asks and runs go. The exact frame is an entry of the list and the opening ask a first list, as `LIST-ONLY-MESSAGE/page.md` §4.
The page and server ship together, so nothing of today's wire is kept for older pages. *Wider* and *whole series* are not offered **on this branch**: their place in the release is still open, and nothing about them is decided here. The WebSocket speaks the same list. Tests: the promises' model test over the new loop, LIST-NEVER-TWICE's orders of events as tests, each mutated; the exact press checked. Lines removed and added, product and test apart, and what the lab and the WASM client need to follow. Not timed. Never merged by the row.

### WIDER-AND-WHOLE-REMOVAL

*The owner, 12-31:* decided: *wider* and *whole series* go. *Question, one:* is the release without them, and nothing else changed? *Plan.* On the draft's branch (`88cd87ac9`, reviewed: complete), brought to the release's tip by a merge, never a rebase: close m1 to m3 of `docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT-REVIEW/findings.md` (the cached frame inside a group that fails its decode gets its test back, mutated; the two documents that still name the keep part; `toCache`).
A saved or linked `?preset=wider` or `whole` opens as *nearby* without an error, or say why not. What the two gave and what is lost goes in one line where the settings are documented, with a link to the evidence, which stays. PR 1102's "never merge" words replaced by the owner's decision; it stays a draft until the review. The gate on the branch, read. *Merging:* the coordinator, by the owner's word of 12-31, once the review says ready. Say which files it shares with `claude/ordered-list-only`.

### LINKS-BY-WHERE-THE-SERVER-IS

*The owner, 12-31:* the audit shows that the distance to the server decides W's size; it cannot be assumed that the server is in the reader's region. What can be expected of a PACS that serves Uruguay, of the other Mercosur countries, and of one deployed in the cloud? W must fit most cases.
*Question, one:* for each place a server may be, which rate, round trip, loaded round trip and loss does a reader have, and which W fits most of them? *Decides:* W's size, the lab's links, and the links the design is judged on.
*Plan.* (1) Where a server may be, as cases, no site or customer named: in the same city or hospital network; elsewhere in the country, on an ordinary business line (its **uplink** may be the narrow part: find data on it); in a neighbouring country; in the nearest cloud regions (list by provider, from their own pages, with dates); in a cloud region in North America or Europe. Readers in Uruguay, Argentina, Brazil, Paraguay and the associated countries where data exists; a wider world column to compare. Mobile, home and workstation readers apart.
(2) Data, official or academic, method and date stated: rates per country from the pinned Ookla tiles (country borders, not boxes) and M-Lab; round trips between countries and to cloud regions (RIPE Atlas's public measurements, M-Lab, published studies, providers' own figures labelled as theirs); regulators' reports. "Not known" where nothing is found; no figure from our own machines. (3) W needed per case and share of readers filled at 2, 4, 6, 8 and 10 MB, with `wneeded.py`; the wait each W adds under a controller that fills the queue, on those same links; the memory for 100 and 1 000 readers.
(4) One W for most cases, or a setting per deployment with a rule an operator can follow, or a value the server picks once at the start of a connection from the handshake's round trip, never moved after: compared, simplest first. (5) Name the four to six links the design should be judged on from now on, replacing r40, r150, c725 and f20 where they do not fit. Ends with the plain-prose explanation for the owner.

### LINKS-BY-WHERE-THE-SERVER-IS-FIX (appended by LINKS-BY-WHERE-THE-SERVER-IS-REVIEW, 12-31)

*Plan, arithmetic and wording only.* Decided: 6 MiB, the rules compared and §6's links stay; only what B1 and m1–m4 of
`docs/queue/LINKS-BY-WHERE-THE-SERVER-IS-REVIEW/findings.md` name changes, corrected in place with a dated note. (1) B1,
simplest form: `by_place.py` gains a p90 path beside each South American place's median (from `out-atlas.txt`, the pair
p90), its outputs rerun and committed; §4 and §5 give each low cell at both paths; the verdict, the doc section, the
design line and the proposed line for LIST-DESIGN §W say "≥ 89 % at the median path, ≥ 81 % at the p90; ≥ 95 % for a
server in São Paulo at either", and "tile means" where they say "tests". Ruled out only if a source places a provider's
Santiago region at one of the two anchor groups: then that group's path, cited. (2) m1: "above the cellular medians of
UY, AR, PY and BO"; Brazil's 245 and its 200 Mbit/s cap to Frankfurt stated. (3) m2: the Cubic wait called an upper
bound, the capped figure beside it. (4) m3: the BR–São Paulo 2 ms row says it is a reader in São Paulo. (5) m4: 4.7 MiB;
the uplink queue as (W − R·m) ÷ R. Checked by: the reruns byte-identical to the committed outputs; a diff of the page
and the doc section showing only these. Ends with the plain-prose explanation for the owner.

### LINKS-BY-WHERE-THE-SERVER-IS-FIX-REVIEW (appended by LINKS-BY-WHERE-THE-SERVER-IS-REVIEW, 12-31)

Blind, §Reviews: `by_place.py` rerun on the pinned files, B1's cells recomputed against `sensitivity-out.txt`, m1–m4
each closed against its source, nothing else on the page or the branch changed. Ends "holds" or blocked for the owner.

### ORDERED-LIST-ONLY-RESEND

*From ORDERED-LIST-ONLY-BUILD-FIX-REVIEW, blocked on two choices, and the owner's words of 12-31 and 01-01.* *Question, one:* is the lists-only branch green and ready for its trial with these four changes, and nothing else?
(1) **The release merged in**: PR 1102 is in `claude/release-v0`, so *wider* and *whole series*, and the check over *wider*, go with it. (2) **A frame passed is not waited for.** On demand, two quick steps send `[1]` then `[2]`; 1 was not written, so it never comes, and the page waits for it for ever. The owner's rule (12-30): what is not written and no longer wanted is dropped. So the page settles the wait for a frame its newest list leaves out, as passed and not as a failure, and the reader's own frame always comes;
if it does come, it is kept. The check's "a replaced want keeps the frame it asked" is retired for this rule, with the evidence page's line corrected and dated; a check that the **last** step always lands takes its place, run often enough to have caught the fault (1 run in 5), and mutated. If something in the viewer needs the passed frame, stop and say what.
(3) **`forget` is renamed `resend`** on the wire, in the page, the server, the tests and the documents: it names what is asked, not what the server does inside. Its rules do not change: a frame that landed on this connection and is gone, named once for each time it is lost, in the first list that wants it again, and applied when the list arrives. (4) **Why it exists, in `docs/WIRE.md` §The list**, in a few lines: a device that cannot store frames, or whose copy is gone;
on a live connection QUIC delivers every frame written, so a frame that fails on its way is a framing fault of ours, handled the same way and not expected. Ends with the gate's product part green on CI, read; native and lab stay as listed.

### ORDERED-LIST-ONLY-TRIAL

*Question, one:* does the version with lists only keep the gains the first trial measured against today, and does W at 6 MiB cost any of them? *Plan.* ORDERED-LIST-TRIAL's rig, protocol and cells, with ORDERED-LIST-TRIAL-FIX's corrections. Arms, interleaved: today as deployed (`8f4e57e66`, `bbr-bound`, 240 000 B); lists only at W 6 MiB (LINKS-BY-WHERE-THE-SERVER-IS, reviewed); lists only at 2 MiB, the first trial's. The exact press added (its wait at rest and during a fill, since it is now an entry of the list), and a return to a frame let go on a page with no store (`resend` used).
Links: r40, r150, c725 and f20, or LINKS-BY-WHERE-THE-SERVER-IS's if its review is done before the protocol is pushed. Predictions from `LIST-IN-THEORY/page.md` first, with sign and size; a disagreement is explained before the verdict. A pilot sets the visits; judged by the pairs' interval; every stop apart. Spec §9's rule. Limits: simulated links, no phone. Ends with the plain-prose explanation for the owner.

### ORDERED-LIST-ONLY-TRIAL-FIX (appended by ORDERED-LIST-ONLY-TRIAL-REVIEW, 01-02)

*Plan.* From `docs/queue/ORDERED-LIST-ONLY-TRIAL-REVIEW/findings.md`. Decided: the trial's rows, rig and rule unchanged; no new run; the page corrected in place (`docs/adr/disk-access.md` §2's model), on `claude/ordered-list-only-trial` (PR 1114) and in its ledger copy. (1) B1: c55's cost of W 6 MiB restated from the rows' `landed` (frames landed in each wait, per visit, by the findings' `landed.py` or the rig's reader): one or two frames written for gestures passed delivered before the wanted one, about one frame's time each (**measured**; the rate's arithmetic **derived**); the start-up theory retracted in prediction 2, §5 and the plain-prose paragraph; f140 JUMPS 2nd and 3rd given the same count beside "not explained"; "no congestion window was logged" corrected (`path.cwnd`, at each visit's end). (2) B2: f140 SMALL (L6 7 of 10 VOID) and f230 SMALL (L2 4 of 10) claimed nowhere, reported as where the host saturates; VOID by arm beside f140's figures; §5's "five steps" and the Result's list changed where a figure moves. (3) m1–m3 as the findings word them. Simplest first: edit only the lines these name. Checked by: every figure in the diff recomputed from the committed rows; nothing else changed. Limits as the trial's.

### ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW (appended by ORDERED-LIST-ONLY-TRIAL-REVIEW, 01-02)

Blind, §Reviews: B1, B2 and m1–m3 closed in the page's words, each new figure recomputed from the rows by the reviewer's own script, nothing else changed. Ends "holds" or fix rows; not merged.

### ORDERED-LIST-ONLY-TRIAL-FIX-2 (appended by ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW, 01-02)

*Plan.* From `docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW/findings.md`. Decided: rows, rig, rule and every W figure unchanged; no new run; the page corrected in place (`docs/adr/disk-access.md` §2's model) on `claude/ordered-list-only-trial` (PR 1114) and in its ledger copy. (1) B1: §4 *Where the host saturates* names the four cells past one in four by cell and arm (f140 SMALL, f230 SMALL, f230 FLICK L2 3 of 10, f140 NORMAL L6 5, L2 3 of 10); f230 FLICK restated on its unsaturated arms (L6 − T stands; L2 − T and L6 − L2 not claimed) in §4's table and prediction 4; f140 NORMAL not claimed in prediction 5 and §5. (2) m1: prediction 2's c725 sentence says FLICK, and that on JUMPS 2nd and 3rd L6 lands 4 frames in 2 and 1 visits, under the spread. (3) m2: §5's f140 gains list RETURN 2nd (−17 ms) or says "six steps". Simplest first: edit only those lines. Checked by: each figure recomputed from the committed rows; nothing else changed. Limits as the trial's.

### ORDERED-LIST-ONLY-TRIAL-FIX-2-REVIEW (appended by ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW, 01-02)

Blind, §Reviews: B1, m1 and m2 closed in the page's words, each changed figure recomputed from the rows by the reviewer's own script, nothing else changed. Ends "holds" or fix rows; not merged.

### ORDERED-LIST-ONLY-BUILD-FIX (appended by ORDERED-LIST-ONLY-BUILD-REVIEW, 12-31)

*Plan.* On `claude/ordered-list-only`, B1, B2 and m1–m4 of `docs/queue/ORDERED-LIST-ONLY-BUILD-REVIEW/findings.md`, each in the simplest form named there. B1: the opening list checked once, where the session's entries (view and exact) are known: `parse_opening_ask` only parses and `Sessions::serve` hands it to `arrive`; the review's `b1-test.patch` as a test on WebTransport and WebSocket, mutated. B2: the WASM session speaks `want {order, forget}` as the TS session does, its old asks and `fill:` opening removed, `session-adapter.js` following; ruled out only if that cannot be done without a second message, then say why and end blocked. Checked by: the product gate green on CI on PR 1110 (read the run, quote the job names), the browser contract run over `ts`, `ws` and `wasm`, each new test mutated. The native client and the lab stay listed, not ported. Not timed. Never merged by the row.

### ORDERED-LIST-ONLY-BUILD-FIX-REVIEW (appended by ORDERED-LIST-ONLY-BUILD-REVIEW, 12-31)

Blind, §Reviews: B1's test reruns and its mutant is killed; the WASM client's `want` read against the TS session's and LIST-NEVER-TWICE §5 A; CI's product and deploy jobs read on the fix's commit; m1's mutant killed. Ends "ready for a trial: branch, commit" or blocked for the owner.

### WIDER-AND-WHOLE-REMOVAL-DRAFT

*The owner, 12-30:* not sure about removing *wider* and *whole series*; they doubt the 80 product lines counted (WIDER-AND-WHOLE-WORTH §1), since it should include everything about K, client and server. *Question, one:* what goes, truly, if both go? *Decides:* nothing by itself; the owner decides on this diff. **Never merged, never marked ready.**
*Plan.* (1) Do it: on the branch, remove both settings and everything that exists only for keeping frames past the window, in the page, the transport, the server, the settings, telemetry, tests, page checks, `lab/`, docs. Follow each name to its last use, and then what only those uses kept alive; do not trust the earlier table. *Nearby*, *on demand* and the kept copies on the device behave as before: the tests left pass, and say which cover it.
(2) Count from the diff, by area, product, test, lab and docs apart, and say where the earlier count was wrong. (3) Apart, on `claude/ordered-list`, reading only: if the list also became the only way for *nearby* and *on demand*, what more goes because these two are gone (the server's fill, `stream_frames`, `end_stream`), so the owner sees both figures. (4) What stops working for whom, in one list, from WIDER-AND-WHOLE-WORTH, lab rows that use them included.
Ends with the plain-prose explanation for the owner.

### WIDER-AND-WHOLE-WORTH

*The owner, 12-30:* the data settings *wider* and *whole series* keep compressed frames past the memory window; they have served for testing only and nobody has asked for them. *Question, one:* is there a reader, a link or a server for whom they are worth their code? *Decides:* keep both, keep one, or remove; the owner's choice.
*Plan, theory and reading only.* (1) What they do today, in code: files, lines, tests and special cases that exist only for them, and what the ordered list would need to carry them (a longer list in ranges, the window first). (2) For: a fast and steady link (what fetching ahead gives there, for the reader and for the server's work and disk); a playback loop over a series longer than the window
(does *nearby* fetch each frame again every loop, or does a kept copy serve it: read the code); a link that drops; a second visit; going back to a place left. Each with its wait or bytes *derived* and how common it is, or "not known". (3) Against: bytes for frames never seen, the server's load, the device's storage and battery, mobile data, code. (4) What other viewers do, by their documentation, quoted. (5) The
simplest form that keeps each benefit found, a bigger window included. Ends with the options side by side and the plain-prose explanation for the owner.

### WIDER-AND-WHOLE-WORTH-FIX

*Plan, reading only.* Decided: the page's options and recommendation stay; only what B1, m1 and m2 of
`docs/queue/WIDER-AND-WHOLE-WORTH-REVIEW/findings.md` name changes, corrected in place with a dated note. (1) B1: §5 (b),
the options table's fourth row and §6 say that the one-way K passes only under `cubic-restart`, that under today's `bbr`
it cost the still jump +97 ms (keep-ahead-depth §9.1), and give scroll and silence apart (§9.1, §9.2.1). (2) m1: J3's
earlier jump and J2's LOSS cost (ask-model §12.14) in §2 and §3. (3) m2: the cache outlives a visit on disk only, and
stops at 256 MiB in memory. Checked by: each changed figure quoted with its section; nothing else on the page moves
(a diff of the page shows only these).

### WIDER-AND-WHOLE-WORTH-FIX-REVIEW

Blind, §Reviews: each of B1, m1, m2 closed against its source, nothing else on the page changed. Ends "holds" or blocked
for the owner.

### RESEND-HOW-OFTEN

*Reading and arithmetic only; no build, no run.* The owner, 01-01: what justifies `resend` has to be documented, "including
how often" each case would occur. Write one page that answers, for every case in which the page needs a second time a
frame this connection already delivered:

1. **The cases.** Start from `docs/queue/LIST-ONLY-MESSAGE/page.md` §1 and `LIST-NEVER-TWICE/page.md` §1, and check them
   against the client on `claude/ordered-list-only`: each path that lets go of a frame's bytes, with its line. Add a case
   they miss; strike one the code cannot reach. Say for each what the reader sees if nothing is sent again.
2. **How often, per case**, in three parts kept apart: (a) which readers can meet it: browsers, private windows, web
   views, a full or evicted store, each from the vendor's documentation or source, quoted; the share of readers in each
   only where an official or published measurement exists, otherwise "not known"; (b) for such a reader, which series and
   which gestures reach it: frames and bytes of a series (the repository's fixtures, named, with their limits) against
   the memory copy's and the store's limits in the code; (c) from both, how many frames a visit would name in `resend`,
   derived, as a range.
3. **What removing a case would take**, one line each, where the client alone could (for example keeping the bytes until
   the decode ends), and which cases are left after that.
4. **Without `resend`:** for each case left, what a new connection costs instead (`LIST-NEVER-TWICE/page.md` §5), at
   the frequency found in 2.
5. **Counting it in the field:** whether the reports users agree to send already show it, and if not, the smallest count
   that would. Propose only.

Ends with a table (case, who, how often, source, removable or not), at most eight lines of plain words for the owner, and
the few lines proposed for `docs/WIRE.md` §The list. A number not measured says so; "not known" is an answer. Do not
recommend for or against the field: the owner decides.

### RESEND-HOW-OFTEN-REVIEW

Blind, §Reviews: each case reached in the code by the reviewer's own reading, each quote opened at its source, each derived
count recomputed, and a search for a case the page misses. Ends "holds" or fix rows.

### RESEND-HOW-OFTEN-FIX (appended by RESEND-HOW-OFTEN-REVIEW, 01-01)

*Plan.* Reading and arithmetic only, the page corrected in place (`docs/queue/RESEND-HOW-OFTEN/page.md`, a dated line at its
head naming what changed); no build, no run. Decided: B1 adds the case the page struck — an exact frame that failed (its
decode, its check, or a refusal on its way) and is pressed again is named in `resend` (`downloader.js` l. 717–722, 419;
`controller.js` l. 406) — as C8 with who, how often ("not known" where it is), what the reader sees, and whether the client
alone can remove it; the struck item and C7's last sentence are corrected, and the table, §3's "left after that", §4, the
proposed `docs/WIRE.md` lines and the owner's lines follow. m1–m4 as the findings give them. Checked by: every added line has
its code line at `27eebeff2a`; no other section changes.

### RESEND-HOW-OFTEN-FIX-REVIEW (appended by RESEND-HOW-OFTEN-REVIEW, 01-01)

Blind, §Reviews: B1 reached in the code by the reviewer's own reading, m1–m4 each closed or said why not, nothing else in the
page changed. Ends "holds" or blocked for the owner.

### LIST-ONLY-W-DEFAULT

*Build, small.* Decided (the owner, 01-01): W is 6 MiB, fixed, the default wherever the server is. On `claude/ordered-list-only`: (1) `UNDER_WAY` in
`server/src/transport/tuning.rs` from 4 to 6 MiB, with its test, and `docs/WIRE.md`'s lines on W and why it is that size
(`docs/queue/LINKS-BY-WHERE-THE-SERVER-IS/page.md` §4); (2) the test of `docs/queue/ORDERED-LIST-ONLY-RESEND-REVIEW/m1-test.patch`. First read
ORDERED-LIST-ONLY-TRIAL's reviewed verdict: if 6 MiB lost to 2 MiB on a gesture beyond the spread, change nothing in (1), say so in the result and leave it
to the owner. Checked by: the product gate on CI, and the mutants of each test.

### LIST-ONLY-W-DEFAULT-REVIEW

Blind, §Reviews: the diff holds only the two changes, the setting reaches quinn's send window, the docs say 6 MiB everywhere they said 4. Ends "holds" or fix rows.

### The rows of 2027-01-02

*Two names kept apart.* **Lists only** is the version whose one message that asks for frames is the list; it always has the shallow QUIC send buffer, and it is the design. **The list alone**, without the shallow buffer, was dropped on
12-31 and is not built or run. Every `-REVIEW` below is blind, per §Reviews, with its row's checks redone independently; a fix it appends also goes, with its review, into the needs of the rows that wait. No row merges, and none decides for the owner.

### LIST-W-CAUSE

*Theory and the trial's rows; no new run.* ORDERED-LIST-ONLY-TRIAL (measured) found that at c55 W at 6 MiB lets one or two more passed frames arrive before the wanted one than W at 2 MiB (+0.17 s on FLICK and on JUMPS's second step). `LIST-IN-THEORY/page.md` §4 said that
under a controller that keeps the network queue short W is never reached. One of the two is incomplete. Explain it: what was in flight, in the network queue and in the QUIC send buffer at the stop, from the rows (`path.cwnd`, the relay's queue log, `landed`), the controller's
code and quinn's window accounting; why c55 and not c725, and the unexplained +24 and +27 ms at f140. Say whether PR 1108's ack-rate fix would change it, and how. Then, as theory, each way to bound what is ahead of a wanted frame: one fixed W at 2, 4, 6 MiB; W set once from
the handshake's round trip (`LINKS-BY-WHERE-THE-SERVER-IS/page.md` §5); any simpler way the cause suggests. For each: what it gives on every link of that study, its worst case, its code, and what it assumes of the controller (the design may not depend on it). Ends with predictions, sign and
size, for LIST-W-ARMS.

### LIST-W-ARMS

*Question, one:* which way of setting W costs least over the six links? The trial's rig, fixtures and corrections; arms as LIST-W-CAUSE-REVIEW leaves them (at least 2, 4 and 6 MiB; 4 is the branch's value and never ran), today beside them, interleaved; the same arms again with PR 1108 merged in, as a second
factor, on the links where the cause says it matters. Cells: FLICK, JUMPS, BURST, OPEN-SCROLL, RETURN. Protocol and predictions pushed before any counted row; every stop apart; each disagreement explained before the verdict. f140 and f230 saturated the host in the trial: fewer processes, or say what cannot be claimed.

### RESEND-FINAL-EVALUATION

*Brief: reading and arithmetic, two screens.* The owner leans to accepting `resend` and wants a last evaluation before the word. (1) **The scenarios, as the field's reason.** `docs/queue/RESEND-HOW-OFTEN/page.md` (corrected, reviewed) has eight; `docs/WIRE.md` §The list has a few lines. Write into WIRE.md, in its
style, a short table of the real scenarios in which the page needs a frame again that this connection already delivered: what happened, what the reader would see without a second copy, how often or "not known". Mark the ones the page could remove by itself. (2) **The target is large:** series of several GB, of
which the repository has no fixture. Redo the frequency for 1, 4 and 10 GB, with and without a disk store, against the memory copy's 256 MiB and each browser's documented storage limit (quoted). (3) **The alternatives once more, at those frequencies:** `resend`; a new connection; the server's mark dropped for frames
acknowledged long ago; no second copy. Cost to the reader, bytes, code on both sides, state in the server. (4) One paragraph: what would make the answer change.

### LIST-DECISION-PAGE

*Reading only; for the owner's decision on adopting lists only, `resend` and W.* One page, at most three screens, plain words with the formal terms defined once, every number labelled theory, model or measured with its limits. It holds: what the design is, in five lines; what it gains against today, theory beside measurement,
by gesture and link; **every case where it is still worse than today, or not measured, each with why, how common the gesture and link are, and what would remove it**: at least the jump while the window fills (theory, accepted), the late last list on an uplink with loss, the frame being finished at a jump, the losses
ORDERED-LIST-ONLY-TRIAL and LIST-W-ARMS name, Cubic on a long queue, small frames, the exact press, several-GB series, no phone; the code it removes and what does not work with it yet; then the three decisions, each with its options and what each costs. Read the rows' newest corrected pages, and add the results of the other
rows here that are done. Where a figure was corrected, only the corrected one. Ends with what adopting would take, in order, up to the merge.

*Note (LIST-UNDER-CUBIC-AGAIN-REVIEW, 01-02, its M1):* under Cubic on c725 and c55, W 2 MiB kept every gain, 4 MiB half, 6 MiB none on FLICK, JUMPS, BURST and the return (`docs/transport/evidence/lists-only-under-cubic.md` on `claude/list-under-cubic-again`, measured). For each way of setting W, give its figure under Cubic there, measured (2, 4, 6 MiB) or theory (a W from the handshake's round trip: W ÷ R ahead of a wanted frame, derived), and say which.

### LIST-UNDER-CUBIC-AGAIN

*Question, one:* does the design keep its gains under Cubic on links with a long network queue (c725, c55)? The design may not depend on the controller, and FLICK under Cubic on c725 was void in the first trial (the relay). Theory first: what is ahead of a wanted frame under Cubic for W at 2, 4 and 6 MiB. Then the run, today and lists only at those
W, interleaved, on an emulator that holds its rate under this load (the kernel's `tc netem` if the container allows it, checked before any counted row; else the relay with its lateness rule, and say so).

### LIST-ONLY-NATIVE-PORT

*Build.* On `claude/ordered-list-only` the native client and the lab's Rust harnesses do not compile (`FodMsg::RequestFrame`, `StreamFrames` are gone; CI's native and lab parts are red). Port them to the list, with the page's own behaviour as the reference (`client/transport/downloader.js`), or remove a harness that
only measured the old asks: name each removal in the result with what it was for, and remove none that the product or a guide uses. Done when `gate (native)` and `gate (lab)` are green on CI beside product. Nothing is merged: adopting lists only is the owner's.

### LIST-SMALL-FRAMES

*Theory, then the rows on file.* 600 frames of 50 KB is where the list won most, and the model does not reproduce those rows (`LIST-DESIGN/page.md` §8). Find what the model leaves out (per-frame costs, acknowledgements, pacing, the relay, the page's own time), correct it, and say what the design does for a series of many small frames: whether L,
W and the 64 KiB pieces are right for it, and from what frame size they stop being so. A run only if a prediction cannot be checked on the rows on file.

### LIST-ON-A-WEBSOCKET

*Specification and code; no run unless the theory leaves one question open.* On the WebSocket the frames share one TCP connection, whose send buffer the kernel owns. How does the server keep what is written and unsent shallow there, and bound what is under way, so that the newest list decides late? Compare the documented
ways on Linux, each by its documentation and by what our server's libraries expose; what each costs at a full link; what the loop of `LIST-DESIGN/page.md` §4 needs to change; and what today's code does. Ends with the line for the spec and, if code is needed, its size.

### LIST-EXACT-PRESS

*Question, one:* how long does a lossless press wait with lists only against today, at rest and during a fill? ORDERED-LIST-ONLY-TRIAL could not run it: no series with both forms in its container. Make one with the repository's ingest from a public or generated series, name its limits, then the trial's rig on r40, c55 and c725 with theory's
prediction first.

### STORE-FREES-OLD-SERIES (appended by RESEND-FINAL-EVALUATION, 01-02)

*Plan.* Found (read, `RESEND-FINAL-EVALUATION/page.md` §2): the coded copy never frees a series (`cache.js` l. 13,
104–115; no `persist()`), so once earlier series fill the origin's quota (Firefox: 6.4 GB on a 64 GB phone), every later
series is kept in 256 MiB of memory, and a pass back over a several-GB one is named in `resend`, most of it. Decided: the
simplest form that frees room, one series at a time, the least recently opened first, and only other series, never the
one being read; no new setting. Simplest first: (1) on a write refused as full, remove the least recently opened other
series' directory (its manifest's time, or a `recent` list beside `coded/`) and retry once; (2) the same before opening a
series from `navigator.storage.estimate()`; (1) is preferred unless it cannot tell the order. Removes: the rest of the
visit going to memory while another series holds the room. Checked by: a test with `root`'s stand-in full after two series,
the third kept on disk and the first gone; mutated (no removal, the current series removed); `scripts/gate.sh`. Lines added
and removed, product and test apart; ends with the plain-prose explanation for the owner.

### STORE-FREES-OLD-SERIES-REVIEW (appended by RESEND-FINAL-EVALUATION, 01-02)

Blind, §Reviews: the order of removal read in the code by the reviewer, the series in use never removed (a test that fails
if it is), the mutations redone, nothing else changed. Ends "holds" or fix rows.

### STORE-FREES-OLD-SERIES-FIX (appended by STORE-FREES-OLD-SERIES-REVIEW, 01-02)

*Plan.* From `docs/queue/STORE-FREES-OLD-SERIES-REVIEW/findings.md`. Decided: B1, the open's writes (`manifest`, `recent`)
refused as full free the least recently opened other series and retry, as a frame's write does; one helper for the three
writes, no new setting. Simplest first: (1) the order from each manifest's `getFile().lastModified`, the manifest touched at
open, `recent` and its prune removed (m2), only if the File System and File API specs, quoted, give an OPFS file's
`lastModified` as its last write; (2) else keep `recent`, its write through the same helper. Removes: the series opened last
freed first, and a new series in memory on a full open. Checked by: probe P1 and P2 as tests (each fails on `2ab444294`);
m1's two tests (a directory missing from the order freed first, two series freed for one write); each new test mutated;
`node client/transport/cache.test.mjs`; `scripts/gate.sh` (name the steps it cannot run). §11.20 corrected in place. Lines
added and removed, product and test apart; ends with the plain-prose explanation for the owner.

### STORE-FREES-OLD-SERIES-FIX-REVIEW (appended by STORE-FREES-OLD-SERIES-REVIEW, 01-02)

Blind, §Reviews: B1's two probes rerun as tests and failing on `2ab444294`, the order re-read in the code, the series in
use never removed (test 6 and its mutant), the mutations redone, the spec quote checked if (1) was taken, nothing else
changed. Ends "holds" or blocked for the owner.

### BBR-OVER-A-SHORT-QUEUE (appended by LIST-SMALL-FRAMES, 01-02)

*Plan.* Decided: theory and the rows on file first; a run only if a prediction cannot be checked on them. Options, simplest first: (a) nothing, if a queue shorter than the round trip is not among the links that count (say which data shows it);
(b) a setting quinn's BBR already has; (c) a change to `bbr-bound`. Checked by: each option's window against R × m + the queue on r40 and r150, and the rows.
*Brief.* `LIST-SMALL-FRAMES/page.md` §2.2: every r150 visit of ORDERED-LIST-TRIAL and ORDERED-LIST-ONLY-TRIAL (585 of 585, every cell and arm) and 40 of 59 r40 SMALL visits overflowed the relay's 170-packet queue
(8–9 % of SMALL's downlink packets under the list), because the window the server keeps (0.55–2.9 MB at the visit's end) is over what the path holds (621 KB at r150). A small frame's jump then waits a loss round (model: 284 → 852 ms past C = 621 KB).
Say from quinn's BBR code and the rows what window `bbr-bound` keeps against R × m + B, whether PR 1108's 2 R × m (750 KB at r150, derived) still overflows, what it costs the reader and the network by gesture and frame size, and the simplest fix, or why none.
A fix names what it removes; nothing is merged and no default changes without the owner.

*Note* (LIST-SMALL-FRAMES-REVIEW m4, 01-02): the end-of-visit windows under the list at r150 are 0.55 (L2), 0.60 (L6) and 0.76 MB (D), two of three under 621 KB; the overflow is shown by the rows' timed `drops`, an episode spanning the jump in 60 of 60 r150 SMALL visits. Read the window at the overflow, not at the visit's end.

### BBR-OVER-A-SHORT-QUEUE-FIX (appended by BBR-OVER-A-SHORT-QUEUE-REVIEW, 01-02)

*Plan.* Decided: words only; the rule, its tests and the model stay. On `claude/bbr-bound-delivered` (the evidence file, the `design.md` line, the
line doc) and the ledger's `docs/queue/BBR-OVER-A-SHORT-QUEUE/page.md`, in place. Simplest first: (1) B1: the trade stated from `model.tsv`, each
figure with its row: r150's 0–2 s use 0.718 → 0.677 (n) and 0.808 → 0.795 (u), ≈ 80 ms of link time in 2 s (derived, not a frame's time); r40's
loss 5.0 → 11 % with the sampler that ships; the gains beside them; "costs nothing found", "use … unchanged" and "without slowing anything down"
corrected in place, not dropped. PR 1117's body says the fix is not to be taken without PR 1108. (2) m1: the draft's rule scoped to Startup, the
ProbeBW rule quoted with its section (§5.5.10.2). (3) m2–m4: §2's ranges from `drops.txt` and `steps.txt` as they are, D named, the reader's cost
given as −242 to +267 ms, not a cost shown. (4) m5: the two facts put back within the line doc's size. Rules out: a code change, a new run,
or dropping the fix (that is the owner's). Checked by: each corrected figure found in `model.tsv`, `drops.txt` or `steps.txt`; the line doc's size step.

### BBR-OVER-A-SHORT-QUEUE-FIX-REVIEW (appended by BBR-OVER-A-SHORT-QUEUE-REVIEW, 01-02)

Blind, §Reviews, by a session that wrote none of BBR-OVER-A-SHORT-QUEUE, its review or the fix: every corrected figure read back from the rows,
the ProbeBW quote checked against the fetched draft, nothing but the named lines changed. Ends "holds" or blocked for the owner; not merged.

### LIST-SMALL-FRAMES-FIX (appended by LIST-SMALL-FRAMES-REVIEW, 01-02)

*Plan.* From `docs/queue/LIST-SMALL-FRAMES-REVIEW/findings.md`. Decided: rows, model and verdict unchanged; no run; corrected in place (`docs/adr/disk-access.md` §2's model). Simplest first: edit only the named lines. (1) m1: §1 and §2.4 give the list's rest 4–13 ms, today's 7–11 but r40's 36, "without drops at the jump"; §3's refutation likewise. (2) m2: "within 15 %". (3) m3: F < R × RTT ÷ 3 (125 KB, 236 KB, 1.34 MB), in §1, §4's proposed §8.2 line and the Result. (4) m4: §2.2 rests on the timed drops (60 of 60 r150 SMALL visits, the review's `review.txt`), not on end-of-visit C. (5) m5: today's frames ahead exceed its window on r40, c725, c55 and f20; §2.3, "Corrected in this page" and the Result say so and cite `docs/client/evidence/far-jump-two-modes.md`, distinguished. (6) m6: `docs/client/evidence/frame-store-owner.md` l. 75's "Not timed" replaced by the measured figure and its run, on `claude/small-frames-fix` from `claude/release-v0`, draft PR; `scripts/gate.sh --quick` (docs only). (7) the nits. Checked by: each changed figure recomputed from the rows; nothing else changed. Ends with the plain-prose explanation for the owner.

### LIST-SMALL-FRAMES-FIX-REVIEW (appended by LIST-SMALL-FRAMES-REVIEW, 01-02)

Blind, §Reviews: m1–m6 and the nits closed in the page's words, each changed figure recomputed from the rows by the reviewer's own script, the client doc's line against its run, nothing else changed. Ends "holds" or blocked for the owner; not merged.

### WEBSOCKET-UNSENT-MARK (appended by LIST-ON-A-WEBSOCKET, 01-02)

*Plan.* Found (read and derived, `LIST-ON-A-WEBSOCKET/page.md` §2, a loopback check in §5): on the WebSocket nothing
bounds what is written and unsent; the kernel holds up to its send buffer, `tcp_wmem[2]` (4 MiB by default), so a newer
list waits behind up to about a second at 20 Mbit/s. Decided: the simplest form, on the lists-only branch only, no new
setting and no new flag: `TCP_NOTSENT_LOWAT` = 2 × `tuning::SHALLOW_SEND_BUFFER` on each accepted socket in
`websocket.rs` `accept` (socket2 `set_tcp_notsent_lowat`), `room()`'s comment and `docs/WIRE.md` §The list's WebSocket
line corrected to it; W unchanged (TCP's own, inside `tcp_wmem[2]`). If the review changes the mark, its value. Removes:
the megabytes of old frames ahead of a newest list on the WebSocket. Checked by: an assertion in
`an_accepted_socket_probes_a_silent_peer` that the option reads back, mutated (the line removed, the value halved);
optionally a loopback test that a held write leaves at most the mark and one 64 KiB segment unsent (SIOCOUTQNSD);
`scripts/gate.sh`. Today's product is not touched: that is the owner's. Lines added and removed, product and test
apart; ends with the plain-prose explanation for the owner.

### WEBSOCKET-UNSENT-MARK-REVIEW (appended by LIST-ON-A-WEBSOCKET, 01-02)

Blind, §Reviews: the kernel's rule re-read (ip-sysctl.rst `tcp_notsent_lowat`, `tcp_stream_memory_free`'s half-mark
wake), the option shown set on an accepted socket, the mutations redone, nothing else changed. Ends "holds" or fix rows.
