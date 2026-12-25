# APP-ORIGIN-LISTED-FIX-REVIEW: findings (2026-12-25)

Reviewed: `claude/app-features-by-route` f49d66796 and 2b057e507 (PR 838) against 857e5ee20, the commit
`docs/queue/APP-ORIGIN-LISTED-REVIEW/findings.md` reviewed, and `server/src/transport/origin.rs` at 2b057e507. Blind: this
session wrote none of the work. The other commits between them (5e8e1f534 to 87f72df21: old WebView images, the features
probe's paint steps) are other rows' and not reviewed here.

## B1: closed

* `docs/WIRE.md`'s app row's default cell reads "403 unless its host is the dialled one (then the row above:
  `capacitor://localhost` dialling `localhost`)", and the paragraph reads "usually on no host it dials", as the fix brief
  worded them. Against `origin.rs`: `Origins::SameHost` splits at `://`, drops the scheme and compares hosts ignoring
  case, so the corrected cell is what the code does.
* The test, *measured* in this container: `cargo test --lib origin` 4 passed. Mutants redone: (M1) same-host requires a
  scheme starting `http`: fails on `Some("capacitor://localhost") dialling localhost:4433`; (M2) host `app` admitted:
  fails on `Some("probe://app") dialling probe-host.test:4433`. M1 against the parent's test (857e5ee20) passes, so the
  new case is what pins the scheme-blind rule. The code itself is unchanged (only `mod tests` moved).

## m1: closed

* `https://localhost` named in the row; `server.androidScheme` "Configure the local scheme on Android." default `https`,
  re-read on capacitorjs.com/docs/config 2026-12-25, verbatim; `server.iosScheme` and `server.hostname` quotes still hold.

## Nothing else changed

* f49d66796 touches `docs/WIRE.md` (the row and the paragraph, nothing else in the file) and `origin.rs`'s test only;
  2b057e507 one line of `docs/lines/app.md`. `deploy/README.md` unchanged, rightly: the deployment's page never dials
  `localhost`.
* Comment budget ok. Merged in scratch trees onto `claude/app-options` (the PR's base) and `claude/release-v0`: no
  conflict, `docs/lines/app.md` 5 709 bytes of 12 288. Whole gate not run (this container lacks `wasm-pack`, as the fix
  row found; not installed, per the procedure); CI did not run for this review.

## Minor (wording only, for the gathering row; no fix row)

* n1. The paragraph's "usually on no host it dials, it is refused by default" still reads the refusal as unconditional;
  "…, so it is usually refused by default" would match the row. The brief prescribed the wording as written.
* n2. `https://localhost` sits in a row titled "its own scheme or reserved host" though it is neither; the row's
  exception covers it, so nothing is false.
* n3. The paragraph's reflow leaves one short line ("2026-12-25); and androidx's ... \"An").

Ready to merge: `claude/app-features-by-route`, 2b057e507 (into `claude/app-options`, by the merge rule's reviewing row;
this row is "not merged").
