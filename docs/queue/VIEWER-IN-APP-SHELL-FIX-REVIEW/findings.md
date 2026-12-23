# VIEWER-IN-APP-SHELL-FIX-REVIEW: findings

Reviewed: `claude/viewer-in-app-shell` `1451d22d2..1572ef1c6` (draft PR 716, three commits), against
`docs/queue/VIEWER-IN-APP-SHELL-REVIEW/findings.md` and the FIX brief; 2026-12-23 by a session that wrote none of it. Not merged.

## Checked and holding

* **B1 closed.** §Results now names the stalled visit (iOS 18.6 round 3 *again*: 51 of 56, `fillMs null`, frame 55
  "never arrived", the 300 s deadline) and the 48 410 ms first fill beside it; "no visit timed out" and "every frame of
  every visit" are corrected in place, marked and dated. The relay logs one stamped line per event by session
  (`note()`), the server's log is kept (`server.out`, `NO_COLOR`), each iOS row carries `start`/`end`. The cause is
  not found and is said as the brief asks ("1 of 24 fills on iOS 18.6", four runs, and what would find it).
* **Named counted before it ran.** The rerun section is added in `8c013addc` (committed 06:37:31 UTC) and names "the
  `ios` job's run on the commit that adds this section"; run 51267646542 has `head_sha` `8c013addc`, created 06:37:36,
  the only run on that commit; the Android job was skipped (`[ios]`). Nothing iOS-side changed between the naming and
  the run; `ios/run.sh`'s stale-file fix came after it (`1572ef1c6`), as the page says.
* **Rows recomputed.** The committed `ios-rows.jsonl`, `relay.log` and `server.out` are byte-equal to the run's artifact
  `viewer-shell-ios`. `verdict.py` prints the page's rerun table cell for cell. An independent count over the four iOS
  row files: 18.6, 24 fills, one stalled (the counted run's round 3 *again*); 26.2, 24 visits, one a copy, 23 whole and
  exact; every read-back worst 0; rerun fills other than round 1's 14 865 ms span 3 096 to 11 120 ms ("3 to 11 s").
  26.2 round 1 *again*'s `result` equals round 1 *first*'s byte for byte; no other row in any run folder is a copy
  (the only other equal results are setup `7229143d3`'s literal `"timeout"`s). `sessions.py`: no fill session timed
  out; the four `timed out` sessions are round-1 returns; the server's log has the two QUIC timeouts.
* **M1 closed.** The theory is replaced by the DPR 2.63 reading under `client/paint/README.md`'s measured fractional
  bound, the protocol's rule still applied as written; the verdict and the line doc's owed item are corrected.
* **M2 closed on the page.** §The page and the verdict are scoped to this shell at WebViews 133 and 162, the cause
  *derived*, no source found, the smallest check named and not run (one of the brief's three options).
* **Nothing else changed.** The diff is the page, the line doc, the rerun's folder, the relay's logging (plus `rustfmt`,
  m3 of the review), the workflow (`[ios]`/`[android]` gating, `*.out` and `webview-apk.sha256` kept: m4), both
  `run.sh` (stale files removed before each launch; row times), `serve.sh`, `sessions.py`, the README. No product file.
  `cargo test` in `lab/loopback-relay` passes, `cargo fmt --check` clean; the opening-ask test's mutants are unchanged
  code. Scratch merge onto `claude/release-v0` `origin` tip: no conflict, `docs/lines/native.md` 9 691 bytes, every
  line doc under 12 288, comment budget ok. The gate does not run here: "missing
  client/transport/wasm/pkg/transport_wasm_bg.wasm" (no `wasm-pack`), log beside this file; no gate CI on the branch.

## Minor (none blocks; doc wording, for the gathering row)

* **n1.** The rerun's "Every fill's relay session carried the 56 frames … (12 sessions …)" and the FIX Result's "Each
  of the 12 fill sessions carried 56 frames": 9 sessions did (18.6's six, 26.2's three *first*); 26.2's three *again*
  sessions carried 0 (two cache reads, one the stale copy). Read "9 wire fills' sessions"; the claim it supports holds.
* **n2.** §In plain words still says the Android shell must serve over loopback "because our decoder threads' files
  slip past that hook" (M2 asked the plain words scoped too) and "probably the emulator's graphics … a real phone
  should be checked" two sentences before the added line that corrects it; "loaded all 56 pictures intact" on both
  is likewise only amended by the later line. Rewrite those sentences in place.
* **n3.** The relay's new logging and `sessions.py` have no test; the rerun's log (frames 0 to 55 per fill session)
  is their only check. Lab only.

## Verdict

No blocker. Ready to merge: `claude/viewer-in-app-shell`, `1572ef1c6`, as the fixes go; PR 716's own title still says
"do not merge as is" (the start-up guard relaxed on this branch), so it waits on the owner's word on that guard.
