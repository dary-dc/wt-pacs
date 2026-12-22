# IDLE-DECODERS-FIX-REVIEW: findings

Blind review (wrote none of the work) of `claude/idle-decoders` at `cf833b696` (draft PR 646), 2026-12-22, by §Reviews
of `docs/queue-measure-2026-12-22.md`. Verdict: **not ready to merge**; one blocker (B1), two minor (m1, m2), one note (n1).
Fix rows IDLE-DECODERS-FIX-2 and its review appended.

## The measurement: holds

* **Page before the run** (checked, git): the page with its predictions, noise rule and protocol at `116739af4`
  (17:26:07 UTC); first row `dbts_a1/idle/r0` at 17:27:04. `lab/idle-decoders/{session.mjs,run.sh,probe.js,summary.py}`
  unchanged from `116739af4` to `cf833b696`; the page's diff after it touches only wording of its sources and adds §Results.
* **Rows against the page** (recomputed here without `summary.py`): 24 rows, 6 rounds × 4 cells, the labels in exactly the
  order `random.Random(20261222).shuffle` gives `run.sh`'s cells; no miss, no error; `idleMs` 8000, `opts` `{}` / `{"idleDecoderMs":5000}`.
* **Numbers** (derived from the rows): alive/MB after the fill 3/38.7 and 0/0 (`dbts_a1`), 3/95.2 and 0/0 (`dbts_b1`);
  jumps 10.2 (7.6–13.6) / 9.8 (8.1–10.3) and 313.8 (102.0–358.6) / 378.9 (184.8–427.0) ms; paired differences on `dbts_b1`
  +251, +96, +100, +5, +83, −119 ms, median +89.2, `idle` slower in 5 of 6, half `today`'s range 128.3 ms. All as the page.
* **Arms**: `today` is the default; `idle` restarts the pool as the start would. Neither handicapped by the harness (the
  probe is in every target of both arms). P3 "refuted as registered" is reported honestly.

## B1 (blocker): a group's next frame on the wire past T fails once the pool has ended

`idle()` counts frames queued, decoding or unacknowledged, not frames on the wire or reading. On a series with groups
(`groupLength` > 1, the AV1 views' G 8), a decoder owed the next frame of its group (`holdsAGroup`) is ended if that frame
spends more than T on the wire; when it arrives, `orphaned()` finds neither its predecessor's record (acknowledged) nor a
decoder whose `next` is it, and the frame **fails** ("frame 0 of its group did not decode"). Today the live decoder takes it.

Measured (`group-probe.mjs` here, copied into `client/transport/` at `cf833b696` and run with node: the unit suite's stand-ins, `decoders: 1`, `groupLength: 4`, want 0–7, frame 0 decoded
and acknowledged, 60 ms with frame 1 on the wire, `idleDecoderMs: 20`):

```
{} decoders made 1 terminated 0 decoding [ 1 ] failed []
{"idleDecoderMs":20} decoders made 2 terminated 1 decoding [] failed [ [ 1, 'frame 0 of its group did not decode' ] ]
```

With `&& !holdsAGroup(d)` added to `idle()`'s `decoders.every(...)` (tried here, not pushed) the second line becomes
`decoders made 1 terminated 0 decoding [ 1 ] failed []` and the suite stays green. It changes nothing on a series of
`groupLength` 1, so the page's rows (exact HTJ2K) stand without a rerun. Why a blocker: the page proposes T = 5 s as the
default for every downloader, and a 5 s stall mid-group is a slow link's ordinary case; the page's scope already names
"the AV1 view's G 8 groups" as not run. Theory: also reachable through `order` (a wanted continuation not yet sent).

## m1: no test holds a frame dispatched during the countdown

`dispatch`'s `clearTimeout(idleTimer)` and the timer's `if (!idle()) return` guard the same case; each removed alone, and
**both removed together**, the suite stays green (mutants redone here). Without both, a frame dispatched during T has its
decoder terminated mid-decode. Wants a test (a frame queued inside T keeps the pool and is decoded); then one guard is
enough (the simpler form: keep the timer's recheck, drop the `clearTimeout` in `dispatch`, or the reverse).

## m2: `startPool`'s `startOnNeed` branch untested

`count = cfg.decoders` in place of the `startOnNeed` clause survives. One check in the restart test with `startOnNeed: true`
(one decoder restarted, not `decoders`) or the clause dropped if the two settings are not meant to combine.

## n1 (note, theory): the noise rule

The bar (half `today`'s range, 128.3 ms) is set by one round (`today` 102.0 ms, the round where `idle` was −119); 5 of 6
pairs slower has a one-sided sign-test p of 7/64 ≈ 0.11 (derived). As registered, P3 is refuted and the verdict follows
§The decision; the owner should read "+89 ms" as likely real and unresolved, which the page's phone check already carries.

## Rerun here

`node client/transport/downloader.test.mjs` green at `cf833b696`; the page's five mutants killed (pool not marked ended,
an unacknowledged frame ignored, `decodersAtStart` ignored, no restart, no terminate), plus "ack does not re-arm" killed;
survivors as m1, m2. Nothing outside the brief changed (`consumer.js` `LAB_KEYS`, `downloader.js`, its test, the page, the
lab harness, one line each in `docs/ARCHITECTURE.md` and `docs/client/design.md`, the client line doc); comment budget ok.
Gate: not run here (the fix row runs it); CI on PR 646 is the check.
