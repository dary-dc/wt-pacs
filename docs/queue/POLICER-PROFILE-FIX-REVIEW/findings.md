# POLICER-PROFILE-FIX-REVIEW: findings (2026-12-23)

Blind review (the measure queue's §Reviews) of POLICER-PROFILE-FIX: `claude/policer-profile-fix` `77b6ff286` (PR 722) into
`claude/h2-arm-build` (`eec49a941`, the merge base). Read against its brief and POLICER-BUNDLES-REVIEW's B1. Not merged.

## Rerun (measured)

No `tc` or `ip` in this container, so the claims ran on a GitHub-hosted runner from `claude/policer-profile-fix-review`
(`f937feb13`, workflow `policer-profile-review.yml`, push to that branch only, `contents: read`): run 51281031109, kernel
7.0.0-1018-aws, iproute2 6.1.0 (the fix's run was on 7.0.0-1020-azure). Outputs in `run-51281031109/`.

* The fix's test passes: sends of 3/7/24/32 datagrams of 1 200 B, bucket full, 5 trials: 3/7/24/26 every trial; matchall's
  rule hits 330 for 330 datagrams; the 200-burst check 27 back (20 to 120 asked). Same numbers as the fix's run 51278658988.
* The fix's two mutants redone, each killed at its intended line: the old queue below netem (every send 2: "cut a send of 3
  that fits its bucket: 2"), a `clsact` egress police (21 decisions; the fix's run saw 20; its regex `2[0-9]` allows both).
* The reviewer's mutants: burst 64kb is killed by the arguments' check; with that check moved to 64Kb as well, by the new
  check ("passed a send of 32 whole or not at all: 32"); `conform-exceed pipe` (no drop) by the existing check (200 of 200).
* `mtu 64kb` dropped: the policer's checks pass unchanged (3/7/24/26, 330 for 330): a product datagram (1 242 B on the wire)
  is under police's default cell limit (about 2 kB, **theory** from iproute2's 2 047 B rate table). It only lets the bundle
  mutant pass whole bundles, so it is harmless, not needed by the product on a 1 500 B MTU. (That step's later checks failed
  on a file the reviewer's copy left out, `link-profile.sh`, past the policer's.)

## Read

* B1 is closed: decisions are counted per datagram (rule hits, not the action's packets, which count a bundle's datagrams: the
  fix's own finding, seen again here), and a send larger than the bucket arrives in part (26 = 32 768 ÷ 1 242, **derived**).
* Placement right: the splitter `tbf` (7a71) segments and enqueues each datagram into its child, now the `prio` 7a73 whose
  matchall polices it, then netem `limit 1000`; other profiles keep netem straight under the splitter (diff read).
* Nothing outside the brief: the helper (`policer()`, `apply()`, `show`), its test, a new workflow (actions pinned by commit
  as elsewhere), `lab-host.md` §10 corrected in place with the old form named, the line doc, the rows. Comments within the
  file's style, each with a `docs/` pointer.
* Simpler form looked for: the brief's option (2), a `tbf` above netem, still queues (its `limit`) and so is not a policer
  on arrival; a `police` action is the plain form. None simpler found.

## Minors (none blocks)

* m1: `lab-host.md` §10 points to `h3-fetch.md` for the rows measured under the old queue; that section ("Bundles behind the
  host's policer") is on `claude/policer-bundles-doc`, not on `claude/h2-arm-build`: the link resolves, the section arrives
  only when that branch merges.
* m2: the kernel and `tc` version quoted in §10 are in the run's log, not in `lab/host/rows/policer-profile-2026-12-23/`
  (`test.txt` starts after `uname -r; tc -V`).

ready to merge: claude/policer-profile-fix, 77b6ff286
