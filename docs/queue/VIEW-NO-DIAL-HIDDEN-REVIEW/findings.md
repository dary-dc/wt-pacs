# VIEW-NO-DIAL-HIDDEN-REVIEW: findings (2026-12-27)

Blind: this session wrote none of the work. Reviewed `claude/view-no-dial-hidden` f9c22fb12, draft PR 1053 into
`claude/view-dials-while-hidden` (its base is an ancestor: no conflict). Not merged, as the row says.

## Pre-registration (read from GitHub's push activity)

* 03:22:48 UTC the branch is created at 3b9d62f2b (the page's §The fix, its prediction and refutations).
* 03:23:10 UTC push of 41ca5098a (the fix, the mutant patch, the workflow); CI 52050157120 created 03:23:12 at 41ca5098a,
  the workflow's only run (`actions/workflows/view-no-dial-hidden.yml/runs`).
* `git diff 3b9d62f2b f9c22fb12` on the page only appends (§The fix's results): the prediction is unchanged.

## Counts recomputed (*derived*, from the committed rows of `run-52050157120-41ca5098a/`)

* `hidden.py` rerun on a copy: 15 of 15 "as predicted", `hidden.json` byte-identical.
* This review's own count (`count.py`, the app's notes from `rows.jsonl` between its `pause` and `resume` events):
  * fix, owed (6 visits): no dial note of any kind (begun, failed, dialled) while hidden. At the return `view dial after 0 ms`
    in the same ms as the `shown` note, `view dialled` 8-24 ms later at home (return at 0.44-0.59 s) and 7-14 ms with the
    screen off (0.05-0.08 s). Fill 56 of 56 in all six, from 20-42 held at leaving.
  * fix, whole (6 visits): no dial note hidden or in the 30 s after the return.
  * mutant `screen-off-unchecked-owed` (3 visits): 5 dials begun hidden, at 26.8, 57.8, 88.8, 119.8, 150.8 s (first at wait 0,
    then each failure at 30 s + 1 s wait); the 5th fails 0.47-0.55 s after the return, its retry is aborted by the
    keyguard's hide at 0.55-0.68 s and another begun at once, dialled 24-46 ms later. As the page says.
* Host capture (`host/udp.txt`, port 4433, by the host's clock): 0 client datagrams at the server's port from 8 s after
  leaving to the return in all 15. The server's 1-2 datagrams counted in the window sit at the return's own millisecond
  (to the pre-leaving session's port, at `backMs` rounded): a boundary of the window, not traffic while hidden.

## Hidden dial told apart from the return's

Each dial is noted when begun with its wait, and an abort in the wait is noted; `dial_starts` drops a dial aborted inside
its wait. On the fix the hidden window holds no dial note at all, and the return's dial note shares its millisecond with
the `shown` note, so it is begun by the return, not carried over from before the freeze. In the mutant the counted hidden
starts are 31 s apart and the return's is a separate note after the `shown` note.

## Code

* `whole.rs` `serve`: one `shown` flag from the `Ask::Shown` it already got, in both dial conditions; a hide aborts the
  dials in flight (`abort_dials`, shared with the network change, which it replaced inline); the waits go to zero on each
  `Shown`. Matches the brief's plan (1); plan (2) not built, as its *Decision* says. No simpler form found.
* `shown-unchecked.patch` strips only the view dial's `shown`; `git apply --check` passes for it and for the regenerated
  `dial-awaited.patch` at f9c22fb12.
* Outside the brief: `docs/transport/design.md` one line (the hidden clause now says the fix), `docs/lines/native.md`,
  the new workflow (push to its own branch, `contents: read`, actions pinned by commit, no secret). Nothing else.
* Comment budget ok on `whole.rs`, `hidden.py`, `whole.sh`. Line docs: only `docs/lines/release.md` over 12 288 bytes, on
  the base already.
* Not run here: `cargo check` stops at the build's prerequisites (no `libdecode.so`); the full gate (no WASM client). CI
  built both APKs in the counted run. CI's gate did not run (PR not into `claude/release-v0`).

## Minors (none blocks)

* **m1.** The exact series' dial also takes the `shown` check, but no visit asked an exact frame (exact 0 in each fill status the
  rows hold) and the mutant leaves it in: that half is read in the code only, not measured. The page's *The change* states
  both; its results should scope the measured claim to the view's dial.
* **m2.** A hide aborts a dial already in its handshake, so the keyguard's hide-and-show 0.5-0.7 s after a screen-off
  return would restart a handshake begun in that half-second. Not seen on the fix (its dials had completed by then, 7-24 ms);
  noted for a slower network, nothing to do now.

## Verdict

No blocker. ready to merge: claude/view-no-dial-hidden, f9c22fb12 (draft PR 1053 into claude/view-dials-while-hidden).
Fixtures: the run's own (the demo's dbts_a1, one Android 36 x86_64 emulator, one ubuntu-24.04 runner); behaviour only, no
phone's time; iOS not run.
