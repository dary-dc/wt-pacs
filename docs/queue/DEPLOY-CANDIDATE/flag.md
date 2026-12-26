# The controller is a flag, on the built image (DEPLOY-CANDIDATE, 2026-12-26)

Image: `ghcr.io/dary-dc/wt-pacs-server:6bbd26c74c838ea550cbfb5ba4d892baf0639e55-amd64`, image.yml run 51992614095,
pulled anonymously (`extract1.sh`; the arm64 tag answers 200 too; the joined tag 404: no manifest, its job skipped
after server-tests-arm64 failed). No docker daemon in the container: the image's own `series-server` run under the
image's own loader and libraries (`run.sh`), with the args `server-start.sh` passes on ("$@", its lines 38 and 47).

| args after the image (deploy/BY-HAND.md `start()`: `--bind "$ADDR" --websocket`) | banner |
| --- | --- |
| `--bind 127.0.0.1 --websocket` | `transport=congestion=cubic-restart` |
| `--bind 127.0.0.1 --websocket --congestion bbr` | `transport=congestion=bbr` |
| `--bind 127.0.0.1 --websocket --congestion cubic-restart` | `transport=congestion=cubic-restart` |

Under `--congestion bbr` the image's `series-probe` completed a QUIC handshake to it (exit 0). A host started by
`deploy/BY-HAND.md` passes it by appending `--congestion bbr` after `--websocket` in `start()`; `server-start.sh`
hands every argument to `series-server` unchanged. That `bbr` starts at 240 000 B is the unit test
`the_initial_window_is_each_controller_s_unless_the_flag_sets_it`, not read from this image. Limits: one cloud
container, amd64 only, loopback, no browser.
