# SAFARI-DRAWS-RELEASE-REVIEW: findings (2026-12-24, blind)

Reviewed: PR 787, `claude/safari-draws-release` at `a3021f76d`, against its brief (queue-measure-2026-12-22.md
§SAFARI-DRAWS-RELEASE) and §Reviews. The reviewer wrote none of it.

## Checks

* **Pushed before the first counted run** (*measured*, GitHub's API): `74fd07546` (the probe and P5) created its run at
  00:46:40 UTC, cancelled pending; the counted run 51476198867 was created 00:46:56 on `9a9421433`, which differs from
  `74fd07546` only by the setup rows (`git diff --stat`: 4 files under `rows/setup/`). §1–§3 of the page are byte-identical
  at `74fd07546` and at the tip. The first page (`813089043`) predates every run; P1–P4 unchanged since; the probe and P5
  were added after the setup runs and say so. Holds.
* **The rows are what the page says** (*derived*, from `lab/safari-draws/rows/counted/`): 24 rows an image, 8 arms × 3
  rounds; the order equals `random.Random(1224).shuffle` of draws.py's arm list on all three images. Versions match §4's
  table (`where.txt`). Holds.
* **The numbers recomputed** (*derived*): Safari's reader waits, Δ between points less 2 s (steps), 10 s (return), 0 (jump,
  the step after the return, as `reader_part` paces them): 31 of 72 over 10 s, 13.1–16.9 s, step-3 12, jump 12, back-home
  7; Chrome's 36 at most 1.1 s. The last point's status "received 80, exact 80" in 6 of 6 Safari reader rounds an image;
  12 of 12 Safari checks end "the WebGL2 context was lost"; Chrome 18 of 18 on the two Apple-silicon images; the probe
  0.0 % for each Safari canvas there, 100 % in Chrome; reader screenshots 0.03–0.98 %. A frame number without " · …" is a
  paint the worker answered without error (`painter.js` rejects a `painted` carrying an error), so "shown" holds. All hold.
* **Inside the fixtures**: the verdict names two images, Safari 27.2, loopback, one frame repeated, no real Apple GPU, no
  iPhone, `macos-15-intel` void. Holds.
* **An arm below its best**: none found. Both Safari transports are served alike (one page each); Chrome is a control
  only, on WebTransport.
* **Outside the brief**: no product file changed (`server/`, `client/` untouched); the macOS build swap is in
  `lab/safari-draws/macos_build.py`, applied on the runner only; the workflow is new, push-to-its-branch only,
  `contents: read`, no secret, actions pinned by commit.
* **Gate on the merged tree** (*measured*, CI): `claude/release-v0` `8d8f81d40` merged `--no-ff` with the branch on
  `claude/release-safari-draws-review`: at `c1d6b3c6b` lab, native, deploy green, product red at the line-doc size only
  (run 51490289659); at `11a2919db`, the line doc trimmed, product and deploy green (run 51491801233). This container's
  gate stops at its prerequisites (no WASM client build, `gate.log`); links (the base's 3), comment budget, personal paths
  pass here by hand.

## Minors (no fix row: §Rules of this file)

* **m1, a wrong point number.** §2's setup paragraph, §4's table ("from point 3 or 4 on") and P3's line ("the loss came at
  point 3 or 4") say the loss came at points 3 or 4. The rows put the first "context was lost" at `step-3` or `step-4`,
  that is point 2 (the three steps), in 12 of 12 rounds. The verdict does not move.
* **m2, what a derived wait holds.** "Waits after the key press" include the previous point's WebDriver screenshot, whose
  time no row records; Chrome bounds it at about 1 s for Chrome only. That the ~15 s is the worker's hold rather than
  Safari's screenshot call rests on the status line's loss and on step-4's 2.5 s after step-3's screenshot, not on a
  timed screenshot. "Between points" is the exact wording.
* **m3, the line doc over its size on the merged tree.** `claude/release-v0` moved to `8d8f81d40` (#782, 01:59 UTC) after
  the row's line-doc commit; the merge conflicts in `docs/lines/release.md` (`## In flight`: the release dropped the
  gathered-fixes bullet the branch kept). Resolved by keeping the Safari bullet only, the file is 12 362 bytes, over
  12 288 by 74. Trimmed on `claude/release-safari-draws-review` at `11a2919db` (12 285 bytes): the Safari bullet
  shortened, two dates shortened, and a queue row's name dropped from §Merged (§Names).

## Verdict

No blocker. The page was pushed before the counted run, its rows recompute to every number quoted, the verdict stays in
its fixtures. Ready to merge: `claude/release-safari-draws-review`, `11a2919db` (the branch at `a3021f76d` merged onto
`claude/release-v0` `8d8f81d40`, the line doc trimmed); not merged here (queue-network-change §Merges).
