# RELEASE-LINE-SIZE-FIX-REVIEW: findings (2026-12-23, blind)

Reviewed: `claude/release-line-size` `d38be878b` (draft PR 693) against `claude/release-v0` `2e57ee97a` (its parent and
the base's tip at review time, so the merge is a fast-forward and the merged tree is the tip's).

## Checks (each rerun here)

* **Size** (measured): `docs/lines/release.md` 11 702 bytes at `d38be878b`, 12 676 at `2e57ee97a`; limit 12 288.
* **The gate's step reproduced** (`scripts/gate.sh` line 89, run in a work tree of the tip): exit 0 at the tip;
  exit 1 with the base's file put back ("12676 bytes, over 12 288"); exit 1 with a 12 289-byte file. The check bites.
* **No open PR dropped** (`gh api`, 01:35 UTC): numbers in the base's file and not the tip's: 568, 569, 571, 572, 573,
  574; with 567, 580 and 644 (still named) all `merged=true` into `claude/release-v0`. PR 693 open, draft.
* **Nothing else changed**: one commit, one file, 4 insertions, 13 deletions; the history pointer `2e57ee97a` holds the
  moved entry.
* **CI**: run 51214729473 (gate, attempt 1) on `d38be878b`: jobs gate and deploy success; every step success; its log
  says "line docs within 12 288 bytes".

## Minor (none blocks)

* **m1.** The moved entry carried "PR 571 (four minor findings open)"; the live file no longer says those findings are
  open. Reachable through the pointer at `2e57ee97a`, and the brief allowed the move; whether they are still open was
  not checked here.
* **n1.** The header's "PRs 567 to 580" reads as a range; the moved PRs are 567, 568, 569, 571, 572, 573, 574, 580 (570,
  575 to 579 are not among them).
* **n2.** The shortened PR 644 entry keeps "Owed: its first run on this branch"; not checked whether that run has
  happened since 12-22.

Not run: the local gate (one Markdown file; CI ran the whole gate). The line doc was not updated: this review changes
no output branch, and writing to `claude/release-line-size` would move the reviewed commit.

ready to merge: claude/release-line-size, d38be878b
