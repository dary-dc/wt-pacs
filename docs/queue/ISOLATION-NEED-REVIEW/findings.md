# ISOLATION-NEED-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/isolation-need` `77c8ed5b8` (draft PR 665, base
`claude/release-v0` `524e57ed0`), 2026-12-22. Read and run in a cloud container; nothing on a phone, a browser or the lab host.

## Each need traced (read)

| Page's claim | Checked |
|---|---|
| The viewer's cine uses `timeout` | `client/viewer/viewer.js:138` `view.play(cineFps)`; `client/view/view.js:162` `source = "timeout"`; the only other caller, `lab/viewer/levers.js:84`, passes `"timeout"`. At `524e57ed0` `SOURCES.wait` is still in `client/view/clock.js` (product tree) but no caller names it; PR 637 moves it to the lab. Holds. |
| `pixels: "shared"` is a lab key | `client/transport/consumer.js:32` `LAB_KEYS`; `client/decode/decoder.js:19` `shareFrames(m.pixels === "shared")`; set only through `lab/viewer/levers.js` (grep of `client/` and `lab/` outside the AV1 lab's own pages). Holds. |
| Shipped decoders not threaded, memory not shared | `client/decode/wasm/build/inside.sh`: `-msimd128`, no `-pthread`. Memory sections of `built/{dav1d,openjph,xxh3}/*.wasm` re-parsed here: flags `1` each (maximum present, shared bit `0x02` clear). Their glue names neither `SharedArrayBuffer` nor `Atomics` (grep rc 1). Holds (measured: the committed binaries). |
| Transport WASM has no atomics | `client/transport/wasm/build.sh:5` `RUSTFLAGS` `--cfg=web_sys_unstable_apis` only; `wasm-pack build --target web`. Holds (read; the pkg is not built here). |
| Other `SharedArrayBuffer`/`Atomics` in `client/` | `contract/` rig and fake decoder, `paint/check.html`, `paint/settle-count-worker.js`: check and test pages, none shipped. Telemetry only reports the flag. Holds. |
| 100 µs timer moves no product decision | Theory, labelled so on the page. Not contested. |
| Deploy sends and checks the headers | `deploy/nginx/wt-pacs.conf.template` (three headers kept, only the comment changed), `deploy/check_equivalence.sh:121-153`, `deploy/deploy.sh:28`. Holds. |

MDN quotes: not re-fetched; they match the wording of MDN's pages as known to the reviewer. Embedding costs are derived and labelled so.

## Tests mutated (run, node 22.24.0)

Base: `consumer.test.mjs` 0, `levers.test.mjs` 0. Each mutant on the branch's tree:

| Mutant | consumer | levers |
|---|---|---|
| M1 `consumer.js` from the parent (refusal back) | **1** | 0 |
| M2 refusal only when `decode: false` | **1** | 0 |
| M3 lab guard deleted | 0 | **1** |
| M4 lab guard inverted | 0 | **1** |
| M5 lab guard on any opts (pixels condition dropped) | 0 | **1** |

All five killed.

## Scope and simpler form

11 files: the refusal and its test, the lab guard and its test, the page, `design.md` *Open* entry, `ARCHITECTURE.md`,
`client/README.md`, `deploy/README.md`, the nginx comment (now untrue: "The page needs SharedArrayBuffer"), the line doc.
Nothing outside the brief; no default changed (headers kept, deployed page still isolated). No simpler form found.

Nits, not blockers: `aPageNotIsolatedStarts` leaves `crossOriginIsolated = true` where `levers.test.mjs` deletes it;
a lab page served without isolation that names the `wait` clock now fails in the worker (`SharedArrayBuffer` undefined)
rather than at `connect` — after PR 637 that clock is the lab's, and its pages are served by the dev server, which isolates.

## Gate

`scripts/gate.sh --brief` stops at prerequisites: no `client/transport/wasm/pkg` (no wasm-pack in this container; not
installed, per the procedure). Run instead on the branch: the 39 `node *.test.mjs` the gate lists (0 failed),
`scripts/comment_budget.sh` (ok), `scripts/check_lab_absent.sh` (ok), the six `deploy/*_test.sh` (ok), `git diff --check`.
Not run: browser steps, server tests (no server change), decoders' rebuild, contract run.

ready to merge: claude/isolation-need, 77c8ed5b8
