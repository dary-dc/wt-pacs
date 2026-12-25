"""Prints MDN's browser-compat-data for the features the page needs, per phone engine: python3 -I bcd.py data.json > bcd.txt"""
import json
import sys

ENGINES = ["chrome_android", "webview_android", "safari_ios", "webview_ios"]
FEATURES = """api.Worker.Worker.ecmascript_modules api.OffscreenCanvas api.HTMLCanvasElement.transferControlToOffscreen
api.OffscreenCanvas.getContext.webgl2_context api.WebGL2RenderingContext webassembly.fixed-width-SIMD
webassembly.threads-and-atomics javascript.builtins.SharedArrayBuffer javascript.builtins.Atomics.wait api.crossOriginIsolated
http.headers.Cross-Origin-Embedder-Policy http.headers.Document-Isolation-Policy api.VideoDecoder api.EncodedVideoChunk
api.StorageManager.getDirectory api.FileSystemFileHandle.createWritable api.FileSystemFileHandle.createSyncAccessHandle
api.StorageManager.estimate api.StorageManager.persist api.ReadableStream api.ReadableStream.transferable api.WebTransport
api.WebTransport.getStats api.WebSocket.worker_support api.Performance.measureUserAgentSpecificMemory api.NetworkInformation.type
api.WorkerNavigator.connection api.Navigator.deviceMemory api.Navigator.hardwareConcurrency api.Window.online_event
api.Document.visibilitychange_event api.Document.freeze_event api.Window.pagehide_event api.Window.localStorage api.IDBFactory
api.WebGL2RenderingContext.drawingBufferColorSpace api.WebGL2RenderingContext.drawingBufferStorage api.Window.devicePixelRatio
api.Window.requestAnimationFrame api.DedicatedWorkerGlobalScope.requestAnimationFrame api.PointerEvent api.Element.setPointerCapture
api.ResizeObserver api.Element.requestFullscreen api.Document.fullscreenEnabled api.WakeLock api.Navigator.sendBeacon
api.Request.keepalive api.SubtleCrypto.digest api.BroadcastChannel api.MessageChannel
javascript.builtins.Promise.withResolvers api.AbortSignal.timeout_static api.structuredClone javascript.builtins.Object.hasOwn
javascript.builtins.Array.findLast api.Crypto.randomUUID api.WebTransport.WebTransport.options_serverCertificateHashes_parameter
api.FileSystemDirectoryHandle.keys api.ReadableStreamBYOBReader api.ReadableStreamBYOBReader.read.options_min_parameter
api.HTMLCanvasElement.webglcontextlost_event api.HTMLCanvasElement.webglcontextrestored_event api.OffscreenCanvas.contextlost_event
api.OffscreenCanvas.transferToImageBitmap api.ImageBitmapRenderingContext api.Window.pageshow_event api.Document.wasDiscarded
api.Element.contextmenu_event api.URL.canParse_static javascript.operators.await.top_level
css.properties.writing-mode.vertical_oriented_form_controls html.elements.meta.name.viewport.viewport-fit css.types.env.safe-area-inset-bottom
css.at-rules.starting-style css.selectors.-webkit-slider-thumb css.selectors.-webkit-slider-runnable-track""".split()


def support(data, path):
    node = data
    for part in path.split("."):
        node = node[part]
    return node["__compat"]["support"]


def cell(entries):
    out = []
    for e in entries if isinstance(entries, list) else [entries]:
        text = str(e.get("version_added"))
        text += f"-{e['version_removed']}" if e.get("version_removed") else ""
        text += " (partial)" if e.get("partial_implementation") else ""
        text += " (prefixed)" if e.get("prefix") else ""
        notes = e.get("notes") or []
        text += "".join(f' "{n}"' for n in (notes if isinstance(notes, list) else [notes]))
        out.append(text)
    return "; ".join(out)


data = json.load(open(sys.argv[1]))
print(f"# @mdn/browser-compat-data {data['__meta']['version']}, {data['__meta']['timestamp']}")
print("feature\t" + "\t".join(ENGINES))
for path in FEATURES:
    s = support(data, path)
    print(path + "\t" + "\t".join(cell(s.get(e, {"version_added": None})) for e in ENGINES))
