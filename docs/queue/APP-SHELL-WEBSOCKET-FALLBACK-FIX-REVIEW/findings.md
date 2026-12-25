# APP-SHELL-WEBSOCKET-FALLBACK-FIX-REVIEW: findings (2026-12-25)

A blind review: this session wrote none of the work. It covers APP-SHELL-WEBSOCKET-FALLBACK-FIX: `9f34bc6c8` on `claude/work-ledger`
(`docs/queue/PHONE-PLAN-NATIVE/page.md`), plus `b1e29ce09` and `1a046b39a` on `claude/app-shell-phone-cell` (PR 844), read against
`c64f148ca`, the tip that APP-SHELL-WEBSOCKET-FALLBACK-REVIEW read. It was checked against that review's B1, and against the brief's steps (1) to (3).

## What was checked, and held

* **B1 closed: the plan's A5** (*read*). §A5 *Form* now names the shell's fallback form, linked to
  `viewer-in-app-shell.md` §The fallback form. It builds its APK at the sitting with `SERVER_HOST` the laptop's Wi-Fi address,
  runs `DROP=0` first and then the rule, with 5 visits each. *Commands*: that section's two. *Not checked* is replaced by run 51725595071,
  with its scope (one emulator image, WebView 133, `dbts_a1`, first visits, a host firewall drop, behaviour only). Those figures
  match the previous review's recomputed rows: no rule, 5 of 5 exact over WebTransport; dropped, 5 of 5 exact over the WebSocket; 0 QUIC
  sessions. The correction is dated and keeps the old wording.
* **B1 closed: the page's A5 commands** (*read*). The first `bash` block, with the `ws` APK and `sessions.py` on `relay.log`, is
  gone. In its place is a dated *superseded* note that says what the block ran and why it would fail, and points to §The fallback form.
* **The plan and the page give the same form and commands** (*read*). The plan names the page's two commands
  (`SERVER_HOST=ADDR DROP=0 OUT=phone/udp-passing …udp_dropped.sh …` and then `SERVER_HOST=ADDR OUT=phone/udp …`). The plan's order (no rule first), its
  count (`ROUNDS=5` in `udp_dropped.sh`), its void rule (a dropped run with `session path` in `server.out`, the no-rule arm as the
  positive control) and its "two Gradle builds" all match the code. `udp_dropped.sh` calls `run.sh` once per command, and `run.sh`
  runs `$GRADLE assembleDebug` when `APK` is unset.
* **m2 and m3, as stated** (*read*). On a phone, the `DROP=0` arm's `rule.txt` reads "no rule": `iptables -S INPUT | grep` finds
  nothing, so the line after `||` writes it. `lab/viewer-shell/serve.sh` makes the certificate with `-days 2` when `CERT` is unset.
* **Nothing else changed** (*read*). `9f34bc6c8` changes only §A5's paragraph (13 lines added, 5 removed). `c64f148ca..1a046b39a` changes only
  the page's §A network that drops UDP, its §The fallback form (one paragraph) and `docs/lines/app.md` (one line). There is no code change.
* **Line docs** (*run*). `1a046b39a` merges onto `claude/release-v0` with no conflict in a scratch tree. Every `docs/lines/*.md` file is under
  12 288 bytes (`app.md` 5 139).
* **The gate** (*run*). `scripts/gate.sh --quick --no-browser` at `1a046b39a` stops at its prerequisites because the WASM client is not
  built in this container (`gate.log`). CI ran no check on PR 844's head. The change is docs only. The gate is owed, as the fix said.

## Blocker

None.

## Minor (none blocks; wording only, for the row that gathers minors)

* **m1.** The plan's §A note (*corrected 12-25 by APP-SHELL-PHONE-CELL-FIX*, page.md lines 48–52) still says "A5's rule drops the
  relay's leg to the server on the laptop". It also groups A5 with the servers "on the laptop the phone is on by USB". In the
  fallback form the page dials the server over the laptop's Wi-Fi, with no relay leg. A sitter follows §A5's commands, so nothing that
  is run changes.
* **m2.** The page's §A network that drops UDP still opens with "*Form, as the plan writes it:* the shell as in §On a phone". The plan no
  longer writes that. The correction note that follows says the form changed. It also says "the 5 visits unchanged", where the visits
  are now 5 for each of two arms.
* **m3.** The plan's minutes for A (line 47, `… + 15`) still count A5 at 15. §A5 now adds two Gradle builds, which are not measured.
  The brief asked for the minutes to be restated if the build adds any. §A5 restates them, but the total in the table above does not.

Ready to merge: `claude/app-shell-phone-cell`, `1a046b39a` (PR 844), together with `9f34bc6c8` already on `claude/work-ledger`. The gate is owed.
