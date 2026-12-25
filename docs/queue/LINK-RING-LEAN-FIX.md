state: done
started: 2026-12-25 20:47 UTC
heartbeat: 2026-12-25 21:16 UTC
by: DYjtyGow
outputs: claude/link-ring-lean fa0e58fd8, PR 910

## Resume

2026-12-25 21:01 UTC: Pushed 84ca23c8b; dispatch rig 283/283 (new crash and hang tests fail on 4accf0e18), contract app-shared 71/71 (m2 mutant caught), carrier 11/11 (m1 mutant caught), downloader tests ok, typed; product gate part refused here (no WASM client, no decoder vendor, not installed); lab,native gate running; waiting on setup run 51846979990
2026-12-25 20:57 UTC: B1, M1, m1, B2, m2, docs pushed to claude/link-ring-lean 84ca23c8b ([setup] run of link-ring-lean.yml triggered); next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LINK-RING-LEAN-FIX/gate.log), read the setup run, merged-tree line-doc check onto claude/app-docs-gather, ledger.py done
2026-12-25 20:52 UTC: B1, M1, m1 committed locally at 717f86810 on claude/link-ring-lean (held back so one push runs one [setup] emulator job); next: B2 in downloader.js with a dispatch-rig test (fake-session ?places=), m2 clause in fake-app.ts, then one push with [setup], gate, line doc
2026-12-25 20:47 UTC: claimed. Next: the brief.

## Result

Done on `claude/link-ring-lean` (draft PR 910), commits 717f86810, a5807a643, 84ca23c8b, fa0e58fd8; not merged.
B1: the shell dials the transport file's `wt_url` as written; `Carrier.SERVER_HOST` removed; serve.sh writes SERVER_HOST (127.0.0.1 unless set) and link-ring-lean.yml sets 10.0.2.2; no `10.0.2.2` left in `app/src`.
B2: each decoder keeps the shared views it was handed (`d.held`); its answer gives one back, `replace` gives back all of them; the fake decoder returns shared memory the way decoder.js does; fake-session's `?places=` reads frames in place in a 64-byte memory.
Tests (*rerun*, Linux cloud container): dispatch rig 283/283; the new crash and hang tests fail on 4accf0e18 (9 of 40 frames, the memory stalls) and pass with the fix.
M1: `onDestroy` closes the current session; each ring's mapping is held for the process (`MainActivity.mappings`), and both SAFETY lines say so.
m1: a Rust test pins the place given back when the reader stops before it can tell the page the envelope is whole; carrier 11/11, and the findings' mutant fails it.
m2: a contract clause for a whole frame told after the session ended; transport-app-shared 71/71, and the `if (ended) return;` mutant fails it. Other clients pass: app-port 74, app-scheme 74, ts 87, ws 72.
Setup run 51846979990 at 84ca23c8b (one round, Android 16 x86_64 emulator, behaviour only, no time quoted): every pass on every arm, 56 of 56 exact; the rows are on the page.
Gate: the product part does not start here (no WASM client, no decoder vendor; nothing installed). The lab and native parts are green with 10 named skips; logs are in docs/queue/LINK-RING-LEAN-FIX/. CI's gate did not run (no copy of the branch pushed).
Line doc 12 283 bytes on the branch, and within 12 288 on the scratch merge onto claude/app-docs-gather.
In plain words: the app now takes the server's address from its settings file, so it can reach a real server from a phone. A decoder that crashes or stalls now hands back the shared memory it was holding, so the viewer no longer freezes after such a crash. The page's verdict does not change. LINK-RING-LEAN-FIX-REVIEW is next.
