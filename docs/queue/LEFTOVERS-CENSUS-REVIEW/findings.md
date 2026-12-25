# LEFTOVERS-CENSUS-REVIEW: findings

Blind review (`by: EjgYCXqV`; the census `by: YbS8hxh8`), 2026-12-25 01:18–01:40 UTC, of `docs/lab-only-in-the-product.md`
on `claude/leftovers-census` `f012a120e` (draft PR 851), against the code at its base `2b7610d05`, the open branches as
fetched at 01:20 (233 not merged into `claude/release-v0` with a non-merge commit since 2026-12-10) and the queue file's
SIMPLIFY-NOW steps 4–5. Nothing run, nothing built: a reading, each finding with the search that shows it.

## Blockers

**B1. A thread pool on one frame in the product tree, missed.** The page's §1 says "Who sets it: nobody in the
product", its §3 "nothing of §1 is on the native part's list", and the plain words "the product never decodes one frame
on several threads". The native client in `client/` does:

    client/native/src/decode.rs:24:    fn av1_threads(n: c_int);
    client/native/src/decode.rs:44:        THREADS.call_once(|| unsafe { av1_threads(0) });
    client/native/src/main.rs:209:    format!("{} dav1d_threads=auto", native_client::decode::versions())
    ingest/coded-frames/decode.cpp:24:int threads = 1;
    ingest/coded-frames/decode.cpp:29:extern "C" void av1_threads(int n) { threads = n; }
    ingest/coded-frames/decode.cpp:36:  settings.n_threads = threads;

(`git grep -n av1_threads 2b7610d05`.) dav1d's `n_threads = 0` is one thread per logical core (source, `include/dav1d/dav1d.h` at tag 1.5.1 on
code.videolan.org, read 2026-12-25: "int n_threads; ///< number of threads (0 = number of logical cores in host system,
default 0)"). The crate is paused and off the
served path (`docs/lines/native.md`), but it is in the tree the brief names (`client/`), and it is what the no-link routes
the owner put first on 12-25 (a native core with its own decoders, APP-ROUTES-WITHOUT-LINK (1b); `decision.md`'s "the
decoders too" column on `claude/native-transport-decision`) would start from. The ×1.00 the page quotes for dav1d is
WebAssembly with two threads in headless Chromium; no measurement of native dav1d on its automatic count is cited, and the
compose app's cross-build of the same `decode.cpp` (`lab/compose-app/core/decoders.sh`) never calls `av1_threads`, so the
two native consumers already differ. *Fix:* a §1 row for `av1_threads` (where, who sets it, what is measured: nothing on
native, say so, and the verdict: keep, set 1, or a measurement for the native-decoder route), §3 and the plain words
corrected in place.

**B2. `--advise-tile-names` has a pending user; "remove" breaks it.** The page's §2 says its only user is
`lab/disk-access-bench/tile_advice_ab.py`, closed "not adopted", and SIMPLIFY-NOW step 4 removes it. Three open branches
carry a measurement plan whose arm A2 passes it:

    refs/remotes/origin/claude/disk-readers:lab/disk-readers/run.sh:40:declare -A FLAGS=([A1]="--ask-slots 1" [A1aa]="--ask-slots 1" [A2]="--ask-slots 1 --advise-tile-names"
    refs/remotes/origin/claude/disk-fills-first:lab/disk-readers/run.sh:52: (the same)
    refs/remotes/origin/claude/fill-one-buffer:lab/disk-readers/run.sh:52: (the same)

`claude/disk-readers` is draft PR 648 into `claude/release-v0`, reviewed "Ready to merge: `claude/disk-readers`,
`461b927e0`" (DISK-READERS-PLAN-FIX-2-REVIEW, done), with PRs 678 and 705 stacked on it; the owner asked for "more data on
the disk readers across machines" (`docs/lines/coordination.md:155`). By the page's own rule ("A lever a pending queue
row needs is kept, the row named") the verdict is **keep while PR 648's run is owed**, and step 4 drops it. *Found by*
`git grep -E 'advise-tile-names|…' <ref> -- lab scripts .github` over the 233 branches; the census's search names only
`fill-resumes-after-asks`, `hold-sessions` and `threads`, not this lever.

## Major

**M1. `flip-glue.js` cannot "take `?all` from its own URL" (SIMPLIFY-NOW step 5, the page's §1 table).** The glue is
fetched and evaluated as a `new Function` body (`client/decode/wasm-glue.js:7–9`), in a module worker: it has no
`document.currentScript`, no `import.meta`, and `self.location` is the worker's. The only channels into it are the
factory's options and the `name`. Step 5 as written has no working form; the simplest that does: two glue files
(`flip-glue-first.js`, `flip-glue-all.js`, one import of a shared body) or the mode carried in `d.dir`. The fix row
names one and corrects step 5.

## Minors

* **m1. Step 4's and §2's file lists.** `hold_sessions`'s branch is in `server/src/transport/server.rs:129` (its test at
  2288), not `link.rs`; `advise_tile_names` is read in `server.rs:221` and `pipeline.rs:387`, with the advice in
  `read_path.rs:367`; `--hold-sessions` is also named in `server/Cargo.toml:25` and in the absence check's pattern
  `server/scripts/check_telemetry_absent.sh:42,44`, which a removal must edit; `fill_resumes_after_asks` is in
  `server.rs:3099`'s test.
* **m2. The HTJ2K fill's machine.** §1's table gives "4 cores" for both the frame and the fill; the fill ran "three
  decoder workers on 3 cores" (`docs/decode/README.md`, the fill paragraph above "On these links the wire is a fill's
  clock").
* **m3.** The search's branch count is 225 on the page; 233 here eight minutes later, the difference new branches. Say
  "at <time>".

## Checked and holding

The committed glue names neither `mainScriptUrlOrBlob` nor `SharedArrayBuffer`/`Atomics`/`pthread` (0 each, both
files); `inside.sh` builds without `-pthread`; `--fill-resumes-after-asks` and `--hold-sessions` have no runner on any of
the 233 branches (the hits are `lab/disk-access-bench/arms/*.patch` context, the removed `lab/dial-deadline/run.mjs`, and a
test named `a_reconnected_fill_resumes_…`, not the lever); `threads: [2-9]` none in `lab/`/`scripts/` (the `--threads=4`
hits are aomenc and the dav1d CLI in `lab/av1/`, not the product's decoders); every "keep" of §2 has the user it names
(`startOnNeed`, `readMin`, `networkChange`, `transportFileOnFailure`, `refuseWebCodecs` in `demo-check.mjs:19`,
`pixels: "shared"` in `lab/phone/viewer_cells.py:57` cell M); `server/dev-server.py`, `client/paint/check.mjs`,
`client/viewer/crafted.mjs` send COOP/COEP themselves; the 17–30 % (4×, from 1914×2572 up, every round), the under 3 % on
a fill and dav1d's `av1@2` ×0.96–1.04 read again at their sources and quoted as they say; `decision.md` §4's "nothing is
lost today" as quoted.

## Fixtures and limits

No fixture, no run. Code at `2b7610d05`; branches as fetched 2026-12-25 01:20 UTC; a lever passed from a shell history
or a branch older than 2026-12-10 is not found.
