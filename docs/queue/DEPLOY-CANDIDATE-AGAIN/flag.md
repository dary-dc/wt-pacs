# The candidate's images and the controller flag (DEPLOY-CANDIDATE-AGAIN, 2026-12-26)

Commit: `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9`, `claude/release-next`'s tip and draft PR 1021's head (into `claude/release-v0`, an
ancestor; holds `f85ee6319` and `50aacdd88`).

CI on it (read 19:57 UTC): gate (product), gate (lab), gate (native), deploy, parts, gate-passed: success. `image.yml` run 51999453563
(dispatched on this branch at this tip by PEER-ACK-TEST-UNDER-DEFAULT-REVIEW; not dispatched again here, since a second run would rebuild the
same tags): server-tests-arm64, image amd64, image arm64, manifest: success.

Pulled anonymously from ghcr.io (a pull token with no credential), 19:58 UTC:

| tag | answer | digest |
| --- | --- | --- |
| `1a5f5232…` | 200, manifest list | amd64 `sha256:a41b908c…6346`, arm64 `sha256:4042b998…df1f` |
| `1a5f5232…-amd64` | 200, image manifest | `sha256:a41b908cb202456bcfd7cdd9e63c9addb00d880ae3741a3c4b8f1b5488436346` |
| `1a5f5232…-arm64` | 200, image manifest | `sha256:4042b998e2fecc0b098a59badf73bd2a2a728441be4a89af74168db9c3e6df1f` |

The list's two entries are the platform tags' own digests (sha256 of each body fetched). The amd64 image's layers were extracted
(`docs/queue/DEPLOY-CANDIDATE/extract1.sh`, 9 digests) and its `series-server` run under the image's own loader and libraries
(`docs/queue/DEPLOY-CANDIDATE/run.sh`; no docker daemon in this container), **measured**:

| args after the image (`deploy/BY-HAND.md` `start()`: `--bind "$ADDR" --websocket`, its line 74) | banner | `series-probe` |
| --- | --- | --- |
| `--bind 127.0.0.1 --websocket` | `transport=congestion=cubic-restart` | handshake, exit 0 |
| `--bind 127.0.0.1 --websocket --congestion bbr` | `transport=congestion=bbr` | handshake, exit 0 |
| `--bind 127.0.0.1 --websocket --congestion cubic-restart` | `transport=congestion=cubic-restart` | not run |

A `deploy/BY-HAND.md` host passes it by appending `--congestion bbr` after `--websocket` on line 74; unchanged from
`6bbd26c74` (the diff to this tip is the server test and `docs/native/evidence/computer-receive-cost.md` only).
Limits: one 4-core cloud container, amd64 only (arm64 pulled as a manifest, not run), loopback, no browser, no transfer timed.
