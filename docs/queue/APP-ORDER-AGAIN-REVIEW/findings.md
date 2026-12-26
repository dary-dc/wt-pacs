# APP-ORDER-AGAIN-REVIEW: findings on PR 944 (`claude/app-order-again` at `fecec160c`)

Blind review (this session wrote none of the work), 2026-12-26. A docs row: nothing to rerun but the checks below.
Read: `docs/app/README.md` whole; the diffs of `decision.md`, `routes-without-a-link.md` §6, `routes-by-channel.md` §3
against the last merge (`0fdcb8165`); every number of README §A, §C, §B and §What our transport still gains against
its evidence page at the branch it links.

**Verdict: no blocker. Ready to merge: claude/app-order-again, fecec160c.** The row is marked "not merged": nothing merged.

## Checked

* **The brief's order** (*checked*): the 12-25 rules first (14:50, 16:45), A first with its link weighed by its total,
  then C and B; the baseline drawn apart (`0`); Android, the iPhone and computers apart in §What our transport still
  gains; the named rows (link share or pass, link total cost, ring lean, iPhone lean, the proxy, the page kept whole,
  the control arms, Wi-Fi QUIC on computers, Rust only, the Rust window) each taken in or named as owed.
* **The four corrections** the brief names are made in place and marked *corrected 2026-12-25* (`decision.md` §1 and
  its order; `routes-without-a-link.md` §6 now holds the baseline as a column; `routes-by-channel.md` §3).
* **Numbers** (*checked*, each against its page): 1.98 / 1.90 / 1.73 × (`client-cost-emulated.md` 108, 140); the link
  table's 0.96, 1.02, 0.94, 1.00, 0.99, 1.22, 1.11, 1.43, 1.17, 1.07, 1.03 and the off-UI-thread 1.18 and 1.30
  (`link-total-cost.md` 182–230, 350–352); 0.42, 0.78, 67 against 24 ms (`ring-fewer-notices.md` 106–120); +22 to +25
  ms (`port-to-worker.md` 98–125); 1121–1134 → 208–290, 0–249, 188–253 ms (`redial-after-a-drop.md` 268–270); 3 of 16,
  0.7–2.8 s, 0.05 and 0.08–0.12 s (`native-gain-android.md` 133, 237–248); 23 of 24, 178 and 459 ms
  (`under-page-whole.md` on its fix branch, 133, 246–247); 243 / 231 lines, about 8 against 38 MB (`swift-app.md`);
  462 lines and 14 of Java (`rust-app.md`); Lockdown's missing WebAssembly, WebGL2, WebTransport (`probe.md` §Protocol 3).
* **Links**: all 13 cross-branch links resolve at their branch tips. `check_links.py` on the tip (a fast-forward of
  the base `aa62b4f8d`): 4 unresolved against the base's 3; the added one is `page-through-our-proxy.md:130`, from the
  merged branch, owned by its queued gate fix (as the row's result says). Comment budget ok; every line doc under
  12 288 bytes. The gate's other steps not run here (no WASM build in this container); CI did not run.

## Minors (none blocks; for the gathering row)

* m1. README 78–79: "our viewer's callbacks are at most 2.4 % of a scroll phase" has no link and no label; its source is
  `viewer-scroll-hold.md` on `claude/viewer-scroll-hold-fix` (simulators, scripted events, behaviour only).
* m2. README 76–78: "+18 to +28 ms p50 … iOS 26.4 and 26.5 the same": `leanest-link-on-the-iphone.md` 200–203 has
  `scheme-each` at +34.8 and `scheme-offmain` at +29.0; "the same" should be "+18 to +35".
* m3. README 97: "The drag's cause is Android's back gesture" links `rust-app.md` on `claude/rust-app-trial`, which
  says "cause not found"; the cause is the drag row's (its review: kept from the back gesture, 15 of 15 and 14 of 15).
  Link that row's page.
* m4. README 48–49 says A cannot run in Lockdown Mode (*measured*, simulator); §Not closed 173 lists "Lockdown Mode for
  A and B". For A it is closed on the simulator; only B's is open.
* m5. README 119–120: the page keeping its controls' fix review is "in flight, with one blocker open"; that review is
  done with B1 open (a write on a dead session ends the view instead of dialling again). Its fix is what is owed.
* m6. README 116: "Outcome A" (the trial's outcome label) beside route A reads as the route; "the first outcome".
* m7. The ring page's run shows the port at 0.60 and 0.87 × the loopback (`ring-fewer-notices.md` 109, 118), against
  the link table's 0.99–1.22; the page quotes the ring's shared memory but not its port. Review owed there; say so.

## The argument for the route ranked last on each phone

The page ranks A, then C (rules 1 and 2), then B, on both phones; the baseline is not a route. So B is last on each.

**The iPhone: the case for B** (*theory*, from the page's own evidence). Every failure the iPhone cell can find in A
(README §Which measurement decides: painted ≠ decoded, a decode over 500 ms on one thread, web-content peak over 1.50
× Safari's) is a failure of the web engine's decode or paint. B moves exactly those out of WebKit and keeps every
screen of the release. Its link carries 16–200 bytes a gesture, so the main-thread hop that every way of feeding frames
pays on iOS (+18 to +35 ms p50) touches gestures, not frames. By the page's own accounting C costs B's price (a second
decoder and painter) **plus** every screen again, so B is the cheaper of the two. And B's page needs no WebAssembly,
WebGL2 or WebTransport, which Lockdown Mode removes (`probe.md` §Protocol 3), so B is the only route that keeps our page
and could serve a reader in Lockdown Mode (not run: plain script and the controls' storage under Lockdown are not
checked; IndexedDB is absent there).
**Does the page answer it?** In part. It gives the rule (no link where it can be avoided) and B's cost (a second decoder
and painter, the strip and telemetry not carried). It does not weigh B against C where A fails: its decision table sends
A refuted on the iPhone to "C (Swift screens first), or wait for WebKit", and `routes-without-a-link.md` §6 to "no web
view", with no line on why B, whose link is the smallest the rule could object to, does not come before C there.
That is an owner's question, not a defect of the page: the owner's 14:50 order puts C before B.

**Android: the case for B.** Native decode (1.38–1.79 × the WebAssembly on Neoverse-N2 runners, listed under C's pros
only, though B has it too) and no WebGL paint, with the screens kept. **Answered in substance**: on Android the
loopback link costs the baseline (0.96–1.02 ×) and a port to our worker skips the main thread, so A loses little that
B would win back; A's likeliest failure there is memory (1.9–2.0 × Compose), and B keeps the web view, whose memory B
has not measured. The page could say B's memory is unmeasured, so C, not B, is the answer to a memory refutation.
