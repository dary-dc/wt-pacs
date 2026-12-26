# LINKS-PHONE-KIT-REVIEW: findings

Blind review of `claude/links-phone-kit` `4f38c5e7f..696be90d0` (draft PR 971 into `claude/ring-fewer-notices`), against
LINKS-PHONE-KIT's brief and plan. 2026-12-26, a session that wrote none of it. Nothing merged, nothing pushed to the branch.

## What was rerun, and holds

* **The merge** `4f38c5e7f` redone (`483587898` + `59ec723c4`, `git merge --no-ff`): clean, its tree identical.
* **Pre-registration.** §The S23 sitting pushed at `27529b50e` (06:31:02 UTC), before the kit's commit `ee0e98577`
  (06:31:17) and its run 51909589576; since then the section gained only the dry run's subsection and the plain words.
* **The kit, from its page alone** (artifact `links-phone-kit`, id 17897492203, of run 51909589576, fetched by the REST
  API: `gh run download` is not offered to this session): `sha256sum -c SHA256SUMS` passes; the certificate is
  `CN=localhost`, SAN `localhost` and `127.0.0.1`, valid 2026-12-26 06:36 to 2027-01-08 06:36 UTC (13 days); both ABIs'
  `series-server` and `loopback-relay` are ELF for `/system/bin/linker64`; the APK has its v2/v3 signing block, is
  debuggable (`run-as` needs it) and carries both ABIs' carrier; `10.0.2.2` is in none of its files nor its dex.
* **The command, with a stand-in `adb`** (no device, no KVM here, so no emulator: steps 2 to 5 on a device were not
  run): mobile data on → exit 2 before `adb install`; mobile data off → it goes on to install; one byte added to a kit
  file → `sha256sum` stops it before any `adb` call. `bash -n` clean.
* **The numbers.** `table.py` over the dry run's `visits.tar.gz` and `device-arms.txt` prints `table.md` byte for byte;
  `read.py` gives `rows.jsonl` byte for byte. `table.py` over run 51858124745's committed visits gives Q1–Q3's emulator
  figures (0.953 and 0.957 × `wt`; 23.55 against 19.85 ms and 62.1 against 38.7; journal 0.747, port 0.837).
* **Tests.** The five `lab/link-total-cost/*_test.py` pass. Mutants: two minimums read `max` → `min`, the ratio to
  round 1's base, `ROUNDS_NEEDED` 0, the 1.10 widened, the heat rule off: each caught.
* **Gate steps this container runs:** comment budget ok; `check_links.py` 5 unresolved, the base's same 5; every line doc
  within 12 288 B (`app.md` 7 364 B). `--quick` stops at prerequisites (no WASM client). CI's gate did not run (the PR is
  not into the release).
* **The workflow:** push to `claude/links-phone-kit` only, `contents: read`, no secret, every action pinned by commit
  as `gate.yml` pins them.

## B1 (blocker): the asked-frame half of the bar judges the server's controller against a Rust QUIC receiver, not the link

The bar fails `ws` when its asked frame is over `wt`'s × 1.10. Under the server's default `bbr` every arm but `wt`
receives through a Rust QUIC client (the relay's for `ws`, the carrier's for `port`, `shared`, `journal`), and
`docs/native/evidence/asked-frame-steps.md` §Verdict (`claude/links-phone-kit` at `696be90d0`)
says verbatim: "under its default `bbr`, a frame asked alone reaches a Rust QUIC client (the carrier's, the relay's) at
the loopback's rate, faster than that client drains its 256 KiB socket, and the socket drops" and "**The server's loss
bound, `bbr-bound`, already in the server, removes the steps** in every Rust-client arm". Q2 predicts `ws` off the bar
for exactly that reason. So the expected outcome replaces the socket with `port` or `journal` for a cost they pay too,
and the leader's own asked frame is never judged. *Measured, emulators, ratios on one runner:* the dry run's asked frame
decode off is `ws` 43.2, `port` 42.4, `journal` 35.6 against `wt` 17.3 ms; in run 51858124745 `ws` 23.6, `port` 51.3,
`journal` 66.6 against 19.9. The decision the row exists for is then made by the receiver, and on those runs it would
pick a link whose asked frame is no better, or worse, than the one it replaces. No phone run has happened, so nothing is
void yet.

*Fix, simplest first (the fix row's to choose and pre-register again, in place, before the phone's run):*
(1) the sitting under `CONGESTION=bbr-bound` for every arm (already in `android.sh` and the server), so the asked frame
measures the link; the server's default stays with the row that decides it; (2) keep `bbr`, judge `ws`'s asked frame
against the native-carrier arm it would be replaced by (`port`: the same Rust QUIC receiver, a different link), and the
leader's asked frame by the same half; (3) drop the asked-frame half from this decision and show it only. Either way
Q2 is restated, and the outcome's second branch names the leader only if it holds the halves `ws` failed.

## Minors (for the gathering row; none blocks)

* **m1, test gaps.** Four of §Counted's and the bar's rules survive their mutant: a visit `read.py` marks a miss still
  counted (`return not row["miss"] and` dropped); the 15-minute rule dropped; the bar read for decode off only (decode
  on dropped from the loop); the leader read decode off. The code does each right by reading; the six tests do not pin
  them, because their fixtures are symmetric in decode and hold no miss and no long visit.
* **m2, a second way.** `table.cells` and `wakes.verdict` compute the same per-arm medians (processor, UI thread,
  renderer main, PSS, asked frame), differing in the base arm (`wt` against `ws`); one function taking the base would do.
* **m3, the steps.** Step 1 names `gh run download`, and the command needs `adb` on `PATH`; the owner's run card keeps
  `adb` at `~/opt/platform-tools/adb` (`docs/phone-rows/run-card-2026-12.md`). A clause: "adb on `PATH`", or the
  artifact's page link for a laptop without `gh`.
