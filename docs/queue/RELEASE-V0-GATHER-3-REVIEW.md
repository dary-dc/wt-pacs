state: done
started: 2026-12-08 19:36 UTC
heartbeat: 2026-12-08 20:05 UTC
by: ecoBcBqk
outputs: findings here; gate logs docs/queue/RELEASE-V0-GATHER-3-REVIEW/gate-4c07d34da.txt (and the first run, stopped by a registry 429); nothing pushed to claude/release-v0, nothing merged, no PR; no blocker
## Resume
2026-12-08 19:36 UTC: claimed. Next: read RELEASE-V0-GATHER-3's six merges on claude/release-v0 (1cc5ddd52, 4c07d34da) against the commits each review read; conflict resolutions in docs/lines/release.md and docs/lines/transport.md; the gate log; re-run the gate on the merged tip.
2026-12-08 19:37 UTC: read: the six merges' second parents equal each branch's tip and the commit its review read (or its review's own fix); remerge-diff shows conflicts only in docs/lines/release.md line 3 (three merges, every side's entry kept) and docs/lines/transport.md (both bullets kept). Next: the whole gate on 4c07d34da in /home/user/rv0 (prereqs: wasm-pack, cargo-audit 0.23.0, meson, .venv, vendor, dockerd; then PYTHON=.venv/bin/python NODE_PATH=/opt/node-tools/node_modules scripts/gate.sh). If this session ends: redo that in a fresh worktree, then write the findings.
2026-12-08 19:43 UTC: prerequisites in (wasm-pack 0.15.0, cargo-audit 0.23.0, meson 1.9.1, .venv, vendor, both clients built, dockerd); the whole gate running on 4c07d34da.
2026-12-08 19:56 UTC: first gate run reached step 61 of 64 green, then stopped at the decoders' rebuild: Docker Hub answered 429 Too Many Requests (an environment fault). Re-running the whole gate with dockerd on mirror.gcr.io, as the gather did.
## Result

Blind review of `claude/release-v0` at `4c07d34da` (RELEASE-V0-GATHER-3, `by: 34548dd7`; this session wrote none of it nor any merged
branch). Labels: *read* (from git or a status file), *measured* (run here).

1. **No blocker.** The six merges' second parents are `791f7e1db` (v0-renew-fix), `5b5ced4d6` (v0-readme-fix), `88ef3e22d` (v0-test-gaps),
   `b8aa922c1` (lab-host-scrub-dashed), `66b5fa085` (lab-host-keep-chains), `812979b3a` (v0-front-door-leaks): each its branch's tip
   today and the commit its review read, or that review's own fix on top (KEEP-CHAINS-REVIEW's `d4e714029` plus its line note;
   FRONT-DOOR-LEAKS-REVIEW's `2df0740cf`, `812979b3a`). Every one of the six reviews closed with no blocker open (*read*). Each branch's
   commits since `4c45b8e42` all fall inside what its review read (*read*, `git log`). `claude/v0-test-gaps-client-2` is rightly left out
   (its review, V0-TEST-GAPS-CLIENT-2-REVIEW, is running now).
2. **Conflicts, line docs only** (`git show --remerge-diff`, *read*): `docs/lines/release.md` line 3 in three merges, each side's appended
   entry present whole in the result (checked by script); `docs/lines/transport.md` in the keep-chains merge, both bullets kept. The other
   three merges carry no change of their own. `4c07d34da` changes only that line doc.
3. **Cross-branch reading**: two pairs touch one file. `deploy/README.md` (renew-fix's hook paragraph; front-door-leaks' rootless-podman
   bullet) and `docs/design/lab-host.md` (scrub-dashed's §3, §5, §8, §9; keep-chains' §6 step 2, §9) join in separate places and read
   coherently. The code merged is `deploy/renew.sh`, `lab/host/runner.py` and tests; `origin.rs` and `admission.rs` change only in their
   test modules. README's new `--allow-origin http://127.0.0.1:8765` is a valid origin under the test-gaps branch's stricter parse test.
4. **The whole gate at `4c07d34da`** (*measured*): **GATE OK in 533 s, 64 steps**, the dependency audit run (cargo-audit 0.23.0), the
   decoders rebuilt in docker to the committed bytes, `deploy/renew_test.sh`, `runner_test.py` and the new client tests in it; 9 skipped
   by name (no ingest build, lavapipe, Xvfb, fetched stacks, Firefox, nginx). A first run went 61 steps green and stopped at the decoders'
   rebuild on Docker Hub's `429 Too Many Requests` (environment, not branch); re-run whole with dockerd on `mirror.gcr.io`. CI on
   `4c07d34da`: gate, deploy (twice) and image green (*read*, check-runs API).
5. **m1 (for the owner, no fix: not a blocker)**: `docs/design/lab-host.md` §9's new row says "the first host's image had an outbound chain
   of its own". Nothing in it identifies the host or its provider, but it states a fact about the deployment host in a public file;
   KEEP-CHAINS-REVIEW's B1 removed the like from §6 and left this row. **n1**: the audit still reports, without failing, quinn-udp
   0.5.15 and rustls 0.23.45 advisories in `lab/metadata-store/update-link/Cargo.lock`, lab tooling none of these merges touch.
   **n2**: two reviewer-written fixes (KEEP-CHAINS `d4e714029`, docs; FRONT-DOOR-LEAKS `812979b3a`, docs) entered without a second
   reader, as the rows allow ("fixes only for a blocker it states"); read here, both sound.
6. **Nothing in `main`**; PR 509 untouched. Fixtures and limits: one 4-core cloud container, headless Chromium on SwiftShader, loopback,
   the gate's own fixtures; nothing timed; no host, phone, nginx, Firefox or ingest build; the reviews' mutants not re-run.

**For the owner, in plain words.** I checked, without relying on the session that did it, the six pieces added to the V0 branch this
evening: the certificate renewal fix, the README's run steps, four new tests, the lab host's address hidden in more spellings, the host's
firewall setup that keeps the image's own rules, and the two front-door notes. Each is exactly what its reviewer passed; they only touched
each other in the work diaries, where every entry was kept; and the full test run passes on the combined branch, security audit included,
with GitHub's own checks agreeing. One small thing for you: the lab-host page's history table still mentions that your host's image came
with a firewall chain of its own. It names nothing, but if you want no word about the host at all, that row's clause can go. Nothing else
to decide.
