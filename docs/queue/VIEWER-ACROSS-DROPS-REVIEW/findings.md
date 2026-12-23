# VIEWER-ACROSS-DROPS-REVIEW: findings

*2026-12-23, blind (this session wrote none of the work). Read: `claude/viewer-across-drops` at `1ae4e062b` (PR 721, draft,
into `claude/short-drops`), the page `docs/transport/evidence/redial-after-a-drop.md`, `lab/redial-after-drop/`,
`.github/workflows/redial-after-drop.yml`, `client/transport/downloader.js` at that commit, runs 51269629676, 51271657487,
51273372010 (GitHub API).*

## What holds

* **Pushed before the first counted run.** `b4296c847` (06:47:50 UTC) pre-registers §1 and §2; the counted run 51273372010
  was created 07:11:41 UTC at `d4ad37cc7`. `b4296c847..ddaf7fde0` changes no prediction and no threshold: it replaces the
  `session path` read by `ask written` (the server logs a session only at its end, *measured* in the setup run), names the
  Chrome page's hash pin and adds the setup section. Disclosed in the page.
* **The rows are what the page says.** 18 rows, the seeded order (1223) interleaving both browsers and three cuts, one
  void (order 0, Safari `removed-3s`, the WebDriver's `DELETE` answered 404). Versions in `where.txt` match.
* **The numbers recompute.** `summary.py` over the committed rows reproduces `summary.txt`, and an independent read of
  `rows.jsonl` against `server.log` gives the same: Chrome control R−0.05 to R+0.03 s; `removed-3s` R+2.06 s 3 of 3;
  `removed-20s` R+0.35/0.60/0.76 s; Safari control unpainted 3 of 3 (asks R+12.91–13.00 s; the three sessions that end
  at shutdown with `fill_misses=1 tile_misses=6` are one session a round, so "on the same session" holds); Safari
  `removed-3s` R+2.93 s 2 of 2; `removed-20s` R+17.98–19.07 s. The re-ask: in all 11 cut rounds frames 1–4 (0-based) are
  written before the owed one on the session after the restore. 0 `error:` in cut rounds.
* **The decision (b) holds** on the measured paint alone: Chrome's 2.06 s is past the pre-registered 1.5 s, 3 of 3.
* **The workflow** keeps the file's *CI machines* rule (push to the row's branch only, `contents: read`, no secret,
  actions pinned by commit, rows as an artifact, no existing workflow touched). Nothing outside `lab/`, `docs/` and the new
  workflow changed. Comment budget passes on the three new scripts; `docs/lines/transport.md` is 12 288 bytes, at the
  limit, on the tree (which already holds `claude/short-drops`).
* **The scope** is stated (one macos-26 runner, loopback, behaviour; no phone's time).

## B1 (blocker): the verdict's mechanism, and the fix it points to, are not what the rows show

The verdict reads Chrome's 2 s as "a dial in flight at the restore, its handshake through about 2 s later" (*derived*),
and the owner's paragraph says the reconnect "seems to wait on a connection attempt made while the network was gone
instead of starting a fresh one". `REDIAL-AFTER-DROP-FIX`'s option (2) is built on it. The committed `server.log` against
`rows.jsonl` shows (*measured*, times from R):

| round | handshakes the server saw after the restore | serving session's asks |
| --- | --- | --- |
| order 6, Chrome `removed-3s` | R+0.89 `handshake: aborted by peer` | R+2.03 |
| order 7, Chrome `removed-3s` | R+0.95 `handshake: aborted by peer` | R+2.01 |
| order 13, Chrome `removed-3s` | R+0.16 `the cryptographic handshake failed: error 46`; R+0.94 `aborted by peer` | R+2.03 |
| order 16, Safari `removed-3s` | R+0.17 `the cryptographic handshake failed: error 46` | R+2.90 |

So a handshake crossing the restore **reaches the server** within R+0.16–0.95 s and is **refused or ended by the client**
(TLS alert 46 is `certificate_unknown`, RFC 8446 §6.2), in 4 of 5 counted `removed-3s` rounds; the serving dial follows
about 1.1 s later. *Derived* from `downloader.js` (`resume()`: a dial that rejects sleeps `redialMs` 1 s, then dials again):
R+0.9 + 1 s + a loopback dial ≈ R+2.0, which fits; a dial held for its whole `dialMs` (5 s from about the cut's
+0.1–0.4 s, so failing at R+1.9–2.2 s, then 1 s) would put the paint at about R+3 s, which does not. The page shows the
R+0.9 line in its Results and then derives the opposite; the two `error 46` lines are not reported at all. Not
determinable from these rows: why the client refuses the handshake (a dial whose local address was chosen while the
alias was gone, a certificate check, or a second connection attempt), which needs the client's own trace of each dial
(start, end, error name).

Fix (VIEWER-ACROSS-DROPS-FIX): correct §Verdict's mechanism sentence and the owner's paragraph in place from the rows,
report the `error 46` and `aborted by peer` handshakes in §Results, and say what decides the cause; no new run. The
REDIAL-AFTER-DROP-FIX brief is given the same reading (an addendum) so its options start from it.

## Minors

* **m1** The rig loses a finished round when its cleanup fails: in `one_round`, `call(... "DELETE" ...)` in `finally`
  raises and replaces the returned row, so order 0's reads are gone, not only its cleanup. Keep the row and note the
  cleanup error (for the next rerun on this rig).
* **m2** Safari `removed-20s`: in 2 of 3 rounds the paint follows its `ask written` by about 1 s (R+18.09→19.07,
  R+17.97→18.97) against ≤0.02 s elsewhere; unremarked. For SAFARI-STEPPING-STALL.
* **m3** The setup bullet says Safari's control asks went "on a new session"; the counted rows read the same session
  (above). One of the two is wrong for setup run 2; the page should say which it read, or drop "new".

## Gate

`scripts/gate.sh` not run here (the change is `lab/`, `docs/` and one workflow; the worker's container lacked the WASM
pkg, and so does this one); the line-doc size and comment-budget steps were run on the tip and pass.

Not ready to merge: B1 first.
