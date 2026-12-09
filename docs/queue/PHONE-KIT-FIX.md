state: done
started: 2026-12-08 23:46 UTC
heartbeat: 2026-12-09 00:07 UTC
by: bi85Dnv7
outputs: claude/phone-kit-fix 732ca8020 (from claude/us-element c1f3a469f: (a) to (e)); claude/phone-kit-fix-hardware-table 248a8d9f9 (from claude/hardware-table bc30ac817: (a)); claude/phone-kit-fix-cold-read ee1943c93 (from claude/cache-cold-read 9c6af6353: (a)). No PR (none named), nothing merged.
## Resume
Done. Next: PHONE-KIT-FIX-REVIEW (another session): re-run the five tests below and their mutants; read whether `Lax` keeps the
token's guarantee; the phone run of (a), (c) and (d) is owed to the next sitting (no phone here).
## Result
1. **(a) the cookie** (`lab/devices/collector.py`, all three branches): named `t<port>` (a browser keys cookies by host alone; every
   cell's collector is `127.0.0.1` on the phone), `SameSite=Lax` (an `am start` page is a cross-site navigation, which `Strict`
   refuses), `Max-Age` a day (a force-stop drops a session cookie). `collector_cookie.test.mjs` (*measured*, headless Chromium,
   Playwright's build): a page opened from another site served, a second collector's cookie no longer overwrites the first, the
   cookie survives a browser stop and start, a post from another site still 403. Before the fix 3 of its claims fail; each of the
   mutants `Strict`, no `Max-Age`, one name `t`, `SameSite=None` fails its own claim. `collector_test.py` checks the attributes.
   `hwcost.test.mjs` and `hwdbt.test.mjs` on `-hardware-table` set the new name: hwcost green on built units (1 round), and its
   page refused with the old name (mutant); hwdbt not run (it needs a fetched DBT set).
2. **(b), (e) the prompts** (`hwclip.sh`, `lab/element/phone.sh`, `gpu_depth.sh`): every step reads `/dev/null`, prompts read the
   caller's stdin on fd 3; `adb` calls in `hwclip.py` get `stdin=DEVNULL`. `prompts_test.sh`: 5 of 5 scripts take their Enter
   with stubs that read all stdin, 5 of 5 fail before.
3. **(c) tabs**: `close_pages` closes only tabs on the kit's origin (`http://127.0.0.1:8791/`), never the owner's.
4. **(d) the hidden page**: after each `am start`, `front()` closes any other kit tab and activates the page just opened
   (DevTools `/json/activate`), up to 15 s. Both in `hwclip_test.py` against a fake DevTools list; both fail before.
5. Not taken into the kit (sitting 1's `tools/`): `cdp-cookie.mjs` and the tab part of `cdp-clear-cache.mjs` are replaced by (a)
   and (c); `wait-rows.py`, `stall.sh`, `stall-dir.sh`, `cdp-eval.mjs` are the driving session's watchers, not the kit's steps;
   `in.sh`, `watch.sh`, `cell3.sh`, `sitting2.sh` are the owner's machine's.
6. Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (the WASM client unbuilt); the lab step's eight
   tests run one by one, green; the comment budget ok on all three branches. The card's pins are not moved: re-pinning is the card's.
Fixtures and limits: one cloud container, headless Chromium (Playwright's) and fake `adb`, DevTools and steps; no phone, no
Android Chrome, so (a) on the phone, (c) and (d) against a real restored tab are *theory* until a sitting runs them. Chromium
writes cookies to disk on a delay (*theory*, not read): the README asks a minute after the runner page before the first force-stop.

**For the owner, in plain words.** The phone kit had five annoyances from the first sittings, and each now has a fix and a test
that failed before it. The kit's password cookie was being refused when a cell opened a page from the laptop, was lost every time
Chrome was force-stopped, and was overwritten when two cells used different ports; it now survives all three, and another website
still cannot post rows. The scripts' "press Enter" prompts no longer lose your Enter to adb. The kit closes only its own tabs, so
your Chrome tabs stay, and it brings the page it just opened to the front, so a leftover page from a stopped run cannot hide it.
None of this has run on the phone yet: the next sitting is the first real check. The fixes are on new branches; the card still
points at the old ones until it is re-pinned. No decision asked.
