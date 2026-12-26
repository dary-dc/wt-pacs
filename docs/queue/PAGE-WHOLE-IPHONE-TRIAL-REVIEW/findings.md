# PAGE-WHOLE-IPHONE-TRIAL-REVIEW: findings

Blind review, 2026-12-26, of `claude/page-whole-iphone` at `0609db250` (draft PR 974 into `claude/page-whole-android`),
against PAGE-WHOLE-IPHONE-TRIAL's brief and plan in `docs/queue-measure-2026-12-22.md`. The reviewer wrote none of it.

## Checked

* **Protocol before the counted run.** `1cd548f7f` (07:22 UTC) is an ancestor of `611e3e8e1`; run 51917097087 is at
  `611e3e8e1`, attempt 2 (series job re-run), conclusion success (`gh api .../actions/runs/51917097087`). The setup run
  51914819378 is at `53bf637f0` and is not counted; run 51920930021 at `3462832b1` cancelled, not used.
* **The rows are the run's.** The committed `lab/page-whole/rows/ios-51917097087/**` are byte-identical to the run's
  artifact `page-whole-iphone` (id 17900874758), five files compared with `cmp`.
* **Order.** Each round's six visits are in the order `random.Random(20261226 + round).sample(...)` gives, re-derived.
* **Numbers recomputed from the rows** (*derived*): fill 56/56 exact, on demand 3/3 exact, UDP-dropped on demand 3/3
  exact, each round; every dropped visit logs "goes over TCP" and "the server's WebSocket" once, no passing visit does;
  first picture 2844/1909/2175 (median 2175) and dropped 2593/2422/3004 (median 2593); on demand's first shown 1643/
  1951/4436 (median 1951) and dropped 2207/2330/2516 (median 2330); doors 403/403 in all three; return ask 691/467/520,
  scrolls before 100–410; loss to new session 172/105/180 ms; first path 7–143 ms after launch. All as the page says.
  `crossOriginIsolated` false in every fill and on-demand row. Runtime iOS 26.2 (23C54), Xcode 16.4, SDK 18.5 (`device.txt`).
* **Mutant.** Its step edits `App.swift`'s `ws_url` and fails if the edit did not apply; its row: "the WebSocket dial
  failed (code 1006)", six `403 Forbidden` in the relay's log. Not redone (no macOS here); read from the rows.
* **Counts** by `page-kept-whole.md` §4's rule at `611e3e8e1`: `App.swift` 88, `ios.rs` 39, `lib.rs` 370. As stated.
* **Workflow.** Push to its own branch only, `contents: read`, no secret, actions pinned by the same commits as `gate.yml`
  and `page-whole-android.yml`, no existing workflow changed.
* **Nothing outside the brief.** The diff from the merge base: the workflow, the page, the line doc's entry, `ios.rs`,
  `mod ios;`, a Cargo comment, `lab/page-whole/ios`, the rows.
* **No simulator time quoted as a phone's.** Every time in the page sits under *Measured* on the simulator; the first
  picture's medians are said to be "a simulator's times, not a phone's"; the plain-words part quotes none.
* **Scratch merge** onto `origin/claude/page-whole-android` (`cd4bc6417` in a scratch tree): clean; every line doc under
  12 288 bytes (`app.md` 8 845); `scripts/gate.sh --quick --no-browser --parts lab,native` GATE OK in 202 s (`gate.log`).
  The product part was not run here (its WASM build absent from this container); `ios.rs` is compiled only for iOS,
  by the workflow's run. CI's gate did not run on PR 974.
* **The simpler form looked for.** None smaller found: the scheme handler, one monitor, three C calls; `ios.rs` mirrors
  `android.rs`.

## Blockers

None.

## Minors (for the row that gathers them; no fix row)

* **m1** The page's *The door* says the doors were knocked on "while the page filled"; `run.sh` knocks in the return
  visit after its first picture, jump and five scrolls, the page open on demand. Say "while the page was open, its
  session live".
* **m2** The protocol lists suspension as something the simulator cannot show; the return row shows the simulator
  does suspend the app (*derived*, the 15 s ping did not hold the QUIC). The result should say this in one line, and
  keep owed only how a phone suspends (its timing, its limits on a listening socket).
* **m3** The return's 467–691 ms against 100–410 ms is an ask after a re-dial against adjacent scrolls in one visit,
  not interleaved arms; the finding is the behaviour (the session ended, a new one dialled). In the ledger's Result
  and the appended RETURN-FIX brief the ms stand without "the simulator's"; label them so.
* **m4** (*theory*, the shared library, not iOS's code) `Relay::network_changed` replaces the QUIC endpoint before it
  compares the network, so each `NWPathMonitor` update with the same network binds a new UDP socket. Live sessions keep
  theirs; no reader cost is predicted. Simplest form: swap the endpoint only when `send_if_modified` reports a change.
  No fix row: a bind per path update, nothing the reader, server or network pays.
* **m5** `docs/lines/app.md`'s entry says "Owed: its blind review"; on merge it should name this review and the
  RETURN-FIX row owed.

Ready to merge: claude/page-whole-iphone, 0609db250.
