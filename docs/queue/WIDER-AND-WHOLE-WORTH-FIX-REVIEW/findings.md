# WIDER-AND-WHOLE-WORTH-FIX-REVIEW: findings

Blind review, 2026-12-30, by a session that wrote neither the page nor its fix, of
`docs/queue/WIDER-AND-WHOLE-WORTH/page.md` at ledger `6779a89b71` against its parent `ef7ad1c4de`, read against
`claude/release-v0` `8f4e57e66`. Reading only: nothing was run.

## Nothing else moved

`git show --stat 6779a89b71`: one file, the page, +19 −7. The word diff touches only the dated note under the head,
§1 (the cache), §2 (one table row), §3 (the jump line), §5 (b), §5's fourth table row and §6. No page commit since.

## B1 · closed

Each figure against its source at `8f4e57e66`, `docs/client/evidence/keep-ahead-depth.md`:
* §9.2.1's table: SCROLL "**2 130 (−800)**" floor 30; SIL17 "1 326 (−75)" floor 53; "costs neither jump anything".
  The page: −800 ms scroll, −75 ms on the 1.7 s silence (53 ms floor), no cost on either jump, under `cubic-restart`.
* §9.1's table: SCROLL "**3 379 (−723)**", SIL17 "**1 600 (−966)**", JUMP "1 096 (**+97**)". The page: under `bbr`
  −723 / −966 ms and +97 ms on the still jump, "it failed".
* `server/src/transport/tuning.rs` l. 18–19: `#[default]` `Bbr`. The page: "today's `bbr` (`tuning.rs`'s default)".
* §5's fourth row gives both controllers' figures apart; §6 says the small look-ahead holds only with the server's
  pacing changed, and otherwise costs a far jump about a tenth of a second. As the finding asked.

## m1 · closed

ask-model §12.14's table: "J3, 20 at 2 s | 1 153→1 260 ×1.09 | 1 060→772 **×0.73** | 3 558→2 043 **×0.57**" and
"J2, 49 at 15 s | … | 847→1 196 ×1.41". The page's §2 row (×0.73, −0.29 s; ×0.57, −1.5 s; CLEAN ×1.09) and §3's J2
clause (×1.41 on LOSS, 847 → 1 196 ms, the same target as J1 at 15 s) match.

## m2 · closed

`client/transport/cache.js`: `MEMORY_BYTES = 256 * 2 ** 20` (l. 5); `remember` returns without keeping past it (l. 32);
memory is used only when `!onDisk` (l. 60, 82). The page's §1 and §6 say the cache outlives a visit on disk (OPFS)
only, in memory up to 256 MiB, gone with the page. As the code does.

## Verdict

**Holds.** B1, m1, m2 closed against their sources, nothing else on the page changed; no new finding. Scope: the
page's fixtures as before (`dbts_b1-q8-g8`, `dbts_c1`, one 4-vCPU container, software decode, relay links, no phone).

In plain words for the owner: the page now says what the review asked and no more. The "small look-ahead in the
default" option is free on a far jump only if the server's sending pace also changes; as the server is today it costs
that jump about a tenth of a second, like *wider*. It also lists one more gain of *wider* (an earlier jump within its
reach) and one more cost (a later jump on a lossy link), and says the device's copy outlives a visit only where the
browser allows on-disk storage. The page is ready for your choice: keep both, keep *wider*, remove both, or remove both
and fold the look-ahead in (which then also needs the server's pacing changed).
