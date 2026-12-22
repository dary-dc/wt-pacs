# Review of the emulated switch run's fix (`claude/native-switch-emulated` 176e71c2c, draft PR 613)

Blind review, 2026-12-22, by a session that wrote neither the run, its fix nor the first review. Read against the
brief (B1, M1, m1–m5 of `docs/queue/NATIVE-SWITCH-EMULATED-REVIEW/findings.md` closed as asked; the new test rerun
and mutated; the Wi-Fi-appears rows recounted from the raw rows; nothing else changed) and the queue's §Reviews.

## What was checked, and held

* **B1 closed.** `lab/switch-client/src/run.rs` at the tip: on a change whose old address is still the host's
  (`still_assigned`, a bind to it), D1 dials from a second endpoint on the new socket, keeps on the old connection what
  it owes when the dial returns (pace: asks not whole; fill: frames begun), asks the rest on the new one, and closes
  the old once its kept frames are whole (or asks them again if it closes first). The Wi-Fi-lost branch is the old code
  but for the `ask_again` refactor (the same list, the same asks): read in the diff; `emulated.py` flushes `wifi`'s
  address before the default moves, so `still_assigned` is false there and those cells stand without a rerun.
* **The new test, rerun.** 17/17 switch-client tests pass at the tip (this container, `cargo test`); the new test
  passes 6 of 6 runs.
* **Mutants of the reviewer's own**, the new test failing on each (one at a time, the file restored after):
  break-before-make (`old_stays` forced false, the 45d4b9475 behaviour); nothing kept for the pace; the old closed at
  once; the old never closed on payment; the fill keeping every owed frame, begun or not; the kept frames asked again on
  the new connection. 6/6 killed.
* **The Wi-Fi-appears rows recounted** by a script of the reviewer's own from `rows.tsv` in each `runs.tar.gz` of
  `runner-cells-appears-2/` (run 50964160084, at `3cf8ed38b`, the commit the page names): 320 runs, 320 `done`. D1:
  a `dial conn=1` and one `keep` row in 80/80; `closed conn=0` after the new handshake and after every kept frame's
  `last_byte` in 80/80, 41–148 ms after the dial; no kept frame asked on `conn=1` (0/80); pace kept frame 8 in 4/40
  and nothing in 36; fill kept a frame in 40/40, already whole when the keep list was read in 38/40; `twice=` > 0 in
  40/40 fills, median 87,867 bytes. E-os moved 80/80; E-err moved 40/40 on the pace and 0/40 on the fill; C0 one
  connection 80/80. `server_migrations` 0 for D1 (80 runs), `bound_early` 0 of 240 bound runs. Every page count
  matches.
* **The reader reproduces.** `emulated_rows.py` at the tip, run on the committed rows, captures, server logs and
  `cpu.tsv`: `runs.tsv` identical line for line, `summary.tsv` identical. The waits the page quotes (pace 39/40/39/35 of
  40 inside, 153/160; fill D1 40/40, C0/E-os/E-err 4/2/2; D1 fill median 17 and 25 ms) are those lines.
* **M1 closed**: the verdict scopes C0's death to a client with no keep-alive, applies *NM* §5.1 I1's consequence to
  the fill, removes C0's fill rounds from the phone run, keeps C0 at the pace, labels the keep-alive claim *theory*.
* **m1–m5 closed in place**, each marked *corrected*/*added* with its *was*: 40/40; C0's appears-fill 6/40 inside; 39
  below and 1 above; the 30 s idle timeout (30.25–30.32 s) and the two survivors' timing measured, the cause labelled
  theory; the first run's captures' run and expiry named beside the 0/720, the rerun's captures committed.
* **Nothing else changed**: the diff touches only the page, `docs/lines/native.md`, the switch client (run.rs,
  path.rs, a doc line in main.rs), the reader (the kept-frame band) and the run's own workflow (matrix cut to the four
  cells, interventions off, each with a one-line reason). Comment budget ok; `check_links.py` 4 unresolved, the same
  as at 45d4b9475.
* **Plain prose** says the fix, the rerun and that the phone run waits for this review and the harness's copy.

## Blocker

None.

## Minor (none blocks)

* **m1.** The page's "a frame received twice (a median 87 KB per run)": a whole frame arrived twice (`again`) in 23
  of 40 fills; in the other 17 the duplicate was part of a frame. "Bytes received twice, a median 87.9 KB" is exact.
* **m2.** `lab/switch-client/README.md` still says both acting modes run "one endpoint"; D1 now opens a second
  endpoint while the old address stays. One clause.
* **m3.** The workflow at the tip reruns only the four Wi-Fi-appears cells (`if: false` on the interventions, the
  matrix cut): reproducing the first run takes `b76b09bcc`'s file. The comments say so; the page could name the commit.
* **m4.** The reader's fill band for a kept frame starts at 0 (`kept_on_old`), so D1's 40/40 fill "inside" checks only
  that nothing extra is paid; the page says so ("a wide band"). Noted, not a defect.

## Not run here

`scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (no built WASM client:
`client/transport/wasm/pkg/transport_wasm_bg.wasm`; log beside this file); the change touches no product code. No CI
check run exists on 176e71c2c (the branch is not `claude/release-*`).

Ready to merge: `claude/native-switch-emulated`, `176e71c2c`.
