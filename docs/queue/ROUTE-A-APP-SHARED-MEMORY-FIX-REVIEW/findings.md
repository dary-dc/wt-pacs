# ROUTE-A-APP-SHARED-MEMORY-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/route-a-app-shared-memory` at `a11f87362` (draft PR 1076,
the fix of `docs/queue/ROUTE-A-APP-SHARED-MEMORY-REVIEW/findings.md` B1 to B3, M1, m1 to m5), against the brief and
§Reviews of `docs/queue-measure-2026-12-22.md`.

## The review's rerun, registered before it runs (2026-12-27 22:25 UTC)

Workflow `.github/workflows/app-links-whole-app-fix-review.yml` on `claude/route-a-app-shared-memory-fix-review`
(the fix's tip plus that file only): the fix run's emulator, image and snapshot WebView steps unchanged, then

1. **With the check** (the fix's `Carrier.kt`): `journal:rubbish port:rubbish journal:probe-session port:probe-session`.
2. **Without the check** (`Carrier.kt`'s `onMessage` as at `bdd11dd8e`, `val text = message?.data ?: return`; the
   APK rebuilt, all else the same): `port:probe-session journal:probe-session`.
3. **Interleaved**: the two APKs installed in turn, with, without, with, without, each `journal:probe-session
   port:probe-session`.

**Predicted** (*theory*, from `WebMessageCompat.getData()`'s `checkType(TYPE_STRING)`, quoted in the earlier findings):
with the check, every probe-session visit alive, 12 `port:` notes, the fill 56 of 56 exact; without it, every
probe-session visit dies, `IllegalStateException: Wrong data accessor type detected` from `Carrier$1.onMessage` in its
crash buffer. Rubbish: 12 `port:` notes in each arm, the app alive. **Refuted** by any unchecked visit alive (then the
probe does not reach a session's carrier, and the fix's "alive with it" shows nothing), or any checked visit dead.
