# IPHONE-NAMED-BUFFER-LIVE-REVIEW: findings

Blind review (2026-12-27, session `JVv1DYRx`; the work's status file names `sXU399x3`) of `claude/iphone-named-buffer-live`
at `0b08523fe` (PR 1074), against its brief, its plan and §Reviews of `docs/queue-measure-2026-12-22.md`.
Read: `lab/devices/memory-doors/` (Doors.swift, page/doors.js, page/pattern.js, run.sh), the workflow,
`docs/app/evidence/iphone-memory-doors.md` and the five pages corrected, the raw rows of run 52155015626. WebKit opened
on 2026-12-27 at `WebKit-7625.2.8.10.7` and `WebKit-7626.1.17.10.8` (raw files from WebKit's public repository).

## What holds

* **The write is after the sharing (the brief's first check): holds.** `addBuffers` runs while the configuration is built,
  before `WKWebView(frame:configuration:)` exists (`Doors.swift:137-138`). The page reads both strings and records
  `before` synchronously (`doors.js:124-126`), then `await ask("write-live")`; the app's handler runs `live?.writeB()`
  and only after it `replyHandler(true, nil)` (`Doors.swift:168,186`); the page reads again after the reply. Rows: `live`
  and `liveOff` `before: A`, `heldAfter: B`, `freshAfter: B`. A copy made at any time before the write could not turn a
  held string to B, so the result is a share, not a later snapshot (*derived* from the code and the rows).
* **The source lines at the tag the simulator runs (the brief's second check): hold.** At `WebKit-7625.2.8.10.7`:
  `WKUserContentController.mm:262-263` `if (isInReadOnlyRegion(dataSpan))` /
  `sharedMemory = WebCore::SharedMemory::wrapMap(dataSpan, WebCore::SharedMemoryProtection::ReadOnly);`;
  `SharedMemoryCocoa.mm:154,158` `wrapMap` → `Handle::createVMShare`, `:196`
  `mach_make_memory_entry_64(… VM_PROT_IS_MASK | MAP_MEM_VM_SHARE | MAP_MEM_USE_DATA_ADDR …)`;
  `WKUserContentController.h:152,158` `addBuffer:` and `removeBufferWithName:`; `SharedMemoryJSBuffer.cpp:49`
  `ExternalStringImpl::create(…)`; `WebKitNamespace.idl:31,34` `Exposed=Window`, `buffers`. Each quoted line is there, at
  the line cited.
* The amendment `dca8ebf76` (18:36:49 UTC) was pushed before the counted run 52155015626 (created 18:49:12 UTC, head
  `7a22a23b2`, whose change from the amendment is the harness's step timing and the page's log line).
* Every number in the string table recomputes from `rows.jsonl` (medians over five rounds, 16 MiB an arm); every arm read
  exact but `encodeInto` (1 556 480 bytes). The workflow is on the row's branch only, `contents: read`, actions pinned.

## Blockers

* **B1. The link in words drops the alignment a newer WebKit asks for.** The page's own other tag,
  `WebKit-7626.1.17.10.8` (the next train: 626 after 625), calls `SharedMemory::wrapMapWithZeroedEdges(dataSpan)`
  (`WKUserContentController.mm:263`), which shares only a span whose start **and** end are page-aligned:
  `if (start == interiorStart && end == interiorEnd)` / `return wrapMap(data, Protection::ReadOnly);`, and otherwise
  remaps the interior with copy set, `mach_vm_remap(…, mach_task_self(), interiorStart, true, …)`, and `memcpySpan`s the
  edges (`SharedMemoryCocoa.mm:172-215`): a snapshot (*derived*). The run's `liveOff` (16 bytes in) is live only on the
  625 train. Yet the correction in §Verdict "leanest that stands" replaces "read-only page-aligned mapping" with "any span
  of a read-only region is shared", `link-share-or-pass.md`'s corrections say the same, and §The named buffer as a link
  asks for a ring with no word on alignment. A ring added at an unaligned address or length would read stale frames,
  silently, on the next train. Simplest fix, text only: the link's rule is a read-only mapping whose start and length are
  multiples of `vm_page_size` (live on both tags, *measured* on 625 and *derived* on 626); the unaligned span "live on
  the 27.2 simulator's train, a snapshot from the 626 train by source"; P1's verdict scoped the same way.
* **B2. The scheme arm is below its best: the app builds the frame on every fetch.** `webView(_:start:)` answers
  `frame.bin` with `pattern(MIB, k: 0)` (`Doors.swift:200`), a fresh `Data(count:)` and a checked scalar loop over 1 MiB
  (`fill`, `Doors.swift:23-27`) inside the 16 timed fetches; the app's scheme today hands bytes it already holds. Not
  measured; *theory*: at 0.5 to 1 ns a byte that is 0.5 to 1 ms of the scheme's 3.00 ms a MiB, enough to move "0.4×" to
  0.5–0.6× and to break "still under half the time of the app's present scheme" in the owner's text; the direction
  (buffer below scheme) would hold unless it is over 1.8 ms. Simplest fix: build the frame once when the app starts and
  answer with that `Data` (one line moved, the per-request work removed); rerun the counted job (the brief's third
  runner job); restate the table, P7, the verdict, the owner's text, and the figure where it was copied:
  `leanest-link-on-the-iphone.md`, `routes-compared.md` (K-c2), `docs/app/README.md` if it quotes it.

## Minors (none blocks; the fix row takes them, being in these lines already)

* **m1.** The 8625 ↔ 7625 match is labelled *theory* ("the first digit names the platform, as the iOS 27.2 and macOS
  tags share the rest"); the tag's own `Configurations/Version.xcconfig` derives it: `MAJOR_VERSION = 625;` …
  `NANO_VERSION = 7;` (lines 24-28), `SYSTEM_VERSION_PREFIX[sdk=iphone*] = 8`,
  `BUNDLE_VERSION_Production = $(SYSTEM_VERSION_PREFIX)$(FULL_VERSION);`. Quote it, label it *derived*.
* **m2.** The live check's one discriminator was never mutated: the `native` mutant spoils byte 1000 of A and of B alike,
  so its rows read `neither at 1000` before and after and cannot show the check reporting a snapshot. A mutant whose
  `write-live` writes nothing (expect `freshAfter: A`, `heldAfter: A`) costs one visit on the rerun B2 needs.
* **m3.** "1.19 (0.50 + 0.56)": the parts are each a median, so they do not sum to the total's median; say so in the
  table's caption.

Not run here: the gate (a review of docs and a lab app; nothing merged). Ends with fix rows:
IPHONE-NAMED-BUFFER-LIVE-FIX and IPHONE-NAMED-BUFFER-LIVE-FIX-REVIEW, appended to the queue file.
