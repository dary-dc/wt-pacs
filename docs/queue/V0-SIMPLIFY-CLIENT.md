state: done
started: 2026-12-09 06:46 UTC
heartbeat: 2026-12-09 07:14 UTC
by: sMR4GYiQ
outputs: claude/v0-simplify-client at 6add0b78d (from claude/release-v0 1eb506963); no PR, not merged (the row's output)

## Resume

Done. Commits: S1 f0e2a7e07, S2 5b6d4c90b, S3 fcd3eff86, R7 e56de3932, line doc 6add0b78d.

## Result

Done 2026-12-09 07:14 UTC. Four commits on `claude/v0-simplify-client`, one per item of `V0-SIMPLIFY-SEARCH-CLIENT.md`:
* S1 `f0e2a7e07`: `copyBuffer: "kept"` gone (av1-webcodecs.js borrow/kept, the picture's release, av1.js's try/finally,
  viewer.js, README). Test keeps the fresh-buffer half; mutant (one shared buffer) fails 3 of its checks.
* S2 `5b6d4c90b`: `pack: "loop"` and `packNatively` gone. The test now checks the pack against an independent reference
  (samples, range, a native copy a row only where it applies); mutants never-native, native-for-signed/offset, wrong range all fail.
  The evidence doc §4 marks the phone cell retired (runs only at `1eb506963`); design.md's row loses "the lab's way back".
* S3 `fcd3eff86`: strip.js writes the inline bottom only off a touch screen; `!important` removed. `check.mjs --strip --phones`
  and `--strip` pass; the guard removed, "folded again on a phone" fails (the mutant).
* R7 `e56de3932`: client/README.md's `--phones` paragraph rewritten from barOnPhones/fullScreen, plus `--strip`'s phone half.
Gate: `scripts/gate.sh` whole on `e56de3932`, GATE OK in 984 s, 64 steps; skipped by name: native painter and window checks
(no lavapipe), stacks end to end (fixtures not fetched), the viewer's cross-codec arm and Firefox, the web host's check (no nginx).
Fixtures: the gate's own (three-frame 16-bit grey HTJ2K series, contract frames, unit fixtures); headless Chromium, SwiftShader,
one 4-core cloud container. Nothing timed: S1 and S2 delete default-off branches, the default path's work is unchanged by
construction (*theory*); S3 touches only touch-screen layout. No phone run.

For the owner, in plain words: the client lost two switches that existed only to repeat an old measurement. One made the
decoder reuse a copy buffer, which the measurement showed costs memory for nothing; the other turned off the faster pixel copy
that was adopted. The default path does exactly what it did; the tests now check the fast copy against a hand-computed answer
instead of against the old slow path, which is a stronger check. The phone arms that would have re-run those comparisons are
retired with the switches (the last tree that still has them is named in the evidence page, if you ever want them). The strip's
line on a phone was placed twice, once by script and once by a CSS override that won; now only the CSS places it there. The
README described a phone check that has since grown; it now says what the check does. Nothing for you to decide; its review is next.
