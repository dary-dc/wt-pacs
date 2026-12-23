# SHORT-DROPS-REVIEW: findings on PR 715, `claude/short-drops` at `b9f2cc826`

Blind (by `4YnJVXap`; SHORT-DROPS was `4nJQXWzB`), 2026-12-23, by §Reviews of `docs/queue-measure-2026-12-22.md`.

## What was checked, and held

* **Page before the run.** Page and predictions at `f91cccf2e` (05:19); counted run 51258222926 at `91658dd4e`, created
  05:39:30, success (`gh api .../actions/runs/51258222926`). `git diff f91cccf2e HEAD` on the page removes only the two
  "(Filled by the run.)" placeholders and widens one limits sentence; P1–P7 and the protocol unchanged. The rig's change
  between them (`1d4d978cd`: the cut through `dataset`, not a global) followed setup run 51256934065, as the page says.
  `8fc870f1a` after the run touches only `summary.py` (the reader), not the rig.
* **Rows are what the page says.** 378 rows, 63 a job (36 asking, 27 quiet), every (arm, cut, mode) 3 a job, no
  `error`, `online` empty in all 378; order shuffled by `random.Random(1223)` (`drive.py:109`), arms and cuts interleaved
  within each mode. The six artifacts' `rows.jsonl`, downloaded by `gh api`, are byte-identical to the committed ones.
* **Recomputed.** `summary.py` over the committed rows reproduces `rows/summary.txt` exactly; an independent reader
  (scratch, not committed) gives the page's table: `wt` removed-3s asking closed Chrome 0.11–0.32 s, Safari 0.05–0.11 s,
  Firefox served R+0.43–1.06; removed-20s quiet Chrome closed 14.79–15.07 s; Chrome `h3` removed-20s `TypeError` at
  8.09–8.35 s; Firefox `h3` HTTP/2 connects 4.06–4.09 s; 54/54 controls, 18/18 P3, 108/108 P5. `server.log` `timed out`
  counts 9/9 Chrome, 6/6 Safari, 0/0 Firefox, as written.
* **Sources.** Fetched and matched verbatim: RFC 9000 §10.1; Li et al. SIGCOMM '21 (23%, 70.8%, 94%, "over 10 outbound
  TCP segments"); Chromium `377fd61` `quic_chromium_packet_writer.cc:188–190`, `dedicated_web_transport_http3_client.cc:836,857`,
  `quic_context.h:157,160,163`; QUICHE `75bf985` `kPingTimeoutSecs = 15`, "presumably borked"; neqo `08a0013` `idle.rs:103`.
* **Fixtures.** The claims stay on two macOS runners, loopback alias and `pf`, behaviour only; no time given as a phone's;
  the Firefox split is labelled theory. Workflow: own branch only, `contents: read`, no secret, actions pinned as `gate.yml`.
  Line docs within 12 288 bytes on the merged tree; links as on the base (3 unresolved, all on the base); comment budget ok.

## Blocker

* **B1. The gate is red on the branch: `scripts/check_personal_paths.sh` fails** on the six committed
  `lab/short-drops/rows/*/caddy.log`, each holding `/Users/runner/Library/Application Support/Caddy` (its autosave and storage lines);
  on `claude/apple-network-change` the same step prints "no personal path". The result's "Gate not run" missed it; the step
  needs no WASM build. Nothing cites `caddy.log` (Caddy's version is in `where.txt`). Fix in SHORT-DROPS-FIX.

## Minor (gathered into the fix row, since it exists)

* **m1.** §Runs: the counted run "05:39–06:25 UTC"; the run's `updated_at` is 06:12:45.
* **m2.** Safari `h3` removed-20s, "the retry after the restore served on a new connection": its `connectMs` is negative
  in 6 of 6 (−6 to −85), so the rows do not show new or reused there; and §Results' "new connection is read for Chrome and
  Safari only" needs that exception.
* **m3.** §3 "a drop that keeps the address (the commonest on mobile, §1)": §1's source gives the bulk of lost *time*
  (94 %, from a detector that sees only stalls of a minute), not the commonest drop; say "the bulk of mobile's lost time",
  as §Protocol does.
* **m4.** `docs/transport/design.md`: "Firefox 162 rides a lost address, sends and all" carries "macOS runners" but not
  "a loopback alias", which the page's own scope and theory (an unconnected send rerouted) make the condition.
* **n1.** Safari's `fetch` arm ran HTTP/2 (Alt-Svc not taken) but for the 20 s retries on `macos-26`: Safari's HTTP/3
  `fetch` is not measured. The page says so; no way to force it was found here either. Not a fix.

Verdict: one blocker (B1); the measurement itself holds as written. Fix rows SHORT-DROPS-FIX and its review appended;
VIEWER-ACROSS-DROPS re-pointed to SHORT-DROPS-FIX-REVIEW done.
