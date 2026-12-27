# Does the Android shell's shared link hold one ring per process, not one per page life?

Protocol written and pushed 2026-12-27 by the row's worker, before any counted run. Scope: the Android lab shell
(`lab/viewer-shell/android`), its shared link (`link=shared`); the messages link and iOS are untouched.

## 1. The decision

The shell opens a new 16 MiB shared ring at each page life and keeps every ring's mapping for the process
(`MainActivity.kt` `mappings`, `Native.kt` "the ring is never freed", *read* at `4003359539`), so each page whose process
ends leaves one more 16 MiB held: `ringsNeverFreed` counted 2 after one death ([route-a-process-gone.md](route-a-process-gone.md)
§Results, *measured*). Decided here: which of two forms ends it.

* **One ring per process** (chosen): the ring, its journal and their mappings are made once; each new page life is
  posted the same buffers after the ring's places and journal are reset. Removes the per-life `ringOpen` and the
  growing `mappings` list.
* **The ring freed with its sessions** (ruled out, *read*): androidx.webkit 1.19.0-alpha04's `SharedArrayBuffer` has
  `allocate`, `mapAndCreateByteBuffer` and `getSize` and nothing that unmaps or frees it; its source says the region "is
  mapped into the application's address space the first time this method is called". The mapping would go only when the
  garbage collector takes the Java objects, at a time no code orders.

## 2. What orders the reset against a dead page's last read

* **Rust writes** (the old life's sessions): `Session::run` stops every reader (`readers.shutdown()`) before it returns
  and drops its `Arc<Ring>`; a reader holds a clone until it stops. The reset (`Ring::reset`) is refused while any
  clone but the shell's own exists, and the shell asks again 50 ms later; the new page is posted nothing until it
  succeeds. A dial clones the ring only from the port's callback, on the UI thread, as the reset is called: the two
  cannot interleave.
* **The dead page's own reads and writes**: its process has ended, so it reads and writes nothing more. A give-back it
  posted before its end may still be queued on the UI thread: each life's callback gives back only while its life is
  the ring's current one, so a late one is dropped, not taken from the new page's places.
* **A page that is not dead** (an activity recreated in the same process; the manifest's `configChanges` makes this rare):
  its `WebView` is now destroyed in `onDestroy`, which ends its scripts (*theory*: the platform's documented
  `destroy`); the same life rule drops its give-backs.

## 3. Outcomes and what each leads to

* Mapped shared bytes flat across three deaths on the branch, growing by 16 MiB per death on the parent, recovery as on
  the parent: one ring per process holds; the row ends done.
* Flat, but a recovery lost or slower to come back: the reset is ordered wrong or too late; a fix row.
* Not flat on the branch: the buffer is not reused (the WebView copies or refuses a buffer posted to a second view);
  then the second form is all that is left, its limit above stated.

## 4. Predictions (*theory*) and what refutes them

* Parent: the app process's mappings named `carrier` grow by a whole multiple of 16 MiB at each death; branch: the
  same sum at every reading (16 MiB if the app alone maps it; the WebView, in the app's process, may map it once more).
  Refuted by a branch reading above its first after any death. (Amended before any run, 2026-12-27: it read "sum to
  16 MiB × (deaths + 1); branch: 16 MiB at every reading", which assumed one mapping per ring.)
* A buffer already posted to a destroyed view is accepted by the next view (nothing in androidx.webkit forbids it);
  refuted by the new page receiving no ring (`link` falls back) or `postWebMessage` throwing.
* The reset finds held places after a death in the fill (the dead page had places told but not read): `native.reset`
  lists the bytes each reset dropped. Zero at every death would mean the reset is never needed on this fixture.

## 5. The runs

Workflow `.github/workflows/ring-per-process.yml`, on a push to this branch only. Two APKs from one job: the parent
(`4003359539`) and the branch tip, the same Rust and the same emulator. `lab/viewer-shell/android/ring_maps.sh` starts
the app on `link=shared` and the `gone` visit, kills the page's process three times (the first at its first picture, as
`gone.sh`'s fill; the next two at rest), and after each recovery reads `/proc/<app pid>/maps` (the sum and count of the
mappings whose name holds `carrier`) and `dumpsys meminfo` (TOTAL PSS). Arms interleaved in the seeded order (seed
20261227): branch, branch, parent, parent, parent, branch. Then `gone.sh`'s shared arm on the branch, 3 rounds, for the
recovery against the parent's rows ([route-a-process-gone.md](route-a-process-gone.md) §Results).

**The mutant**: the Rust test `a_reset_ring_takes_its_whole_size_again` fails with `Places` not reset (shown in §Results);
the reset bytes in `native.reset` show whether the device would.

## 6. Fixtures and limits

`dbts_a1` as `scripts/demo-series.sh` makes it; `series-server --raw-quic` and `lab/loopback-relay` on the runner;
GitHub's `ubuntu-24.04`, `android-36` `google_apis` x86_64 emulator (Pixel 6 profile, 4 GiB), the Chromium snapshot's
WebView (the stock one offers no shared memory). Behaviour and mapped bytes only: no time, and no phone's memory limit.
