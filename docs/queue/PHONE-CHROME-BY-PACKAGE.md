state: done
started: 2026-12-25 19:14 UTC
heartbeat: 2026-12-25 19:29 UTC
by: m7UbWyLK
outputs: claude/phone-chrome-by-package, a81df4d24, PR 913

## Resume

2026-12-25 19:27 UTC: a81df4d24: all four items built, tests in the gate; rerunning gate --parts lab; next: draft PR into claude/release-v0, result, done
2026-12-25 19:24 UTC: ea471d725: line doc updated; gate --parts lab running (full gate needs the WASM build, absent here); next: scratch merge size check, PR, done
2026-12-25 19:21 UTC: c6455f825: (1)-(4) built and mutated; next: emulator dry run in a CI job (two channels on an emulator if one is at hand) or say not run, gate, line doc, PR
2026-12-25 19:20 UTC: f52344208: shell scripts and phone commands by package; next: bench_read verdict (4) with tests, then emulator dry run (CI job) or say not run, gate, PR
2026-12-25 19:19 UTC: 152eea6ce: the Python helper (devtools.forward/browser_package) and its three Python callers, tests mutated; next: run.sh, bench.sh, emulator scripts, docs commands, then bench_read verdict (4)
2026-12-25 19:14 UTC: e5bccf9e4: branch from release-gather-9 with app-shell-phone-cell merged; next: the helper (1)-(3), then bench_read verdict (4)
2026-12-25 19:14 UTC: claimed. Next: the brief.

## Result

Done: `claude/phone-chrome-by-package` at `a81df4d24`, draft PR 913 into `claude/release-v0`. It starts from `claude/release-gather-9` with PR 844's branch merged in. The row's own diff is `e5bccf9e4..a81df4d24`.
* (1) `lab/phone/devtools.py` has one helper, `forward`. It tries the package's `chrome_devtools_remote_<pid>` socket, then the plain one. It keeps a socket only if `/json/version` names that package, and otherwise stops with nothing forwarded. All 11 places that forwarded the plain name now use it: `run.sh`, `bench.sh`, the two emulator scripts, `viewer_cells.py`, `switches.py`, `handover.py`, `devtools.py`'s own commands, and the commands written in three READMEs and three evidence pages.
* (2), (3) On a phone no browser is taken by default (`browser_package` stops); an emulator takes its own Chrome. Intents, force-stops, `pm clear`, the debug-app setting and the memory reads of Chrome's renderers now go only to the package named. Two bugs of the same kind were fixed: `viewer_cells.py` summed `com.android.chrome`'s renderers whatever browser it drove, and `emulator_switch.sh` force-stopped `com.android.chrome` while it drove `$BROWSER`.
* (4) `bench_read.py` now follows the page's table: *gap*, *tie*, or else *undecided*. `decoders-in-app-shell.md` is corrected in place. A4's three loads now read *undecided* (*measured* rows, re-read).
* Checked: tests use a fake `adb` and a stand-in DevTools endpoint (two channels in either order, the named one missing, a phone, an emulator). 10 mutants were tried and all 10 fail the tests. The tests are now in the gate. `gate.sh --quick --parts lab` is green. The full gate was not run: the WASM build is missing here. CI did not run.
* Not run: no emulator was at hand, and nothing ran on a phone. The `ro.boot.qemu` / `ro.kernel.qemu` emulator check is *theory* until a run of `app-shell-phone-cell.yml`.
* For the review: the page does not say what "its saturation count" means when a codec does not saturate up to 4 decoders. I read it as Chrome's count, so such a codec can only be a gap by saturating elsewhere. The page now says so.
For the owner, in plain words: the lab's scripts now check which Chrome they are talking to before they use it, and stop if it is not the one named. Your own Chrome is never closed, cleared or measured unless you name it. The bench reader no longer calls a "gap" where the written rule doesn't; the sitting's first three loads now read "undecided", as the rule says.
