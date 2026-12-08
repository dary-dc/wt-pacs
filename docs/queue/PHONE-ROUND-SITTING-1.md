State: running
started: 2026-12-08T14:18Z
heartbeat: 2026-12-08T14:51Z
outputs: rows in the local round folder ~/phone-round-2026-12/rows; copied per cell to claude/work-ledger:docs/phone-rows/raw/2026-12-08/
## Resume
Sitting 1 of Amendment 27: `docs/phone-rows/run-card-2026-12.md` at its reviewed state (as of `7e360d04c`, before PHONE-CARD-COMPLETE's in-place edits from `e1f0ceb86`, which sitting 1 does not follow), cells 1, 2 (G 1 only), 3, 4 and 6, in
the card's order and rests, after its "Before the day" block. Data only: no decision, no row's state changed here.

**Where it stands**: the day-before block done for sitting 1 (14:20–14:44); waiting for the phone on adb (none attached at 14:45, still none at 14:51): no timed cell has run.

## Setup (how this sitting differs from the card's text, and why)

* **Commits**: each cell runs at the commit the card names, not the branch's tip (both moved after the card's review):
  `claude/hardware-table` at `85e4ea1d8` (tip `10c6ac087`), `claude/cache-cold-read` at `f0a48b5ff` (tip `59da683ad`),
  `claude/us-element` at `bbcc5f7c5` (tip `fb73ee025`). Worktrees detached at those commits under `~/phone-round-2026-12`.
* **Tools in a container**: the laptop has no `node`, `npm`, `cmake`, `ninja`, `meson`, `nasm` or `ffmpeg`, and nothing is
  installed on it. Every command of the card runs in the local `wt-demo-series` image (Debian 12, Python 3.11, Node 22,
  cargo 1.97, ffmpeg) through `~/phone-round-2026-12/in.sh`: the round's folder mounted at its own path, the host's network
  (the host's adb server on 5037, the collectors' ports reached by `adb reverse`), the host's platform-tools `adb` 1.0.41
  copied in, `nice 19`, `ionice` idle, capped at 2 CPUs. The card's paths are unchanged.
* **Sitting 2's builds are not done** (the four `cargo build`s of the block): left until after the last timed cell, the
  laptop being shared and no build allowed during a timed cell.

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| before the day | 14:20 | 14:44 | (each cell's) | `~/phone-round-2026-12/`: coders 232 s, `dbts_b1` series 292 s, hardware units 259 s (at 2 CPUs); cells 4–5's clips fetched and their L and V forms made ahead (434 s, `hwclip.py forms` skips them in the cell); cell 6's clips made ahead | — | — | no |
