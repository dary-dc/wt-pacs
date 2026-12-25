# Plan (b): does the `copy` build read `mainScriptUrlOrBlob` before a thread starts?

Read 2026-12-25 by this row, at the pins `client/decode/wasm/build/pins.sh` names (emscripten 3.1.74, OpenJPH 0.33.0 at `345a8bcd`).

emscripten `src/library_pthread.js` at tag 3.1.74, quoted verbatim:

* `initMainThread()`: `#if PTHREAD_POOL_SIZE` … `while (pthreadPoolSize--) { PThread.allocateUnusedWorker(); }` … `#endif`
* `allocateUnusedWorker()`: `if (Module['mainScriptUrlOrBlob']) { pthreadMainJs = Module['mainScriptUrlOrBlob'];` — the file's only read of it.
* `allocateUnusedWorker` is otherwise called only from `getNewWorker()`, called only from `spawnThread`, which is `pthread_create`'s path.

`copy` links `-sPTHREAD_POOL_SIZE=0` (`lab/decode-bench/copy/build.sh:27`), so `initMainThread` allocates none.
A grep for `pthread_create|std::thread` over OpenJPH 0.33.0's `src/core` finds nothing; `lab/decode-bench/copy/wrapper.patch`
and `client/decode/wasm/openjph/htj2k_decoder.cpp` have neither.

Verdict (*theory*, from the source, no build run: the `copy` glue is not built in this container): the option is never read; (b) does not apply, (a) stands.
