| file | code lines | touches the page | host globals | imports that touch the page | verdict |
| --- | ---: | --- | --- | --- | --- |
| `client/decode/av1-dav1d.js` | 38 | — | — | `decode/wasm-glue.js` | unchanged itself; an import touches the page |
| `client/decode/av1-frame.js` | 50 | — | — | — | unchanged |
| `client/decode/av1-payload.js` | 139 | — | — | — | unchanged |
| `client/decode/av1-probe.js` | 4 | — | — | — | unchanged |
| `client/decode/av1-webcodecs.js` | 143 | VideoDecoder | timers | — | touches the page |
| `client/decode/av1.js` | 50 | VideoDecoder, fetch | dynamic import | — | touches the page |
| `client/decode/decoder.js` | 79 | — | dynamic import, performance | `decode/wasm-glue.js`, `decode/xxh3.js` | unchanged itself; an import touches the page |
| `client/decode/depth-cut.js` | 2 | — | — | — | unchanged |
| `client/decode/frame-buffer.js` | 4 | — | shared memory | — | unchanged, over host globals |
| `client/decode/htj2k.js` | 63 | — | — | `decode/wasm-glue.js` | unchanged itself; an import touches the page |
| `client/decode/wasm-glue.js` | 34 | crypto, fetch | TextDecoder, import.meta | — | touches the page |
| `client/decode/xxh3.js` | 25 | WebAssembly | — | `decode/wasm-glue.js` | touches the page |
| `client/paint/paint-worker.js` | 235 | canvas, events | performance | — | touches the page |
| `client/paint/painter-worker.js` | 17 | Worker | dynamic import | `paint/paint-worker.js` | touches the page; in `lab/painter/` since `1fd30a51b` |
| `client/paint/painter.js` | 55 | Worker, canvas | import.meta | — | touches the page; in `lab/painter/` since `1fd30a51b` |
| `client/paint/reference.js` | 58 | — | — | — | unchanged |
| `client/paint/voi.js` | 56 | — | — | — | unchanged |
| `client/telemetry/attribution.ts` | 84 | — | — | — | unchanged |
| `client/telemetry/clock.ts` | 25 | — | performance | — | unchanged, over host globals |
| `client/telemetry/install.ts` | 54 | WebTransport | — | `telemetry/proxy.ts`, `telemetry/tap.ts` | touches the page |
| `client/telemetry/parse.ts` | 65 | — | TextDecoder | — | unchanged, over host globals |
| `client/telemetry/percentiles.ts` | 44 | — | — | — | unchanged |
| `client/telemetry/proxy.ts` | 198 | WebTransport, streams | — | `telemetry/tap.ts` | touches the page |
| `client/telemetry/report.ts` | 180 | — | — | — | unchanged |
| `client/telemetry/rows.ts` | 187 | — | — | — | unchanged |
| `client/telemetry/session-telemetry.ts` | 40 | — | import.meta | `telemetry/install.ts`, `telemetry/proxy.ts`, `telemetry/tap.ts`, `transport/ts/frame-session.ts`, `transport/ts/session.ts` | unchanged itself; an import touches the page |
| `client/telemetry/tap.ts` | 245 | crossOriginIsolated | performance | — | touches the page |
| `client/telemetry/types.ts` | 156 | — | — | — | unchanged |
| `client/telemetry/wrap-session.ts` | 64 | — | — | `telemetry/tap.ts` | unchanged itself; an import touches the page |
| `client/transport/cache.js` | 91 | navigator | TextDecoder | `decode/wasm-glue.js`, `decode/xxh3.js` | touches the page |
| `client/transport/consumer.js` | 214 | WebSocket, WebTransport, document, events | structuredClone, timers | — | touches the page |
| `client/transport/downloader.js` | 868 | Worker, events, fetch, navigator, storage | MessageChannel, dynamic import, import.meta, performance, timers | `decode/wasm-glue.js`, `decode/xxh3.js`, `transport/cache.js` | touches the page |
| `client/transport/ts/frame-session.ts` | 349 | streams | performance, timers | — | touches the page |
| `client/transport/ts/session.ts` | 95 | WebTransport, streams | — | `transport/ts/frame-session.ts` | touches the page |
| `client/transport/ts/wire.ts` | 26 | — | TextDecoder | — | unchanged, over host globals |
| `client/transport/ts/ws-session.ts` | 56 | WebSocket, streams | — | `transport/ts/frame-session.ts` | touches the page |
| `client/transport/wasm/session-adapter.js` | 9 | — | — | — | unchanged |
| `client/view/clock.js` | 37 | — | performance, timers | — | unchanged, over host globals |
| `client/view/controller.js` | 425 | — | dynamic import, timers | `decode/wasm-glue.js` | unchanged itself; an import touches the page |
| `client/view/presets.js` | 29 | storage | — | — | touches the page |
| `client/view/store.js` | 95 | — | — | — | unchanged |
| `client/view/view-worker.js` | 122 | — | dynamic import, timers | `decode/wasm-glue.js`, `paint/paint-worker.js`, `transport/consumer.js` | unchanged itself; an import touches the page |
| `client/view/view.js` | 152 | Worker, canvas | MessageChannel, import.meta, timers | `transport/consumer.js` | touches the page |
| `client/viewer/dial-link.js` | 50 | — | TextDecoder | — | unchanged, over host globals |
| `client/viewer/fullscreen.js` | 16 | document, events | — | — | touches the page |
| `client/viewer/head.js` | 49 | WebTransport, document, fetch, location | dynamic import | — | touches the page |
| `client/viewer/list.js` | 112 | document, fetch, location, storage | — | `view/presets.js`, `viewer/screen.js` | touches the page |
| `client/viewer/pair.js` | 45 | — | — | — | unchanged |
| `client/viewer/screen.js` | 59 | events | timers | — | touches the page |
| `client/viewer/slider.js` | 9 | — | — | — | unchanged |
| `client/viewer/strip.js` | 88 | canvas, document | requestAnimationFrame, timers | — | touches the page |
| `client/viewer/telemetry.js` | 122 | document, navigator, storage | timers | — | touches the page |
| `client/viewer/touch.js` | 81 | events, navigator | requestAnimationFrame | — | touches the page |
| `client/viewer/viewer.js` | 429 | crypto, document, events, fetch, location | dynamic import, timers | — | touches the page |

* unchanged itself; an import touches the page: 831 code lines
* unchanged: 1118 code lines
* touches the page: 3866 code lines
* unchanged, over host globals: 207 code lines
