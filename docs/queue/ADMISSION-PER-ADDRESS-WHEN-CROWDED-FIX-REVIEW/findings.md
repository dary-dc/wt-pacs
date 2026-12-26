# ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX-REVIEW: findings (2026-12-26)

Reviewed: PR 918, `claude/admission-when-crowded` at `30180ecd3` (the fix: `759e1474a`, `145d7b494`, `30180ecd3` over
`d19eb0d86`) into `claude/release-v0`. Blind: this session wrote none of the work.

## What changed (read)

`git diff d19eb0d86 30180ecd3`: three files. `.github/workflows/gate.yml`, the `deploy` step "Through nginx, one reader's
17th WebSocket refused and another reader's first admitted": it first writes `$RUNNER_TEMP/crowded.yml`
(`services.server.command: ["--websocket", "--websocket-behind-proxy", "--max-sessions", "32"]`, compose.yml's own two flags
plus the bound in all) and re-ups with `-f deploy/compose.yml -f "$crowded"`; name and expectations unchanged.
`deploy/README.md:226` (m2): "Once 128 are open, the 16 is shared by everyone behind one public address". `docs/lines/transport.md`:
one line. Nothing else; `deploy/compose.yml` untouched (plan option 1, no new compose knob).

## CI on the head (measured, behaviour only)

Run 51852569651, event `pull_request`, head `30180ecd3`: deploy, gate (product, lab, native), parts, gate-passed all
`success`. Deploy job 160308614058, step 12 printed (log line 2103)
`one reader: opened=16 refused=0; another reader: opened=1 refused=0; the first reader's 17th: opened=0 refused=1`;
step 13 (telemetry, compose.yml alone, which recreates the server at the defaults: log lines 2132-2135) `success`.
*Fixtures:* CI's ubuntu runner, one deployment, loopback through nginx, the second reader a container on the compose
network; the server's own log of the refusal is not kept (the telemetry step recreates the server before `logs`).

## Does the step still refuse a reader's address past its bound through nginx? Yes.

With 32 in all, 16 from the first reader is half (crowded): the first reader's 17th is refused (`opened=0 refused=1`)
while the second reader's first is admitted (`opened=1`). Derived: if the server bounded nginx's address instead of
the named reader's, the second reader's first would be refused too, so the step still tells the two apart. The
step without the override is `d19eb0d86`'s red run (51845055835: the 17th `opened=1`), the step's natural mutant. What the
step no longer covers: nothing it covered before; an uncrowded server's 17th through nginx is not checked in the
deployment (theory: the same `admit` path; the server tests check it).

## Rerun on the tree as merged now (measured)

`claude/release-v0` moved to `2c2fc1849` (PR 912, 12-26 01:25 UTC) after CI's run; it touches `admission.rs`
(`#[cfg(test)]` on `Default`) and `server.rs`. Scratch merge `--no-ff` of `30180ecd3` onto `2c2fc1849`: clean.
`cargo test -q -p series-server --lib`: 196 passed, 4 ignored. Mutants of `admit`'s `let crowded = …`: `true` fails 3
(`one_address_is_bounded_only_once_half_of_the_bound_in_all_is_taken` and two unit tests); `false` fails 7 (incl.
`behind_a_proxy_each_named_reader_is_bounded_by_its_own_address`). Line docs within 12 288 bytes (transport.md 12 202);
comment budget ok. The whole `scripts/gate.sh` not run here (no wasm-pack in this container; no daemon started): CI is the check.

## Blockers

None.

## Minor

* m1. The override repeats `compose.yml`'s two server flags (compose replaces `command` whole, so it cannot add one):
  a later change of that command will not reach this step. No fix row; a one-line `# keep in step with compose.yml`
  would be the only cheaper guard, and CLAUDE.md's comment rule may not want it.
* m2. `docs/lines/transport.md` still says "fix review next": left for the merge, so the reviewed commit stays the head.
* m3. CI's run predates the release's move to `2c2fc1849`; the merged tree's CI is the coordinator's at merge.

## Simpler form

Looked for: an env knob in compose.yml for extra server flags (plan option 1's "new compose knob", ruled out by the
brief); option 2 (expect the 17th admitted) would drop the crowded refusal through nginx. The override file is the
smallest form the compose files allow.

ready to merge: claude/admission-when-crowded, 30180ecd3
