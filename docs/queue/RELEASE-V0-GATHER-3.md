state: done
started: 2026-12-08 18:50 UTC
heartbeat: 2026-12-08 19:11 UTC
by: 34548dd7
outputs: claude/release-v0 1cc5ddd52 (six --no-ff merges on 4c45b8e42), 4c07d34da (docs/lines/release.md); gate log docs/queue/RELEASE-V0-GATHER-3/gate-1cc5ddd52.txt; docs/lines/coordination.md §Decisions this week; PR 509 untouched, nothing in main
## Resume
2026-12-08 18:50 UTC: claimed. Next: in a fresh worktree of claude/release-v0, `git merge --no-ff` each reviewed commit:
claude/v0-renew-fix 791f7e1db, claude/v0-readme-fix 5b5ced4d6, claude/v0-test-gaps 88ef3e22d (keep both entries in
docs/lines/release.md's first line), claude/lab-host-scrub-dashed b8aa922c1, claude/v0-front-door-leaks 812979b3a; then
`PYTHON=.venv/bin/python scripts/gate.sh` on the merged tree; push only when green.
2026-12-08 18:58 UTC: the six merges made locally on claude/release-v0 4c45b8e42 (not pushed): v0-renew-fix 791f7e1db, v0-readme-fix
5b5ced4d6, v0-test-gaps 88ef3e22d, lab-host-scrub-dashed b8aa922c1, lab-host-keep-chains 66b5fa085 (LAB-HOST-SETUP-KEEP-CHAINS-REVIEW:
"RELEASE-V0-GATHER-3 takes" it), v0-front-door-leaks 812979b3a; conflicts only in docs/lines/release.md's first line (each side's
entry kept) and docs/lines/transport.md (both bullets kept). Left out: claude/v0-test-gaps-client-2 (its review not run). Next: the
gate's prerequisites (wasm-pack, cargo-audit 0.23.0, meson, .venv, vendor, dockerd), then the whole gate; push only when green.
If this session ends: redo the merges as above in a fresh worktree, then `PYTHON=.venv/bin/python scripts/gate.sh`.
2026-12-08 18:48 UTC: gate prerequisites installing (wasm-pack, cargo-audit, .venv, vendor, the WASM client; dockerd with mirror.gcr.io).
2026-12-08 18:54 UTC: prerequisites in (wasm-pack 0.15.0, cargo-audit 0.23.0, .venv, vendor, WASM client built, dockerd with mirror.gcr.io); the whole gate running on the merged tree 1cc5ddd52 (not pushed).
2026-12-08 19:11 UTC: done. Nothing left to resume. Next: RELEASE-V0-GATHER-3-REVIEW (a session other than 34548dd7).
## Result
1. **Six reviewed branches merged** `--no-ff` into `claude/release-v0` on `4c45b8e42`, each at the commit its review read (*read*:
   each review closed with no blocker open): `claude/v0-renew-fix` `791f7e1db` (`66932cbbf`), `claude/v0-readme-fix` `5b5ced4d6`
   (`2027c198f`), `claude/v0-test-gaps` `88ef3e22d` (`d92b620ff`), `claude/lab-host-scrub-dashed` `b8aa922c1` (`d8c19bd08`),
   `claude/lab-host-keep-chains` `66b5fa085` (`7c571d531`; its row says this gather takes it once reviewed) and
   `claude/v0-front-door-leaks` `812979b3a` (`1cc5ddd52`; its review says this gather may merge it). Conflicts only in the line
   docs: `docs/lines/release.md`'s first line (each side appended an entry; every entry kept) and `docs/lines/transport.md` (two
   new bullets at one place; both kept). No code conflict.
2. **The whole gate OK at `1cc5ddd52`** (*measured*, 995 s, 64 steps, `gate-1cc5ddd52.txt`), the dependency audit run with
   cargo-audit 0.23.0 and the decoders rebuilt in docker to the committed bytes. Skipped by name: the native ingest's steps, painter
   and window (no ingest build, no lavapipe, no Xvfb), the stacks end to end (fixtures not fetched), the viewer's cross-codec arm and
   Firefox, and the web host's nginx check (no nginx here). After it only `docs/lines/release.md` changed (`4c07d34da`, links clean).
3. **Left out**: `claude/v0-test-gaps-client-2` (V0-TEST-GAPS-CLIENT-2-REVIEW not run yet; a later gather takes it).
4. **V0-FRONT-DOOR-LEAKS's decisions, for the owner**: (m1) DNS rebinding past the default origin rule is documented, not fixed;
   it reaches only a hash-pinned server on the visitor's own network, and the fix waits for who may open a study (ACCESS-OPTIONS).
   (m2) under rootless `podman-compose -f compose.yml` every QUIC reader is one address, so 64 sessions in all; README gives two
   ways out (`compose.host.yml`, or `--max-sessions-per-address` equal to `--max-sessions`). The lab host is unaffected.
5. **Fixtures and limits**: one 4-core cloud container, headless Chromium on SwiftShader, loopback, the gate's own fixtures;
   nothing timed; no host, no phone, no nginx, no Firefox. Nothing reaches `main`; PR 509 is unchanged.

**For the owner, in plain words.** Six more reviewed pieces are now in the V0 branch: the certificate renewal that no longer
half-finishes or wakes a stopped deploy, the README's run steps fixed, four new tests that catch bugs the old ones missed, the lab
host's address hidden in more spellings, its firewall setup that keeps the machine's own rules, and two front-door notes. They
joined cleanly (only the diaries of the work touched each other) and the full test gate passed on the combined branch. Two
choices are yours, neither urgent: whether to close the rebinding gap now or with the access decision, and nothing to do about
rootless podman beyond the README's note. The client test row waits for its review and joins later.
