state: done
started: 2026-12-03 22:53 UTC
heartbeat: 2026-12-03 23:01 UTC
by: QjDLTTuG
outputs: claude/phone-tour c7980e2f1 (claude/finger-scroll 4f32109c4 merged at 048abac64; the check 52f9bcc87, 2382916ae, 357193b5c); no PR, no merge (the brief); dry and mutant rows in docs/queue/FINGER-PHONE-CHECK/
## Resume
Done. Nothing owed by this row. The owner's run is below.
## The one command, and what the owner does, in order
1. On the laptop, at `claude/phone-tour` (`git fetch origin && git checkout claude/phone-tour && git pull`), with `demo-series/` holding `dbts_b1` and `dbts_b1-q8-g1` (`scripts/demo-series.sh demo-series dbts_b1` if not).
2. The phone: plugged in by USB, USB debugging allowed, unlocked, on the laptop's Wi-Fi, Chrome closed.
3. `lab/devices/finger.sh phone`. It builds the server, prints the firewall line: run it in a second terminal, then Enter.
4. Hands off the phone for about two minutes: nine gestures are sent to it, one line each in the terminal.
5. Then six instructions, one at a time: Enter, do it on the phone, Enter. Then seven questions, typed answers.
6. Read the last lines: what was not as designed, the battery and Chrome's renderer memory before and after. Rows in `target/finger-phone/` (rows.jsonl, summary.json, answers.json), stripped of addresses. `--no-hand` runs only the first half.
## Result
1. Built on `claude/phone-tour` (the kit's branch), with `claude/finger-scroll` merged: `lab/devices/finger.sh phone|dry`, `finger.py` (driver over one kept DevTools connection), `finger-page.js` (the `?finger=` hook: the release round's `release-view.js` keeps every ask and paint in the view worker; each refresh the line's slice beside the painted one). README §The finger check; `finger_test.py` in the gate.
2. First half: slow drag, quick drag, past the last and the first slice, zigzag, pinch, a second finger landing during a drag, the window/level button, a Lossless slice left and come back to; each with its outcome written before it runs, judged *as designed* / *not as designed* / *not run*. Second half: six instructions for the hand, the same record, *only you can say* unless something is plainly wrong; seven questions at the end.
3. Dry run (*measured*, this container: 4-core cloud host, no GPU, headless Chromium 1243 at 412 x 915 CSS px with touch emulated): 8 of 9 as designed, the Lossless gesture *not run* (no exact pair on the synthetic series). Ask-to-paint waits 20-31 ms median, one 1.15 s outlier in a mutant run. Rows: `dry-rows.jsonl`.
4. Mutants of the viewer, each failing the dry run (exit 1): a gesture that steps two slices (quick drag and zigzag *not as designed*, slices passed named), the line one slice off (every gesture *not as designed* at rest). Rows kept beside. Five mutants of `finger.py`'s judging each fail `finger_test.py`.
5. Limits: the fixture is 60 identical grey HTJ2K frames (the contract's frame), not `dbts_b1` at Q 8: no AV1 decode, no Lossless gesture tried, waits far below a phone's; `dbts_b1` was not in this container. Not run on a phone. The whole gate was not run here (`--quick --no-browser` stopped at its prerequisites: no WASM client built); the lab/devices tests, touch.test.mjs and levers.test.mjs pass. The renderer memory is PSS of Chrome's sandboxed processes from `dumpsys meminfo`, the heap per gesture the page's JavaScript only.
6. Plain words for the owner: the command first drives the phone itself, as if a finger touched it (Chrome's own remote-control port, the same events a screen sends), and checks each move against what the viewer's rules say should happen: the right slice at the end, no slice jumped by the gesture, the number on the bar equal to the picture painted. Then it hands over to you, one instruction at a time, and records the same things while you move, so a feeling like "it got stuck" comes back with the slices and the waits that explain it. Slices asked and never painted are counted but not failed: when a finger outruns the decoders the viewer drops the ones it passed, which is today's design. It has been tried only in a headless browser on a synthetic series; the phone run is yours.
