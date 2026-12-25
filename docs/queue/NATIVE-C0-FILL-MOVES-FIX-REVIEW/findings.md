# NATIVE-C0-FILL-MOVES-FIX-REVIEW: findings (2026-12-25)

Blind (this session wrote none of the work). Read: `claude/native-c0-fill-moves` at `1e2acf5dc` (PR 860, draft, into
`claude/native-keep-alive-late-route`) against `1e2acf5dc^`; the ledger's `docs/queue/PHONE-SHORT-SITTING/page.md` at `fbf4f3ee9`
against `f5c0dff6a^`; the fix's brief and `NATIVE-C0-FILL-MOVES-REVIEW/findings.md` B1, m1, m4.

## Attacked first: does Sitting 3's server carry `ad291e2c1` wherever it runs C0 on the fill?

Sitting 3, as finally written, runs C0 nowhere: its one command is `--arms D1,E-os` with no `--fill-arms`, and `phone.py` comes
from `claude/native-keep-alive-arm`, whose `phone.py` has no `--fill-arms` (checked: only `--arms`), so its fill rounds run D1
and E-os. No other sitting on the page names C0 or `--fill-arms` (grep). So no C0 fill round runs on a server without the patch.
The condition for their return names a server image "built at a commit carrying `ad291e2c1`" and a `phone.py` with `--fill-arms`.
`git merge-base --is-ancestor ad291e2c1`: no on B5 `0e3174c89`, `origin/main`, `origin/claude/release-v0`; yes on
`claude/native-keep-alive-arm`, `claude/native-keep-alive-late-route`, `claude/native-c0-fill-moves`. B5's `scripts/patch_crate.sh`
lists quinn-proto's `probe-every-space reply-repeated-initial`, no `bbr-min-rtt-from-start` (0 matches). **No blocker.**

## The rest

* B1 closed: `c0-fill-moves.md`'s rule and verdict, `migration-arms-emulated.md` (two places) and `native-migration.md` §5.3 say N keeps
  no C0 fill round until its server carries `ad291e2c1`, each with its *was*. The diff touches four docs only (no code, no rows).
* m1 recomputed from `runs.tsv` (*derived*): first `cell` sends at 50 ms or later, `new` 17 of 20 and `old-client` 18 of 20 = 35 of 40;
  every move without the patch (`old` 2, `old-server` 3) below 50 ms. Deaths without the patch: `old-server` 17 + `new-nopatch` 20 =
  37 of 40, as the verdict and the ledger say (a different count from m1's; both right).
* m4 closed: the plain words say the fix is on no release branch yet.
* Ledger: Sitting 3 back to 72 cycles, about 67/95 min, 1.6–2.4 GB, the command without `--fill-arms`; equal to the text before
  `f5c0dff6a` but for the points below.
* Checks: `phone_test.py` passes on the scratch merge onto `claude/native-keep-alive-late-route`; line docs within 12 288 bytes there;
  comment budget ok. `scripts/gate.sh --quick` stops at its prerequisites here (no `client/transport/wasm/pkg`, log `gate.log`), and
  CI did not run (PR 860's base is not `claude/release-v0`). The fix changes no code, so no mutant is owed.

## Minors (no fix row: doc wording, for the gathering row)

* **m1.** Sitting 3's time line had "(two arms; 108 for three, 2026-12-24, until the keep-alive arm left)"; `f5c0dff6a` dropped that
  *was* and `fbf4f3ee9` did not restore it. A retracted figure dropped, not corrected in place.
* **m2.** The return line could name the route to the image it waits for: whether the release's server takes the patch is
  BBR-START-FOR-RELEASE's (its brief), and an image from `claude/native-c0-fill-moves`'s lineage also changes quinn-proto's other
  patches (`port-only-mapped` for B5's `reply-repeated-initial`), so B5's replacement is more than this one patch.
* **m3** (*theory*, no action here). Sitting 3's D1 and E-os fill rounds also run on B5 without the patch; `first-version-trial.md` §5
  measured ProbeRtt at the start of 72 of 72 traced connections without it, a moved path's controllers included, so both arms carry
  it. Its fix is BBR-START-FOR-RELEASE's, already queued: nothing new to append.

ready to merge: claude/native-c0-fill-moves, 1e2acf5dc (into claude/native-keep-alive-late-route; not merged, as the row says)
