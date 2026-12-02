RELEASE-ASKS-FIRST (`docs/queue-2026-11-30.md` on `claude/work-ledger`): "Asks first" (#39) becomes the one behaviour and its setting goes.

## What changes

* **The server** sends every frame on a QUIC uni stream of its own; an ask's stream ranks above every fill stream, earlier asks above later ones, fill streams by fill order (`server/src/transport/link.rs`, `Media`). The shared stream, plain `per-frame`, `--stream-mode` and `StreamMode` are removed; so is the lab's `--ask-stream-priority` (asks on a second stream beside the shared one). The WebSocket path is unchanged. The shared stream's last commit: `5d0d454cc`.
* **Server tests** read one frame a stream (`Frames` in `server.rs`'s tests); order checks that a client cannot observe across streams became set checks, the ranks being `link.rs`'s tests. A stopped frame's stream no longer ends the session (the test says so now). New: `an_ask_finishes_ahead_of_the_fill_queued_before_it`; mutants "asks at the fill's rank" and "ranks swapped" both fail it (the old suite let the first survive).
* **Callers**: the native client's tests, the device kit's arms (the `asksfirst` arm dropped: it is the default now), and the lab scripts that passed `--stream-mode` to the server; `window-harness`'s `--stream-mode` (a label) says `per-frame`.
* **Docs**: `docs/adr/stream-shape.md` §Asks first (decision, pre-registration, results; superseded status; Consequences corrected in place), `WIRE.md` §Media streams, `ARCHITECTURE.md`, `glossary.md`, `defaults.md`, `server/README.md`, `devices.md`, `lines/release.md`; the lab-lever absence check no longer greps a flag that no longer exists.

## Timed, interleaved against the parent (measured)

`lab/asks-first/run.mjs` (WINDOW-V0-TIMED's rig with two servers in place of two pages): **P** the parent's server, **AA** the parent again, **A** this branch's; the same page, static host and fixtures, `?view=worker`; Williams-ordered, 9 rounds, 324 visits, 318 kept (6 `VOID` by the relay's guard). Pre-registered in the ADR before the counted rows. Rule: any measure worse than the noise tolerance (max of 30 ms, 5 %, |AA ÷ P − 1|) on any cell blocks.

| link | J1 jump (to the last frame during the fill) | J3 jump (to frame 20 during the fill) | F fill alone | first picture | X exact frame on request |
| --- | --- | --- | --- | --- | --- |
| CLEAN | ×0.98 tie | ×0.90 better | ×0.97 tie | tie | ×1.04 tie |
| LTE | 1 599 → 914 ms, **×0.57** | 2 374 → 1 169 ms, **×0.49** | ×1.03 tie | tie | ×1.01 tie |
| LOSS | 9 972 → 1 463 ms, **×0.15** | 12 419 → 3 213 ms, **×0.26** | ×0.97 tie | tie | ×0.94, a tie (P and AA spread 0.36–2.66) |

Nothing worse anywhere. Rows: `lab/asks-first/rows-1202.jsonl`, `summary-1202.txt`.

## Fixtures and limits

`dbts_b1-q8-g8` (23.2 MB) and its exact series `dbts_b1` (107.4 MB): one DBT volume, no ultrasound clip. One 4-vCPU cloud container, headless Chromium, software decode (decode-bound on CLEAN); the rig's userspace relay with its CLEAN, LTE and LOSS models assumed, not a radio. No phone, Firefox, Safari or real link; the WebSocket path not timed.

## Gate

GATE_LINE

## Review

RELEASE-ASKS-FIRST-REVIEW (appended to the queue): a session that wrote none of this; merged `--no-ff` into `claude/eval-release` by the week's rule if no blocker.

## For the owner

Until now the server put every frame of a session on one ordered stream, so when you jumped while the series was still downloading, your frame waited behind everything already handed to the network. Now each frame travels on its own stream and a frame you ask for is sent first. On the simulated mobile link a jump during the download came about twice as fast (1.6 s to 0.9 s, 2.4 s to 1.2 s); on the lossy link six times as fast (10 s to 1.5 s). Nothing else got slower: the first picture, the full download and the exact frame on request timed the same. The old one-stream mode and its switch are gone from the code, kept in history at `5d0d454cc`.
