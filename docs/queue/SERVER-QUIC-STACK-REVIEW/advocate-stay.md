# Advocate: STAY on quinn — review of `docs/transport/server-quic-stack.md` at `72f87eb50`

Read 2026-12-26 by an advocate session that wrote none of the page. Crate paths are the extracted crates.io tarballs.
"p.NN" is the page's line.

## Findings

1. **major, p.116 and p.138 (D's port cost undercounted).** The page says "three quinn-proto patches re-ported". The
   fourth, `quinn-0.11.11-mtu-gso`, also has to be re-ported. noq keeps the constants it changes:
   `noq-1.7.0/src/connection.rs:2050` "`const MAX_TRANSMIT_DATAGRAMS: usize = 20;`", `:2057`
   "`const MAX_TRANSMIT_SEGMENTS: NonZeroUsize = NonZeroUsize::new(10)`" (**source**). So D re-ports four stack patches
   and the wtransport one, which is all five, onto a different layout (**derived**).
2. **major, p.146 (contradicts itself).** "A quinn advisory left unfixed past a release … : D, which inherits quinn's
   code." A fork that inherits the code also inherits the bug. noq's reassembly guard is quinn's line for line:
   `noq-proto-1.7.0/src/connection/assembler.rs:243–249` against `quinn-proto-0.11.19/src/connection/assembler.rs:215–221`
   (**source**). The remedy for an unfixed advisory is a carried patch on quinn, which `scripts/patch_crate.sh` already
   does. It is not a move (**derived**). Replace the trigger with "quinn unmaintained, meaning no release and no reviewed
   fix for months".
3. **major, p.116 (D's record overstated, and its scale missing).** "RustSec lists none" is true but proves little,
   because noq's code is quinn's (item 2): it shows nobody filed, not that noq has fewer bugs. The page gives no scale.
   crates.io API, read 2026-12-26 (**source**):

   | crate | reverse dependencies | downloads in the last 90 days |
   | --- | --- | --- |
   | quinn | 803 | 205 M |
   | quinn-proto | 159 | 208 M |
   | noq | 31 | 4.1 M |
   | noq-proto | 21 | 4.0 M |

   noq 0.0.1 is dated 2026-02-24 and 1.0.0 2026-06-15. "Running in production in iroh" means one deployer, about 10
   months old.
4. **major, p.24–25, p.102, p.114 (the trait gap overstated).** "its `Controller` trait passes no per-packet send or
   loss record". In fact quinn calls `on_ack(now, info.time_sent, info.size, app_limited, &rtt)` once per acknowledged
   packet (`quinn-proto-0.11.19/src/connection/mod.rs:1618–1624`, **source**). What is missing is a per-packet loss
   record (losses arrive batched, as `lost_bytes` with the largest lost send time: `:1807–1812`) and the packet number
   on an ack. This repository already runs BBRv3's round-based loss bound over this trait (`inflight_hi`, the 2 %
   rounds, the 1/2/4 regrowth: `server/src/transport/loss_bound.rs:1–3`). It measured that bound taking slow far jumps
   from 5 of 8 to 0 of 8 (`docs/client/evidence/far-jump-two-modes.md:114`, **measured**: relay at 20 Mbit/s, 40 ms,
   170-packet tail drop, no random loss, no radio). p.115 should say the per-packet patch was **not estimated**, not
   "a larger patch".
5. **minor, p.92 and p.114 ("denied" overstates the pacer gap).** quinn's pacer refills at
   "`window as f64 * 1.25 * elapsed_rtts`" (`quinn-proto-0.11.19/src/connection/pacing.rs:91–92`). The window is the
   controller's own `window()`, and the controller sees srtt through `on_ack`'s `&RttEstimator` (`congestion.rs:27–34`).
   So a controller does set its pacing rate, but only through its window. The accurate word is "coupled to the window",
   not "denied" (**derived**).
6. **minor, p.37 and p.64 (wrong pin).** The server runs quinn **0.11.11**, not 0.11.12: `Cargo.lock:2335`
   "`version = "0.11.11"`" and `scripts/patch_crate.sh:20` "`quinn) VERSION=0.11.11`" (the same at `f238db911`). No
   2026 advisory names the quinn crate (RustSec lists only RUSTSEC-2021-0035), so "every advisory fixed at our pin"
   still holds. But quinn 0.11.12 keeps the same constants (`quinn-0.11.12/src/connection.rs:1334,1341`), so A's
   upgrade means rebasing the GSO patch. The page should name that.
7. **minor, p.23 and p.64 (counting).** The six 2026 releases run from 0.11.14 (03-09) to 0.11.19, not from 0.11.15
   (0.11.15 to 0.11.19 is five). 0.1.0 was released 2018-10-02, so quinn-proto is in its **ninth** year, not its eighth.
8. **minor, p.66–70 (quinn's record understated).** -0524 is client-only ("A client kept the token from a Retry
   packet", RustSec), so nine advisories apply to a server. Each fix shipped on the day it was reported (RustSec
   "Reported"/"Patched" against crates.io dates, **source**):

   | advisory | reported | patched version | its release |
   | --- | --- | --- | --- |
   | -0037 | 03-09 | 0.11.14 | 03-09 |
   | -0185 | 06-22 | 0.11.15 | 06-22 |
   | -0338, -0343 | 09-14 | 0.11.18 | 09-14 |
   | -0523, -0524 | 09-30 | 0.11.19 | 09-30 |

   That is a disclosure process, not just "a steady rate of fixed DoS advisories" (p.132).
9. **minor, p.93 and p.145 (upstream moving, not read).** quinn `main` (raw GitHub, read 2026-12-26, commit not pinned,
   **source**) adds `fn on_spurious_congestion_event` to the trait (`congestion.rs:67`). p.93 lists that event as
   noq-only. `main` also caps the pacer by `rate_limited_window(…, self.max_bytes_per_second)`
   (`pacing.rs:~75`). It still does not read `pacing_rate`. The trigger at p.145 is therefore live, and the page should
   say what `main` holds.
10. **minor, p.82 (overstated in stay's favour, so correct it).** The page says "none of 80 far-jump sessions
   overflowed … under `bbr` 56 did". The evidence row reads "sessions overflowing 1 000+ datagrams, of 40 | 29 | 27 |
   **0** (most 797)" (`far-jump-two-modes.md:117`). The correct statement: under `cubic-restart`, none of **40** lost
   1 000+ datagrams (the worst lost 797); under `bbr`, 56 of 80 did. The fixture is the lossless relay of item 4, not
   a wireless link.

## The case for staying

* **The measured winner needs nothing quinn lacks.** On the fixtures in item 4, the arm with no overflow and no slow
  jump is `cubic-restart`, a window controller over quinn's public trait (p.98: such a controller "lose[s] nothing").
  The pacer gap binds only if T1 chooses a rate-paced BBR, and T1 has not chosen one (**measured** and **derived**).
* **Moving does not cure the stated worry.** noq's BBRv3 says "Experimental! Use at your own risk."
  (`noq-proto-1.7.0/src/congestion/bbr3/mod.rs:271`). It is 7 000 lines in one file with 23 tests. Moving swaps one
  experimental controller for another.
* **Maturity, by the numbers.** quinn has about 50 times noq's use (item 3), eight years of releases, and fixes shipped
  on the day each advisory was reported (item 8). The one part the page calls immature is wtransport, and the same
  moq-dev team that ships web-transport-noq also ships web-transport-quinn against our exact pin:
  `web-transport-quinn-0.15.0/Cargo.toml:130–131` `[dependencies.quinn-proto] version = "0.11.19"` (**source**). The
  page's fallback (p.147) needs no change of stack.
* **D carries a silent hazard the page omits.** quinn's `pacing_rate` is "bits/s" (`congestion.rs:95`), and quinn's BBR
  reports `Some(self.pacing_rate * 8)` (`bbr/mod.rs:498`). `loss_bound.rs:141–142` forwards that value unchanged.
  noq's pacer reads `pacing_rate` as "bytes/sec" and lets it override the window (`noq-proto/src/connection/pacing.rs:89–111`).
  A controller ported as-is would therefore be paced 8 times too fast (**derived**; not built).
* **C is cheap and reversible.** noq's own form is one branch, `if let Some(pacing_rate) = … { return
  self.delay_at_rate(…) }` (`pacing.rs:109–111`), plus `delay_at_rate`, which is 51 lines with its rate cap. Applied to
  quinn's `Pacer::delay` and its single call site (`mod.rs:627–633`), that is tens of lines (**derived**). It lands
  through the patch mechanism already gated, and it is backed out with a flag.
* **The verdict I would sign:** stay on quinn (A or B now; C only if T1 chooses a rate-paced BBR). Revisit noq only
  if quinn stops releasing, or if a measured BBRv3 needs per-packet loss events the trait cannot reach. Fix items 1–4
  so the page does not hand D credit it has not earned.
