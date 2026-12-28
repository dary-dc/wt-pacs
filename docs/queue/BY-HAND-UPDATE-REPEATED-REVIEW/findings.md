# BY-HAND-UPDATE-REPEATED-REVIEW: findings (2026-12-28)

Reviewed: PR 1087, `claude/by-hand-update-repeated` `957833509`, into `claude/release-v0`. Blind: this session wrote none of it.

## The failing cell rerun (*measured*)

`download-fails` alone, from `957833509`, only `by-hand.yml`'s trigger and matrix changed on each review branch
(never merged). Raw rows beside this file, one folder a run (`by-hand.log`, `watch.log`, `findings.txt`).

| arm | branch, commit | run | conclusion | findings |
|---|---|---|---|---|
| new block | `claude/by-hand-update-repeated-review-new` `b87462e1e` | 52208063197 | success | none; the failed pass stopped at curl's `(22)`, `untouched` held, typed again passed; 4.2 s `docker stop` to `healthy` both updates; the other site 736 probes, all 200 |
| old block (release-v0's `BY-HAND.md`) | `-review-old` `f384137e9` | 52208067720 | failure | ended in success; server, link or profile changed; typed again failed (`docker cp`: cannot overwrite the `wt` link; `wt-pacs-server-previous` already in use) |
| mutant: the `&&` after the profile's `mv` dropped | `-review-mutant-chain` `d5c8d60f1` | 52208073543 | failure | the same three |
| mutant: `page`'s `rm -rf` dropped, its `docker rm -f` kept | `-review-mutant-page` `f1819540f` | 52208080947 | failure | typed again failed (`docker cp`: cannot overwrite the `wt` link) |

Both mutants are this review's, not the worker's (theirs: the download after `docker stop`; `page` without its whole
clean start). Each agrees with the worker's table in `server-alone.md` §An update that fails on a download, and the
worker's raw rows (`docs/queue/BY-HAND-UPDATE-REPEATED/`) hold the findings that table names.

## Read

* Nothing outside the brief changed: `deploy/BY-HAND.md` (`page`, §Update, §What the proof ran), `by-hand.yml` (the
  cell; its trigger back to release-v0's), the evidence section, one line in `docs/lines/release.md`.
* The simpler form looked for: none found. `.next` then `mv` is needed for a body cut mid-transfer (a partial
  profile would fail `docker run` after the stop); removing the folder is simpler than undoing `wt`, and the way back
  already removes a commit's folder so.
* Merged onto `claude/release-v0` in a scratch tree: no conflict; line docs within 12 288 bytes; links: 3 unresolved,
  all pre-existing; comment budget ok. `scripts/gate.sh` stops here at the missing WASM build (no `wasm-pack`). CI on
  `957833509`: gate (lab), parts, deploy green; gate (product) see the Result.

## Minors (no fix row)

* m1 (*read*, not run): `page "$NEW"` for the commit already linked removes the live page's folder until `docker cp`
  refills it. Not on a path the page gives (after a failure from `docker stop` on, it says the way back), so no fix.
* m2 (*theory*): the `.next` file guards a download cut mid-body; the stand-in fails before any byte, so that part is
  not what the proof shows. The page's limits could say so; wording only, for the minors' gathering row.

## Verdict

No blocker. Ready to merge: `claude/by-hand-update-repeated`, `957833509`.
