state: done
started: 2026-12-26 06:23 UTC
heartbeat: 2026-12-26 07:08 UTC
by: HuAJGSrk
outputs: claude/links-phone-kit 696be90d0, PR 971, run 51909589576

## Plan

*Decides, once run on the S23:* `ws` (the loopback socket) stays on the bar (processor a GiB and the asked frame against the page's own WebTransport, decode off and on) → the first version keeps it; it does not → the port or the journal, whichever costs less in total (processor a GiB, decode on).
Simplest first, on `claude/links-phone-kit` (ring-fewer-notices 483587898 + link-total-cost 59ec723c4 merged, both reviewed):
1. `android.sh` as the one command: resumable (a visit counts only once its `visit.json` is written; a lost device stops the run without writing one; the same command again skips the done visits), a phone check before anything (mobile data off, WebView version, charging state recorded), a time budget so the sitting stays under 25 min.
2. `table.py`: rows as JSON → the verdict table and the pass bar's outcome, tested and mutated.
3. `link-total-cost.md`: the phone's sitting pre-registered (decision, pass bar, void rule, budget, the person's steps) before any run; §On a phone corrected in place.
4. `links-phone-kit.yml`: the kit (APK, both ABIs, SHA256SUMS, no `10.0.2.2` in it) and a dry run on the emulator from the artifact by the page's steps, interrupted once and resumed; zero misses asserted.
Ruled out: battery off the charger (the cable charges it and 1 % is too coarse in 25 min; recorded, not judged); a phone run (none here).
Checked by: the tests, the dry run's table, the gate's steps this container can run.

## Resume

2026-12-26 06:49 UTC: run 51909589576: refusal and cut steps green, the resumed command running; next: read its artifact
2026-12-26 06:42 UTC: run 51909589576 in progress (kit, then dry run); line doc drafted uncommitted; next: read artifact links-phone-kit-dry-run
2026-12-26 06:31 UTC: page §The S23 sitting pushed at 27529b50e (before any run); kit+dry run workflow at ee0e98577, run 51909589576 in progress; next: wait for it, read dry-run artifact, commit rows, line doc, PR, gate
2026-12-26 06:28 UTC: android.sh resumable+budget+warm-up, table.py+tests pushed; next: link-total-cost.md §The S23 sitting pre-registered, then links-phone-kit.yml (kit + emulator dry run)
2026-12-26 06:24 UTC: branch claude/links-phone-kit from ring-fewer-notices 483587898 + link-total-cost 59ec723c4 merged; next: plan, read android.sh/kit.sh, write phone plan page
2026-12-26 06:23 UTC: claimed. Next: the brief.

## Result

Done. `claude/links-phone-kit` at `696be90d0` (draft PR 971 into `claude/ring-fewer-notices`; from `483587898` as RING-FEWER-NOTICES-FIX-REVIEW left it, with `claude/link-total-cost` `59ec723c4` merged in, both reviewed).
Pre-registered before any phone run at `27529b50e`: `docs/app/evidence/link-total-cost.md` §The S23 sitting. The bar: `ws` within 1.10 × `wt` in processor a GiB and in its asked frame (× 1.10 or + 1 ms), decode off and on. If it misses, the lower of `port` and `journal` in processor a GiB decode on leads. Also there: what counts, a 25-minute budget, Q1–Q3 (*theory*: `ws` off the bar by its asked frame, `journal` leads), and the person's steps. §On a phone is superseded in place.
Kit: artifact `links-phone-kit` of run 51909589576 at `ee0e98577` (APK, both ABIs, certificate valid 13 days, series, SHA256SUMS, no `10.0.2.2`). The command: `ROUNDS=2 BUDGET_S=1380 OUT=phone lab/link-total-cost/android.sh kit aarch64`. It is resumable, refuses while mobile data is on, and ends by printing `table.py`'s table and outcome. `table_test.py`: 6 tests, 6 mutants caught.
Dry run (the same run, job `dry-run`, *behaviour*): the kit was downloaded and the page's steps followed on one android-36 x86_64 emulator (WebView 162, `dbts_a1`). The command refused with mobile data on (exit 2). The cable was pulled during the third visit (a stand-in `adb`; the device's own side of an unplug is not reproduced) and it stopped (exit 75). The same command again redid the cut visit and finished: 20 of 20 visits counted, 14.4 min. The emulator's table gives `ws` off the bar by its asked frame and `journal` leading; these are not a phone's numbers. Rows: `docs/app/evidence/link-total-cost/dry-run-51909589576-ee0e98577/`.
Found and fixed: the merge left `wakes.py` on a name `read.py` no longer has (its tests failed). Found, and handled for the phone with an uncounted first visit: under the merged `read.py`, run 51858124745's first two visits are misses, where `ring-fewer-notices.md` says no miss. That is a wording minor for the gathering row; no number moves by more than one visit of five.
Not in the sitting: battery off the charger. The cable charges the phone, and 1 % of level is about the whole sitting's draw.
Gate: `--quick` stops at prerequisites here (no WASM client). By hand: comment budget green, check_links the base's 5 unresolved, line doc 7 364 B. CI's gate did not run (the PR is not into the release).
In plain words: the phone visit is ready. One command on a laptop runs every link on the S23 in under 25 minutes, and the phone serves its own frames, so no network or mobile data is used. If the cable comes out, the same command picks up where it stopped. At the end it prints a table and one sentence saying whether the simple local socket is good enough on that phone, or which leaner link should replace it. A full rehearsal on an emulator worked end to end.
Owner: run the kit on the S23 by §The S23 sitting's steps before about 2027-01-08, when its certificate expires.
