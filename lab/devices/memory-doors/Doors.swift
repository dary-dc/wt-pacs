// The app side of docs/app/evidence/iphone-memory-doors.md: it fills memory as our Rust would, offers it to the page by
// every public door it has, and writes the page's rows and its own to Documents/rows.jsonl.
import JavaScriptCore
import UIKit
import WebKit

let MIB = 1 << 20
let pageDir = Bundle.main.resourceURL!.appendingPathComponent("page")
let documents = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
let rowsFile = documents.appendingPathComponent("rows.jsonl")
let frameFile = documents.appendingPathComponent("frame.bin")

func launchArgument(_ name: String) -> String {
  let args = ProcessInfo.processInfo.arguments
  guard let i = args.firstIndex(of: "--" + name), i + 1 < args.count else { return "" }
  return args[i + 1]
}

let runtime = launchArgument("runtime")
let mutant = launchArgument("mutant")

/// Byte i of pattern k is (31·(i + offset) + 7 + k) mod 256, as page/pattern.js; the native mutant spoils one byte.
func fill(_ to: UnsafeMutableRawPointer, _ count: Int, k: Int, offset: Int = 0) {
  let bytes = to.assumingMemoryBound(to: UInt8.self)
  for i in 0..<count { bytes[i] = UInt8(truncatingIfNeeded: 31 * (i + offset) + 7 + k) }
  if mutant == "native" { bytes[1000] ^= 0xFF }
}

func pattern(_ count: Int, k: Int) -> Data {
  var data = Data(count: count)
  data.withUnsafeMutableBytes { fill($0.baseAddress!, count, k: k) }
  return data
}

let frame = pattern(MIB, k: 0)

func writeRow(_ row: [String: Any]) {
  var all = row
  all["runtime"] = runtime
  all["mutant"] = mutant
  writeLine(String(data: try! JSONSerialization.data(withJSONObject: all, options: [.sortedKeys]), encoding: .utf8)!)
}

/// Where the app's start got to, before any web view: a row, and a line in the simulator's log.
func reached(_ stage: String) {
  NSLog("doors: %@", stage)
  writeRow(["door": "launch", "stage": stage])
}

func writeLine(_ line: String) {
  if !FileManager.default.fileExists(atPath: rowsFile.path) { FileManager.default.createFile(atPath: rowsFile.path, contents: nil) }
  let handle = try! FileHandle(forWritingTo: rowsFile)
  handle.seekToEndOfFile()
  handle.write(Data((line + "\n").utf8))
  try! handle.close()
}

/// Our JavaScript in the app's own process: an ArrayBuffer over our memory, and what the context offers beside it.
func javaScriptCoreDoor() {
  let context = JSContext()!
  let raw = UnsafeMutableRawPointer.allocate(byteCount: MIB, alignment: 16384)
  fill(raw, MIB, k: 0)
  var exception: JSValueRef?
  let buffer = JSObjectMakeArrayBufferWithBytesNoCopy(context.jsGlobalContextRef, raw, MIB, nil, nil, &exception)
  context.setObject(JSValue(jsValueRef: buffer, in: context), forKeyedSubscript: "frame" as NSString)
  let patternJS = try! String(contentsOf: pageDir.appendingPathComponent("pattern.js"), encoding: .utf8)
  context.evaluateScript(patternJS.replacingOccurrences(of: "export ", with: ""))
  let read = { context.evaluateScript("which(new Uint8Array(frame), \(MIB))")!.toString()! }
  let before = read()
  fill(raw, MIB, k: 1)
  let afterNativeWrite = read()
  context.evaluateScript("new Uint8Array(frame)[0] = 0xEE")
  let nativeSeesScriptWrite = raw.load(as: UInt8.self) == 0xEE

  let wasm = try! Data(contentsOf: pageDir.appendingPathComponent("strings.wasm"))
  let wasmBuffer = wasm.withUnsafeBytes { bytes -> JSObjectRef? in
    let copy = UnsafeMutableRawPointer.allocate(byteCount: bytes.count, alignment: 16)
    copy.copyMemory(from: bytes.baseAddress!, byteCount: bytes.count)
    return JSObjectMakeArrayBufferWithBytesNoCopy(context.jsGlobalContextRef, copy, bytes.count, nil, nil, nil)
  }
  context.setObject(JSValue(jsValueRef: wasmBuffer, in: context), forKeyedSubscript: "wasmBytes" as NSString)
  let probe = """
    (() => {
      const kinds = {};
      for (const name of ["WebAssembly", "Worker", "fetch", "document", "setTimeout", "queueMicrotask", "TextEncoder",
        "TextDecoder", "crypto", "OffscreenCanvas", "createImageBitmap", "VideoDecoder", "SharedArrayBuffer", "Atomics"])
        kinds[name] = typeof globalThis[name];
      let wasm;
      try {
        const units = new Uint16Array([0x1234, 0xabcd, 0xd800, 0x41]);
        const s = String.fromCharCode(...units);
        const imports = { "wasm:js-string": { charCodeAt: (s, i) => s.charCodeAt(i) } };
        const { exports } = new WebAssembly.Instance(new WebAssembly.Module(wasmBytes), imports);
        exports.copy(s, s.length, 0);
        const got = new Uint16Array(exports.memory.buffer, 0, 4);
        wasm = got.every((u, i) => u === units[i]) ? "exact" : "wrong";
      } catch (e) { wasm = `${e.name}: ${e.message}`; }
      return JSON.stringify({ kinds, wasm });
    })()
    """
  let offered = context.evaluateScript(probe)!.toString()!
  writeRow([
    "door": "javascriptcore", "before": before, "afterNativeWrite": afterNativeWrite,
    "nativeSeesScriptWrite": nativeSeesScriptWrite, "makeException": exception == nil ? "none" : "thrown",
    "offered": (try? JSONSerialization.jsonObject(with: Data(offered.utf8))) ?? offered,
  ])
}

/// The live mapping: one file mapped read-only, which WebKit shares, and writable, which the app writes through.
final class LiveMapping {
  let size = MIB + 4096
  let readOnly: UnsafeMutableRawPointer
  let writable: UnsafeMutableRawPointer

  init() {
    let path = NSTemporaryDirectory() + "live.bin"
    let fd = open(path, O_RDWR | O_CREAT | O_TRUNC, 0o600)
    ftruncate(fd, off_t(size))
    writable = mmap(nil, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0)!
    readOnly = mmap(nil, size, PROT_READ, MAP_SHARED, fd, 0)!
    close(fd)
    fill(writable, size, k: 0)
  }

  func writeB() { fill(writable, size, k: 1) }
}

final class Doors: NSObject, WKScriptMessageHandler, WKScriptMessageHandlerWithReply, WKURLSchemeHandler, WKUIDelegate {
  var webView: WKWebView!
  var live: LiveMapping?

  func start(in window: UIWindow) {
    try! frame.write(to: frameFile)
    javaScriptCoreDoor()
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(self, forURLScheme: "doors")
    config.userContentController.add(self, name: "row")
    config.userContentController.addScriptMessageHandler(self, contentWorld: .page, name: "ask")
    addBuffers(to: config.userContentController)
    webView = WKWebView(frame: window.bounds, configuration: config)
    webView.uiDelegate = self
    window.rootViewController!.view.addSubview(webView)
    let query = "runtime=\(runtime)&rounds=\(launchArgument("rounds"))&seed=\(launchArgument("seed"))&mutant=\(mutant)"
    webView.load(URLRequest(url: URL(string: "doors://app/doors.html?" + query)!))
  }

  /// iOS 27's `addBuffer:name:contentWorld:`, called by its selector so that one build runs on 26 and 27.
  private func addBuffers(to controller: WKUserContentController) {
    let selector = NSSelectorFromString("addBuffer:name:contentWorld:")
    guard controller.responds(to: selector) else { return writeRow(["door": "named-buffer", "offered": false]) }
    typealias AddBuffer = @convention(c) (AnyObject, Selector, NSData, NSString, WKContentWorld) -> Void
    let add = unsafeBitCast(controller.method(for: selector), to: AddBuffer.self)
    let mapping = LiveMapping()
    live = mapping
    add(controller, selector, NSData(bytesNoCopy: mapping.readOnly, length: MIB, freeWhenDone: false), "live", .page)
    add(controller, selector, NSData(bytesNoCopy: mapping.readOnly + 16, length: MIB, freeWhenDone: false), "liveOff", .page)
    add(controller, selector, pattern(MIB, k: 0) as NSData, "heap", .page)
    writeRow(["door": "named-buffer", "offered": true, "readOnlyPageAligned": Int(bitPattern: mapping.readOnly) % Int(getpagesize()) == 0])
  }

  func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
    writeLine(message.body as! String)
  }

  func userContentController(
    _ controller: WKUserContentController, didReceive message: WKScriptMessage,
    replyHandler: @escaping (Any?, String?) -> Void
  ) {
    switch message.body as! String {
    case "write-live": if mutant != "stale" { live?.writeB() }
    case "open-panel":
      return webView.evaluateJavaScript("document.getElementById('pick').click()") { _, error in
        writeRow(["door": "file", "step": "click", "error": error.map { String(describing: $0) } ?? "none"])
        replyHandler(true, nil)
      }
    case "rewrite-file":
      let handle = try! FileHandle(forWritingTo: frameFile)
      handle.write(pattern(MIB, k: 1))
      try! handle.close()
    case "grow-file":
      let handle = try! FileHandle(forWritingTo: frameFile)
      handle.seekToEndOfFile()
      handle.write(Data(count: 4096))
      try! handle.close()
    case "done": FileManager.default.createFile(atPath: documents.appendingPathComponent("done").path, contents: nil)
    default: break
    }
    replyHandler(true, nil)
  }

  func webView(
    _ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters, initiatedByFrame frame: WKFrameInfo,
    completionHandler: @escaping ([URL]?) -> Void
  ) {
    writeRow(["door": "file", "step": "open-panel-asked", "multiple": parameters.allowsMultipleSelection])
    completionHandler([frameFile])
  }

  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    let body = url.lastPathComponent == "frame.bin"
      ? frame : try? Data(contentsOf: pageDir.appendingPathComponent(url.path))
    guard let body else {
      task.didReceive(HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: [:])!)
      return task.didFinish()
    }
    let types = ["html": "text/html", "js": "text/javascript", "wasm": "application/wasm"]
    let headers = ["Content-Type": types[url.pathExtension] ?? "application/octet-stream"]
    task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers)!)
    task.didReceive(body)
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  override init() {
    super.init()
    reached("delegate")
  }
}

/// The window, in a scene: see docs/app/evidence/iphone-memory-doors.md, iOS 27.
@objc(SceneDelegate)
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
  var window: UIWindow?
  let doors = Doors()

  func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
    reached("scene")
    window = UIWindow(windowScene: scene as! UIWindowScene)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    doors.start(in: window!)
  }
}
