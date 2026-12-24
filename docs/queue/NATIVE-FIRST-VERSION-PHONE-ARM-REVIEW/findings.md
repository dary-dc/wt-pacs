# NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW: findings (2026-12-24)

Blind review of `claude/native-first-version-phone-arm` at `e57be3345`, draft PR 829 into `claude/native-shared-switch-parts`
(whose tip `e57be3345` already contains: no merge needed, the PR tip is the merged tree). Nothing here ran on a phone or the
lab host.

## The attack first: is the phone's first-version arm the code `first-version.md` §5 ran?

Yes, at the mode's level (*stated* from the code; read with git, not run on a phone).

* §5 ran at `a748d1a71` (`first-version-trial.md` §5, CI run 51394052771), its make-before-break arm
  `first_version.py` `ARMS["make-before-break"]` = `--mode reconnect`, with `--trigger os` and the reader
  `--ask pace --pace-ms 937 --ahead 1`. The phone's `D1` = `--mode reconnect --trigger os`, `--ask pace --pace-ms 937`,
  `--ahead` at its default 1: the same mode, trigger and reader.
* From `a748d1a71` to the build `09deceb9c` (an ancestor-descendant pair), `lab/switch-client/src` changes only in
  `main.rs` (the `native` mode and imports), `native.rs` (new, `--mode native` only) and `run.rs` (the `native` early
  return; `fire` moved to a free function with the same body; tests). `path.rs` and `netlink.rs` moved into
  `client/native` unchanged (100 % renames); `transport.rs` and `redial.rs` are reached by `--mode native` only (no
  `native_client::transport` or `redial` outside `native.rs` but a test's constant). `lab/Cargo.lock`: the new crate's
  entry only. `8dc203456` (the dial off the loop) is in the build and not in `8cf66ed85`'s (B6): the row's reason for a
  new build holds.
* What the phone adds that §5 never ran, by §5.3's design and not this row's: `--network`/`--standby` and Android's
  `set_network` (`android_setsocknetwork`; a no-op off Android, so never exercised in emulation), and the standby branch
  of `destination`. The phone's event order fits §5's cells (`network-change.md` §8, 21 switches, *measured*): at
  Wi-Fi lost the Wi-Fi address goes before the default moves (so `still_assigned` is false and `D1` re-dials, as §5's
  W cells); at Wi-Fi back the cellular network lives 1.70–2.08 s past the default's move (§5's B cells keep the old 2 s).
* No counted run of §5.3 exists ("Nothing here was run", its §Fixtures and limits), so pinning the build now
  re-registers nothing: the Wi-Fi-appears rule names make-before-break, which `09deceb9c`'s `D1` is.

## Claims rerun

* CI run 51666172183: head `09deceb9c3d4`, branch `claude/native-first-version-phone-arm`, the new workflow, `push`,
  success. Its artifact 17801162304 downloaded: `switch-client` SHA-256
  `23bf891b90e4a115dfc351f4550039bc27f254facc19f6d887456474f383303a` (recomputed, equal to the page's), ELF aarch64,
  interpreter `/system/bin/linker64`. `lab`, `client`, `common` are the same at `09deceb9c` and the tip.
* `phone_test.py` at the tip: exit 0.
* Mutants, each run against `phone_test.py`, each killed (exit 1 on `the_first_version_arms`): D1 to `plain-reconnect`;
  E-os to `--trigger stall`; `first_version.py`'s make-before-break to `plain-reconnect`; its move given `--zero-rtt`;
  D1 given an extra `--silence-ms 3000`.
* `mbb_check.py` (the row's scratch check) against PR 745's `phone_rows.py` and `emulated_rows.py` at `dbc208b45`: frame
  21, 160 ms, `ok`. Its hand rows' format (`t_us`, `ask` noted `conn=` of the old connection during the dial) is what
  `run.rs` `send` writes, since `self.conn` moves only in `on_dialled`.
* Gate: `--quick --no-browser --parts lab,native` on the tip: GATE OK in 266 s, line docs within 12 288 B (native.md 12 282), log `gate.log` here (browser, product and the decoders'
  rebuild not run: no wasm-pack, no docker in this container). Comment budget on `phone_test.py`: ok.
* Nothing outside the brief changed: the workflow (new file, push to the row's branch only, `contents: read`, actions
  pinned by commit), the test, §5.3's build line, the line doc.
* Simpler form: none found; a test holding two dicts' entries equal is the least that keeps them from drifting.

## Major (not a blocker of PR 829): the plan's `F` beside `D1` is now a duplicate

**M1.** `docs/queue/PHONE-PLAN-NATIVE/page.md` B3 (corrected 12-24 by PHONE-PLAN-NATIVE-FIX, after this row ended) runs
`F` beside `D1` and four arms at 4.8 GB. At `09deceb9c` the first version's command line *is* `D1`'s, flag for flag
(the test above holds it), so `F` beside it is a second copy of one arm at 1.2 GB (*derived*, B3's 1.2 an arm), with
§5.3's rules unchanged either way. *Simplest:* B3 says `D1` at `09deceb9c` is `F`; three arms (`D1`, `E-os`, the
keep-alive arm), 3.6 GB (*derived*), about 143 min (*theory*, B3's 95 min for two arms scaled to three). Folded into
the keep-alive row appended below, which B3 already asks this review to append.

## Minors (for the row that gathers them)

* **m1.** §5.3's build line says `D1`'s flags are "those of the emulated trial's make-before-break"; one clause more:
  "plus the phone's binding (`--network`, `--standby`, Android's `set_network`), which §5's emulation never ran".
* **m2.** The new workflow's `paths` leave out `common/**`, three of the switch client's crates (`fod`,
  `frame-envelope`, `series-bundle`): a change there would not rebuild. The pinned SHA-256 keeps the sitting's binary
  fixed, so nothing is wrong today.
* **m3.** The `phone_rows.py` check stays a scratch file (PR 745 is another branch); once 745 is merged, a test there on
  a make-before-break cycle would keep it.

## Verdict

No blocker. The brief says not merged: PR 829 stays a draft into `claude/native-shared-switch-parts`. Appended: the
keep-alive arm's row (with M1) and its review.
