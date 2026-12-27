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

## Results (2026-12-27, *measured*, run 52172501933 at `e70a239eae`)

Raw rows: [`ring-per-process/52172501933/`](ring-per-process/52172501933/) (`rings.jsonl` a row per death,
`maps-carrier.txt` every `carrier` mapping read, `gone.jsonl` the recovery). Device: `android-36` `google_apis` x86_64,
WebView `com.android.webview` 162.0.8232.0 (the snapshot). Every death proved: the renderers' ids change, the shell's
`render process gone` event; the app's process id is the same through each arm's three deaths.

| arm (order) | after death 1 | after death 2 | after death 3 | bytes the reset dropped, by life |
| --- | --- | --- | --- | --- |
| branch (1, 2, 6) | 1 mapping, 16 MiB | 1, 16 MiB | 1, 16 MiB | 0, then 4 143 267 / 3 779 916 / 5 051 775 at the fill's death, then 0, 0 |
| parent (3, 4, 5) | 2 mappings, 32 MiB | 3, 48 MiB | 4, 64 MiB | — (`ringsNeverFreed` 2, 3, 4) |

* On the branch the one mapping keeps its address through the three deaths (`maps-carrier.txt`): the same ring, posted
  to each new view and accepted; the WebView maps it no second time in the app's process. Each parent death adds one.
* The reset is needed on this fixture: the page that died in its fill held 3.8 to 5.1 MB of places told but unread.
  Without it those places would stay held for the next life (the Rust mutant below). The pages killed at rest held none.
* The app's TOTAL PSS (`dumpsys meminfo`, the same rows) after the third death: 142 to 145 MB on the branch, 158 to
  159 MB on the parent. PSS counts only the pages touched, so it is not the 16 MiB a ring maps.
* Recovery, `gone.sh`'s shared arm on the branch (3 rounds, `gone.jsonl`): fill, rest and app back 9 of 9 at the slice
  kept (1, 18, 18), the memory signal ending nothing, the same as the parent's rows in
  [route-a-process-gone.md](route-a-process-gone.md) §Results. Its step times are not compared: another run.
* Not exercised on the device: no reset was refused (no `the ring still held` event) and no give-back came from an ended
  life (no `dropped` event). Those two paths are shown by the Rust tests and the code alone.

**Mutants** (`cargo test -p viewer-shell-carrier`, this container): each new test fails on its mutant and passes
without it, 21 of 21.

* `Places` not reset in `Ring::reset`: `a_reset_ring_takes_its_whole_size_again` fails ("the dead life's place was
  still held", the whole-ring envelope waits 1 s).
* the session check removed: `a_ring_a_session_holds_is_not_reset` fails (a reset while a clone is held).
* the journal not reset: `a_reset_empties_the_journal` fails (`WRITTEN` still 1).

## Verdict, with its scope

One ring per process holds on the Android emulator: the shared memory the app maps stays at one 16 MiB ring through
three page deaths, where the parent's build adds one per death, and the reader comes back as before. Scope: one
emulator, one WebView build, the shared link without its journal (the journal's reset is shown by the Rust test only),
behaviour and mapped bytes, no phone. Not shown: how a real phone's memory limit treats either build.

## For the owner, in plain words

On Android, when the page inside the app crashed and came back, the app used to set aside a fresh 16 MB block of shared
memory for the new page and never release the old one, so three crashes cost 64 MB. Now the app keeps one block for
its whole life and hands it to each new page after clearing what the dead page had left in it. On the emulator the
memory stayed at one block through three crashes, and the viewer came back to the right slice every time. The clearing
matters: the page that died mid-load had left about 4 MB marked as still in use.
