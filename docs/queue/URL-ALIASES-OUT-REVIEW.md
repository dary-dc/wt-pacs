state: done
started: 2026-12-22 23:34 UTC
heartbeat: 2026-12-22 23:51 UTC
by: 8s1JLDAq
outputs: findings (B1, m1); fix rows appended at 733a4a0a4; claude/release-url-aliases-out = 4a03ea707 (CI run 51199521024); PR 685 not merged

## Plan

Decided: a blind review of `claude/url-aliases-out` (PR 685) against URL-ALIASES-OUT's brief and §Reviews; not merged.
1. Read the diff from its base on `claude/release-v0`; anything outside the brief named.
2. Rerun the claims: the three fail-first tests on parent and tip; `node --test` on client/view, client/viewer; the
   gate here (no wasm-pack: the step named, not installed; CI's gate on the branch read if any).
3. Redo the mutants: drop each refused alias (`fill`, `window`) and the `?view=` change; each must fail a test.
4. Grep the tree at the tip for `?fill=`, `?window=`, `fill=0`, `window=v0`, `--fill`, `--window` left outside pinned history.
5. The brief's extra: the README's history (`git log -p -- README.md client/README.md`) for alias links the owner may
   have shared outside; each found link's fate under the change (refused by name or opened) stated.
6. The simpler form looked for. Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-22 23:41 UTC: findings pushed (docs/queue/URL-ALIASES-OUT-REVIEW/findings.md), no blocker so far; waiting on CI gate run 51199521024 on claude/release-url-aliases-out
2026-12-22 23:40 UTC: README history read: no non-loopback link with an alias; node --test client/view+viewer 36/36 at tip; comment budget ok; next: CI run 51199521024's verdict, then findings + done
2026-12-22 23:38 UTC: 4a03ea707 pushed to claude/release-url-aliases-out for CI's gate (run 51199521024, in progress); next: README history for shared alias links while it runs
2026-12-22 23:37 UTC: fail-first rerun (presets, levers fail on parent code), 5 mutants + ?view= mutant killed, crafted.mjs at tip green but ?client=ws (also red on parent: ws-session.js unbuilt); next: gate attempt, CI read, README history
2026-12-22 23:35 UTC: diff read (24 files, base 524e57ed0 = release-v0 tip); grep of the tip for aliases clean outside lab pages' own ?fill=; next: rerun the fail-first tests parent/tip in /tmp/wt-rev, mutants, crafted.mjs, README history
2026-12-22 23:34 UTC: claimed. Next: the brief.

## Result

Blocked from "ready to merge" by one blocker; fix rows appended. Reviewed `claude/url-aliases-out` at `4a03ea707` (PR 685), blind; findings: `docs/queue/URL-ALIASES-OUT-REVIEW/findings.md`.
B1: CI's gate is red. The tip, pushed unchanged to `claude/release-url-aliases-out` (run 51199521024), fails at its second step: `docs/lines/client.md` is 12 513 bytes, over the 12 288 limit (12 282 on the parent). The gate's later steps never ran on CI: unverified, not failed. `deploy` passed.
Rerun here (measured, one cloud container, headless Chromium with SwiftShader, loopback, no wasm-pack): the fail-first tests fail on the parent's code and pass at the tip; `node --test` client/view and client/viewer 36 of 36; `crafted.mjs` green except `?client=ws`, which fails the same way on the parent (its bundle is not built here); comment budget ok. Six mutants were redone, both refused names included, `?view=` among them, and each was killed.
Scope: every file is within the brief, and `swap.sh`'s dropped `--fill 0` is correct. No simpler form was seen. m1 is the leftover `?view=worker` setters, which nothing reads.
Links shared outside: the README history holds no link with a real host that carries an alias. The only one is the loopback demo `?overlay=1&fill=0`. Old alias links are now refused with a message that names `?preset=`.
Appended: URL-ALIASES-OUT-FIX (B1, m1) and URL-ALIASES-OUT-FIX-REVIEW. No line doc was edited, because B1 is that file's size.
In plain words: the change does what it should and its tests prove it. But it made the client's work log slightly too long for the automatic checks, which stopped there before testing the rest. Shortening that file and rerunning the checks is the next row.
