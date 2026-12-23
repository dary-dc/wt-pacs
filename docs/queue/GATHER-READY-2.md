state: done
started: 2026-12-23 12:55 UTC
heartbeat: 2026-12-23 13:32 UTC
by: TECzApEz
outputs: claude/release-gather-2, 9b067f95b, PR 741

## Resume

2026-12-23 13:16 UTC: release-gather-2 9b067f95b, draft PR 741; list and three ONTO-GATHER rows on the ledger (d8485bdff); local gate stops at WASM prerequisite, lab part green; waiting on CI gate run 51340816552 on 9b067f95b
2026-12-23 13:12 UTC: release-gather-2 9b067f95b: all merges and file takes pushed, line docs within size; running gate --quick; next list.md on ledger, PR, fix rows for 684/687/717
2026-12-23 13:10 UTC: release-gather-2 2efca4af3: merged + files-only 735/716, 701, 697/683 done; out 687 684 717 (conflicts); next tcp-controllers 723/732 own pages as files, then list.md, gate, PR, fix rows for 687/684/717
2026-12-23 13:06 UTC: claude/release-gather-2 2bc3f6f99: in 728 696 682 676 689 685 692 690 691 727 721 725 731 674 677 688 698 706 708 709 711 712 713; out 687 684 (conflicts); next 714 710 717 720 734 738, files-only 716/735 683/697/723/732 701, list, gate, PR
2026-12-23 13:04 UTC: on claude/release-gather-2 e7e7afb93: in 728 696 682 676 689 685 692 690 691 727 721 725 731; out so far 687 684 (conflict with gathered code: rebase rows to append); next docs PRs 674 677 688 698 706 708 709 711 712 713 714 710 717 720 734 738, then files-only 716/735 683/697/723/732 701, then list+PR
2026-12-23 13:01 UTC: merging onto claude/release-gather-2 (from 19b9465fa): 728, 696, 682, 676, 689 in (90e9d99d4); in 687's conflict; list at docs/queue/GATHER-READY-2/list.md to write; order in scratch m.sh
2026-12-23 12:55 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: `claude/release-gather-2` at `9b067f95b` (from `19b9465fa`), draft PR 741 into `claude/release-v0`. List: `docs/queue/GATHER-READY-2/list.md`.
In, merged at the reviewed commit: 728, 696, 682, 676, 689, 685, 692 (686), 690, 691, 727, 721 (680, 715), 725, 731 (726), 674, 677, 688, 698, 706, 708, 709, 711, 712, 713, 714, 710 (671, 707), 720, 734, 738. As documents only: 735 (716), 701, 697 (683), 723 and 732.
Conflicts resolved and named in each merge commit; one composed by hand: 731's context restore over 645's kept textures (`prepare()` forgets the kept frame and table; its mutant caught, headless Chromium here). 69 files naming a runner path left at their commits, as `0131c725e` did.
Out, reviewed ready but conflicting with the release since: 687, 684, 717; rows WIRE-ASKS-TRIM-, PAGE-MESSAGES-TRIM-, PROBE-LOOPBACK-ONTO-GATHER and their reviews appended.
Checked: CI run 51340816552 on `9b067f95b` green (parts, deploy, gate product); gate lab green on `14c1f04c3` (run 51340678660; lab tree unchanged since) and here. Local full gate stops at the WASM prerequisite (container, no WASM build). Server tests 162 of 163 once, the failing `a_client_that_closes_right_after_the_accept_ends_cleanly` passing 3 of 3 alone (load, not the merge, by reading); line docs within 12 288 B; links at the base's 3 unresolved.
For the owner, in plain words: the reviewed fixes, tests and studies are on one branch with a green check. Left for you, each one line in the list: pausing the download for a sooner lossless picture (694/695), HTTP/3 for the page (700 and its stack), *on demand* beside *nearby* (702), quinn's start patch (703), BBR for the WebSocket fallback (724), retrying a failed first connection (736), and the earlier choices (669, 646, the jump stop, disk memory).
