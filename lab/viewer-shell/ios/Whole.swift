// The release's viewer in a transparent WKWebView, its view held by the native client in a Metal view below it at the
// picture's rectangle: docs/native/evidence/under-page-whole.md. Launched with `--page QUERY` and `--exact URL`; writes
// Documents/<mark>.json and .rgba at each of the page's marks. `--opaque` and `--drop N` are the check's mutants.
import Network
import UIKit
import WebKit

let site = Bundle.main.resourceURL!.appendingPathComponent("site")
let documents = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
let arguments = ProcessInfo.processInfo.arguments

func launchArgument(_ name: String) -> String? {
  guard let i = arguments.firstIndex(of: "--" + name), i + 1 < arguments.count else { return nil }
  return arguments[i + 1]
}

func text(_ s: UnsafeMutablePointer<CChar>?) -> String? {
  guard let s else { return nil }
  defer { app_painter_free(s) }
  return String(cString: s)
}

func object(_ s: String) -> Any { (try? JSONSerialization.jsonObject(with: Data(s.utf8), options: [.fragmentsAllowed])) ?? NSNull() }

func string(_ o: Any) -> String { String(data: try! JSONSerialization.data(withJSONObject: o), encoding: .utf8)! }

final class Picture: UIView {
  override class var layerClass: AnyClass { CAMetalLayer.self }
}

final class Files: NSObject, WKURLSchemeHandler {
  var asked: [String] = []

  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    let body = try? Data(contentsOf: site.appendingPathComponent(url.path))
    asked.append("\(body == nil ? 404 : 200) \(url.path)")
    let types = ["html": "text/html", "js": "text/javascript", "mjs": "text/javascript", "json": "application/json"]
    let type = url.path.hasPrefix("/series/") ? "application/json" : types[(url.path as NSString).pathExtension]
    let fields = ["Content-Type": type ?? "application/octet-stream", "Content-Length": String(body?.count ?? 0)]
    task.didReceive(HTTPURLResponse(url: url, statusCode: body == nil ? 404 : 200, httpVersion: "HTTP/1.1", headerFields: fields)!)
    task.didReceive(body ?? Data())
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}

final class Whole: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
  let picture = Picture()
  let files = Files()
  var webView: WKWebView!
  var painter: OpaquePointer?
  var opened: Any = NSNull()
  var counts = ["received": 0, "sent": 0, "shows": 0, "dropped": 0, "repaints": 0]
  var events: [String] = []
  var repainted: Any = NSNull()
  var active = true
  var back = false
  let paths = NWPathMonitor()
  var interface: String?
  let drop = Int(launchArgument("drop") ?? "0") ?? 0

  func note(_ event: String) { events.append("\(Int(Date().timeIntervalSince1970 * 1000)) \(event)") }

  func start(in root: UIView) {
    for f in (try? FileManager.default.contentsOfDirectory(at: documents, includingPropertiesForKeys: nil)) ?? [] {
      try? FileManager.default.removeItem(at: f)
    }
    picture.frame = CGRect(x: 0, y: 0, width: 1, height: 1)
    picture.contentScaleFactor = UIScreen.main.scale
    root.addSubview(picture)
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(files, forURLScheme: "viewer")
    config.userContentController.add(self, contentWorld: .page, name: "appView")
    webView = WKWebView(frame: root.bounds, configuration: config)
    if !arguments.contains("--opaque") {
      webView.isOpaque = false
      webView.backgroundColor = .clear
      webView.scrollView.backgroundColor = .clear
    }
    webView.scrollView.isScrollEnabled = false
    webView.scrollView.contentInsetAdjustmentBehavior = .never
    webView.navigationDelegate = self
    if #available(iOS 16.4, *) { webView.isInspectable = true }
    root.addSubview(webView)
    open()
    let center = NotificationCenter.default
    center.addObserver(forName: UIApplication.willResignActiveNotification, object: nil, queue: .main) { _ in
      self.active = false
      self.note("resign")
      if let p = self.painter { self.send(text(app_painter_active(p, false))) }
    }
    center.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { _ in
      self.note("active")
      self.active = true
      guard let p = self.painter, self.back else { return }
      self.counts["repaints"]! += 1
      let r = text(app_painter_active(p, true))
      self.repainted = object(r ?? "[]")
      self.send(r)
      self.webView.callAsyncJavaScript("return await globalThis.wholeReturn?.()", arguments: [:], in: nil, in: .page) { r in
        if case .failure(let e) = r { self.note("return failed: \(e)") }
      }
    }
    paths.pathUpdateHandler = { self.pathUpdated($0) }
    paths.start(queue: .main)
    Timer.scheduledTimer(withTimeInterval: 0.1, repeats: true) { _ in
      if let p = self.painter, self.active { self.send(text(app_painter_poll(p))) }
    }
    webView.load(URLRequest(url: URL(string: "viewer://app/client/viewer/index.html?drive=1" + (launchArgument("page") ?? ""))!))
  }

  /// The painter on a first layer, no series yet: the page's view connects it.
  func open() {
    let layer = picture.layer as! CAMetalLayer
    var error: UnsafeMutablePointer<CChar>?
    painter = app_painter_open(Unmanaged.passUnretained(layer).toOpaque(), 1, 1, Double(picture.contentScaleFactor), "", "", "{}", &error)
    opened = painter == nil ? ["error": text(error) ?? "no reason given"] : ["scale": picture.contentScaleFactor]
    note("painter \(painter == nil ? "failed" : "open")")
  }

  /// The first path's interface is the one the view dials on; each other one after it, the view's sessions dial again.
  func pathUpdated(_ path: NWPath) {
    guard let now = path.availableInterfaces.first?.name else { return }
    let was = interface
    interface = now
    guard let was, was != now else { return }
    note("network \(was) to \(now)")
    if let p = painter { send(text(app_painter_message(p, string(["kind": "network"])))) }
  }

  func send(_ messages: String?) {
    guard let messages, messages != "[]" else { return }
    counts["sent"]! += 1
    webView.callAsyncJavaScript("globalThis.appView?.receive(s)", arguments: ["s": messages], in: nil, in: .page) { r in
      if case .failure(let e) = r { self.note("send failed: \(e)") }
    }
  }

  /// The picture's rectangle on the page, CSS px (points), as the Metal view's frame; its layer painted at that size.
  func place(_ rect: [String: Any]) {
    let n = { (k: String) in CGFloat((rect[k] as? NSNumber)?.doubleValue ?? 0) }
    picture.frame = CGRect(x: n("left"), y: n("top"), width: max(n("width"), 1), height: max(n("height"), 1))
    let scale = picture.contentScaleFactor
    guard let p = painter else { return }
    if let refused = text(app_painter_attach(p, Unmanaged.passUnretained(picture.layer).toOpaque(), UInt32(picture.frame.width * scale), UInt32(picture.frame.height * scale))) {
      note("attach refused: \(refused)")
    } else if active {
      send(text(app_painter_active(p, true)))
    }
  }

  func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
    counts["received"]! += 1
    guard let s = message.body as? String, var m = object(s) as? [String: Any] else { return }
    switch m["kind"] as? String {
    case "lab": return lab(m)
    case "size": if let r = m["rect"] as? [String: Any] { place(r) }
    case "connect": m["exactUrl"] = launchArgument("exact") ?? ""
    case "show":
      counts["shows"]! += 1
      if drop > 0 && counts["shows"]! % drop == 0 {
        counts["dropped"]! += 1
        return send(string([["event": "shown", "i": m["i"] ?? 0, "painted": true, "differing": 0]]))
      }
    default: break
    }
    guard let p = painter else { return send(string([["event": "failed", "scope": "worker", "reason": "no painter: \(opened)"]])) }
    send(text(app_painter_message(p, string(m))))
  }

  func lab(_ m: [String: Any]) {
    let mark = m["mark"] as? String ?? "mark"
    if let p = painter { _ = app_painter_save(p, documents.appendingPathComponent(mark + ".rgba").path) }
    let state = painter.map { object(text(app_painter_whole_state($0)) ?? "null") } ?? NSNull()
    let f = picture.frame, scale = picture.contentScaleFactor
    let native: [String: Any] = ["counts": counts, "events": events, "state": state, "opened": opened, "repainted": repainted, "asked": files.asked,
                                 "surface": ["left": f.minX * scale, "top": f.minY * scale, "width": f.width * scale, "height": f.height * scale],
                                 "opaque": arguments.contains("--opaque"), "drop": drop, "at": Int(Date().timeIntervalSince1970 * 1000),
                                 "device": UIDevice.current.model, "system": UIDevice.current.systemVersion]
    let data = try! JSONSerialization.data(withJSONObject: ["page": m["page"] ?? NSNull(), "native": native], options: [.sortedKeys])
    try! data.write(to: documents.appendingPathComponent(mark + ".json"), options: .atomic)
    if mark == "before" { back = true }
  }

  func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { note("content process terminated") }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  let whole = Whole()

  func application(_ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    whole.start(in: window!.rootViewController!.view)
    return true
  }
}
