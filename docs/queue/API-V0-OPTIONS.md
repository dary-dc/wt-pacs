state: done
started: 2026-12-06 12:18 UTC
heartbeat: 2026-12-06 12:20 UTC
by: 5sNgL8zB
outputs: claude/api-v0 cceb0ea5f (from main ab2cc0fb0): docs/design/api-v0.md (new), docs/lines/client.md one In flight entry; nothing built, no PR (the row names none), nothing merged; API-V0-OPTIONS-REVIEW appended
## Resume
Done. Nothing owed by this row; its review reads the page blind.
## Result

The page `claude/api-v0:docs/design/api-v0.md`: options and recommendations for the client's two APIs, code read at
`claude/release-2026-12-07` `972b5fe3b`, the probes at their tips. Nothing run here; every number quoted from its status file.
* **D1 downloader messages** (read: 12 in, 12 out; the product never sends `fill` or `cancel`): take `fill`, `cancel` and the
  generation out (`claude/delete-fill-cancel` `363632e45`) and the consumer's own Worker (`claude/delete-own-worker` `7a5c4c600`),
  leaving 10 in, 11 out; keep `recycleAtBytes` (WebKit's 16 MB stall) until an Apple device is checked. One verb for both downloaders
  considered, not recommended (`want` replaces the set, `ask` adds). Evidence: gates green, mutants killed, blind reviews; not timed.
* **D2 `View`**: 15 product names; `tick` out (probed); `ledger`, `check`, `cine`, `repaint`, `valueAt` and `lab` are the viewer
  check's channel (probed: the gate fails without them), so one lab door is proposed, **not probed**: a row should probe it.
* **D3 config**: `start` copies any key into `cfg` (22 read): one typed config refusing an unknown key; `?opts` already lab-only on a
  deployed host; `?fill=0` and `?window=v0` stay (one-mode run; the ask bound undecided).
* **D4 exact path**: A for V0 (C -39 to -50 % on clean links, +28 to +116 % under 1 % iid loss; one cloud host, relay, `dbts_b1`).
* **D5**: PR 496's `--raw-quic` off by default; deleting `client/native` is the owner's.
Fixtures and limits: none run; one code tip read; the probes' own (one container, headless Chromium, the gate's synthetic series).

**For the owner, in plain words.** The viewer has two inner conversations: the page with the view's thread, and that thread with
the downloaders. Both grew words nobody uses. Experiments deleted each group and ran the full test gate; the page recommends
dropping the downloader's old fill/forget commands and an unused way to start its thread, one unused `View` method, putting the
test-only methods behind one lab door (to be tried first), one named settings list that refuses typos, today's separate line for
the lossless frame (the shared line lost on a lossy link), and the native protocol off by default. Six decisions, one line each,
end the page.
