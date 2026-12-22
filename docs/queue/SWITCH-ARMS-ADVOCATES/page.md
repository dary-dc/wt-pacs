# The advocates for `change=redial`, `change=recycle` and `follow=failure`

*2026-12-22, by a session that wrote neither PR 583 nor PR 590. `claude/network-change-theory:docs/transport/evidence/network-change.md`
§7 (at `059adb62b`) asks, before any round, for an advocate per candidate option who reads its code and fixes its best form, each fix
a page query or a change to that option alone. **Read from the code, not run on a phone**: PR 583 at `41066cd87`, the same lines at
`claude/lab-tools` `e305829c4`. Labels: **source** (code at those commits, quoted), **theory**, **measured** (only where said).*

**Verdict.** All three options were below their best form, each for a reason that is not its idea; each is fixed on
`claude/switch-arms-fixes` (`ecd39bce5`, draft PR 602 into `claude/lab-tools`), tested and mutated. The phone's round of §7 should
run on a build that holds PR 602 once its blind review passes. `O` and `A` (`follow=always`) are unchanged.

## The code all three share (source, `41066cd87`)

```js
addEventListener("online", networkChanged);
addEventListener("offline", watch);
navigator.connection?.addEventListener?.("change", networkChanged);

function networkChanged() {
  if (cfg.networkChange === "redial") lost(true, { idle: true });
  if (cfg.networkChange === "recycle" && session) startRecycle();
  watch();
}
```

`lost()` starts `resume()` only if no resume runs (`resuming ??=`) and only while `session` is set; `resume()` sets `session = null`,
dials, and after a failed dial sleeps `deadlines.redialMs` (1 000 ms) before the next. `startRecycle()` starts a recycle only if none
runs (`recycling ??=`).

## `change=redial`: dial a new session the moment the network changes

*Its idea:* dialling at the change beats waiting for the old session's close or the next ask (§6 item 1: "then dialling at once pays").

*Is it at its best?* No, for two reasons that are not its idea.

1. **It fires on changes that bring no new network.** It runs on every `change` and every `online`. Chrome's `change` also fires on
   new estimates, the draft's "change in effective downlink or rtt estimates" (quoted in §7); each such event on a live Wi-Fi session
   closes it and re-dials, and the owed ask is asked again. §7's re-check names exactly these as an option that **fired early** ("on a
   `change` that did not change the type, or on an `online` row"), so a loss so caused would be written as the implementation's after
   the round. Better removed before it.
2. **It fires on `none`.** If Chrome reports Wi-Fi → `none` → `cellular` (theory: the OS's default network is lost before the new one
   is made default, §3 and C2), the dial at `none` has no network and fails; `resume()` then sleeps 1 000 ms, and the change to
   `cellular` during that sleep finds `session === null`, so `lost()` returns `false` and nothing dials until the sleep ends. `O`,
   which dials at its next ask (at most `P` = 937 ms after the close), can then beat `R` by up to about 1 s on the very switch the
   option exists for.

*The smallest fix (made):* act only when `navigator.connection.type` moves to a type other than `none` since the last event; where the
type is unknown (desktop Chromium: `undefined` in a dedicated worker, **measured** in headless Chromium 159 on Linux, this container),
every event acts as before, so the lab's emulated `change` (`run.mjs --change`) is unchanged. The phone's C2 check reads `type` from
the same worker (`observe.js`'s `link.type`), so the rows show whether the fix can act: if `type` is missing on the phone, the option
falls back to the old behaviour, said in the result.

*Left, argued:* if `closed` precedes the type change, the close's own re-dial is already running and the change adds nothing: `R`
equals `O` there, which is the boundary of its idea, not a fault (measurement 1 asks exactly whether `change` precedes `closed`). A dial
already hung on the dead path is not abandoned at the change; abandoning it would change `resume()`, which `O` shares, so it is not
this option alone. Its cost is bounded by `dialMs` (5 s) and is visible in the rows as a `dial` before `t_change+` ending in
`dial-failed` after it; a switch so read is the implementation's, as §7's re-check already says.

## `change=recycle`: make the new session before breaking the old

*Its idea:* at Wi-Fi back the mobile session still works, so dialling the new path first and swapping lets the reader wait nothing
(§6 item 3).

*Is it at its best?* No: the same gate fault, with a worse consequence. A recycle started by an estimate-only `change` while on mobile
data holds `recycling`; if Wi-Fi returns while its dial is in flight, the Wi-Fi `change` is dropped by `recycling ??=`, the swap lands
on a session dialled on mobile, and measurement 3's refutation ("the new session's first server row carries the mobile address")
would read the implementation, not the idea.

*The smallest fix (made):* the same gate; one change to `networkChanged()` covers both options. A recycle now starts only on a new
network type.

*Left, argued:* (a) the swap re-asks any ask still in flight on the old session (`recycle()` retires it once the new one opens, then
`reaskOwed()`), so an ask caught at the swap is sent whole again; draining first would change `recycle()`, which the byte budget
shares, so not this option alone. At reading pace one ask is in flight for a fraction of `P`; the rows show it (an `askedAt` before
the swap, its frame after). (b) A byte-budget recycle could swallow the change the same way; the cell sets no `recycle=`, so it cannot
happen there. (c) Whether Chrome's `change` to `wifi` comes after Android makes Wi-Fi the default (so the dial uses it) is theory, not
read; a dial between `t_on` and `t_default` is §7's "fired early", and no page query can move it.

## `follow=failure`: dial with the pair in hand; read the transport file only when a dial fails

*Its idea:* the reader should not pay the transport file's fetch (`T`, theory `2R` to `3R` on a fresh connection, §2) on a re-dial
that works; a restarted server is found after the first refusal (§6 item 2's decision).

*Is it at its best?* No. The read was awaited inside the failed dial's `catch`, before the error reached `resume()`'s sleep:
```js
if (cfg.transportFileOnFailure && cfg.transportFile) await followTransportFile();
throw e;
```
so each failed dial cost `T` (up to `dialMs`, 5 s, when the fetch hangs on the dead path) **plus** the 1 s sleep. In the cell the server
never changes, so every failed dial is the network's; a failed dial at the switch is what measurement 1's refutation looks for, and
each one shrinks the decision's contrast `A − F` by `T`, which can carry `F` under the one-`R` threshold and write its loss for a wait
its idea does not have.

*The smallest fix (made):* start the read and do not wait on it: it runs during the sleep, and the next dial takes whatever pair is in
hand. *Left, argued:* a read slower than the 1 s sleep leaves the next dial on the old pair; for a restarted server that is one more
failed dial and a second read, inside the five tries. The option still reads after any failure, not only a refusal: a browser's
`WebTransportError` does not tell the two apart (theory, not read), and with the read off the re-dial's path it costs no wait.

## How it was checked

Three tests in `client/transport/downloader.test.mjs` on the fake transport (node 22): a change that keeps its type, a change to
`none` and an `online` with it dial nothing, the change to a new type dials once and its `online` nothing more; `recycle` keeps the
same gate; a read that never settles does not hold the next re-dial. Four mutants, each killed: every event acts; `none` counted as a
network; the gate on `redial` only; the read awaited. The existing change and transport-file tests pass unchanged, as do the 30 node
tests the gate runs from `client/` and `lab/` and the comment budget. **Not run:** the gate's first step (`transport_wasm_bg.wasm` is
absent here and building it fetches tools: `gate.log`), any CI (no gate on this base), anything on a phone. The fixture limits: a
fake transport and an `EventTarget` network, so the tests show order and counts, never a time.

## For the owner, in plain words

Before the phone measures whether reacting to a network change helps, someone who did not write those three reactions read each one
to make sure it would not lose for a silly reason. Each had one. The two "react to the change" options also reacted to Chrome's routine
"your connection got a bit faster or slower" notices, which would have torn down a good connection mid-reading, or, for the gentle swap,
left the reader stuck on mobile data after Wi-Fi came back; and the quick re-dial could fire while there was no network at all and
then sit out a one-second pause. They now react only when the phone actually moves to a different network. The "read the server's
address only when a dial fails" option read it before retrying instead of during the pause it already takes, so it paid for the read
it was meant to avoid. All three are fixed in PR 602, with tests that fail when the fixes are undone. Nothing was measured on a phone.
The phone session should use a build that includes PR 602, after its review.
