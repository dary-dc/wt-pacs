# DECODER-THREADS-OUT-FIX-2-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of PR 911's fix commits `15119753f..849cca0fb` on
`claude/decoder-threads-out`, 2026-12-25. This session wrote none of the work.

## Scope: nothing else changed (*measured*, by diff)

`git diff --stat 15119753f 849cca0fb`: two files, one line each.
* `lab/decode-bench/copy/htj2k-copy.js:9`: the third argument `{ mainScriptUrlOrBlob: d.glue }` removed; the call is now
  `instantiate(d, name)`, matching `client/decode/wasm-glue.js:6` `export async function instantiate(d, name)`.
* `docs/lines/client.md`: one clause, "all lab users" → "no options" (#911).
No other hunk in `client/`, `lab/`, `server/`.

## No `instantiate` caller passes an option (*measured*)

`args.py` (here) walks every git-tracked `.js/.mjs/.ts/.html` under `lab/` and `client/`, finds each call
`instantiate(` not preceded by an identifier or `.`, and counts its top-level arguments.

| tree | calls | more than two arguments |
|---|---|---|
| `15119753f` (base) | 16 | `lab/decode-bench/copy/htj2k-copy.js:9`, 3 |
| `849cca0fb` (fix) | 16 | none |

The one 1-argument hit, `lab/waste-decode/counters.js:17`, is a saved `WebAssembly.instantiate` (line 16), not the loader.
`lab/av1/exact/checkcost/decode/wasm-glue.js` and `lab/faultbench/decode/wasm-glue.js` are symlinks to the client's loader.

## Claims rerun and mutants (*measured*, behaviour; a recorder glue)

The earlier review's `copy.mjs` (a recorder glue in place of the `copy` build; Node 22.24.0):

| tree | `copy.mjs` | `args.py` |
|---|---|---|
| base `15119753f` | `null dropped` | 3-arg call found |
| fix `849cca0fb` | `null dropped` | none |
| mutant 1: the argument put back in `htj2k-copy.js` | `null dropped` | 3-arg call found |
| mutant 2: the loader carries `options` again, call as fixed | `null dropped` | (definition only) |
| mutant 3: both back | `/lab/.openjph-build/wasm/copy.js reaches` | 3-arg call found |

So `copy.mjs` alone cannot tell the fix from its base (the loader drops the option either way, which was B1's point);
the call's text is the check, and `args.py` catches mutant 1. Mutant 3 shows the recorder would see the option if
anything carried it.

## Plan (b) ruled out: the reading checked (*theory*, from the source; no build ran)

Fetched emscripten `src/` at tag `3.1.74` (the pin the fix row names). Verbatim, `library_pthread.js`:
`while (pthreadPoolSize--) {` / `PThread.allocateUnusedWorker();` inside `#if PTHREAD_POOL_SIZE` (lines 100–106);
`if (Module['mainScriptUrlOrBlob']) {` / `pthreadMainJs = Module['mainScriptUrlOrBlob'];` in `allocateUnusedWorker` (442–443);
`allocateUnusedWorker` is also called from `getNewWorker()` (490), called from `spawnThread` (609).
`lab/decode-bench/copy/build.sh:27` links `-pthread -sPTHREAD_POOL_SIZE=0`. No `pthread_create`, `std::thread` or
`emscripten_create_wasm_worker` in `client/decode/wasm/openjph` or `lab/decode-bench/copy`. The fix row's verdict holds.

m1 (minor, wording): `shell.js`, `preamble.js`, `library.js`, `postamble.js`, `runtime_pthread.js` have no read of the
option, but `library_wasm_worker.js:199` reads `Module['mainScriptUrlOrBlob'] || _scriptName`. It applies only to a
`-sWASM_WORKERS` link, which `copy` is not (no `WASM_WORKERS` under `lab/decode-bench` or `client/decode/wasm`), so the
verdict stands; the reading names one file where the option has two readers. No fix row (§Rules: wording minors are gathered).

## Gate pieces on the fix merged onto `claude/release-v0` (`9c7399ff8` + `849cca0fb` = scratch `ab5e03ced`, clean)

`checks.log` (here): comment budget, line-doc sizes (`docs/lines/client.md` 12 284 bytes, limit 12 288), TS build and
tests, the six `client/decode/*.test.mjs`, downloader and consumer tests, both type-checks pass; `check_links.py`: the
base's same 3 unresolved, none from this change. `scripts/gate.sh --brief` (`gate.log`) stops at its prerequisites
(no `client/transport/wasm/pkg/transport_wasm_bg.wasm`), so the worker-safe check, the contract suite, the browser steps
and the decoders' rebuild did not run here.
CI on PR 911 at `849cca0fb`, read 20:37 UTC: `parts`, `gate (native)`, `gate (lab)`, `deploy` success; `gate (product)` still running (not waited for).

Fixtures: cloud container, Linux x86-64, Node 22.24.0; no emsdk (no `copy` build), no browser run, no time measured.

## Verdict

No blocker. B1 of the previous review is closed; nothing else changed; the simpler form is this one (one argument out).
Ready to merge: `claude/decoder-threads-out`, `849cca0fb`. Not merged.
