// The page's slice controls in a transparent WKWebView over a Metal view the native client paints:
// docs/native/evidence/paint-under-page.md. Launched with `--visit NAME`; writes Documents/<mark>.json and .rgba at
// each of the page's marks. `--opaque` and `--drop N` are the check's mutants.
import UIKit
import WebKit

let site = Bundle.main.resourceURL!.appendingPathComponent("site")
let documents = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
let arguments = ProcessInfo.processInfo.arguments

func launchArgument(_ name: String) -> String? {
  guard let i = arguments.firstIndex(of: "--" + name), i + 1 < arguments.count else { return nil }
  return arguments[i + 1]
}

func json(_ s: UnsafeMutablePointer<CChar>) -> Any {
  defer { app_painter_free(s) }
  return (try? JSONSerialization.jsonObject(with: Data(String(cString: s).utf8), options: [.fragmentsAllowed])) ?? NSNull()
}

final class Picture: UIView {
  override class var layerClass: AnyClass { CAMetalLayer.self }
}

final class Files: NSObject, WKURLSchemeHandler {
  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    let body = try? Data(contentsOf: site.appendingPathComponent(url.path))
    let type = ["html": "text/html", "js": "text/javascript", "mjs": "text/javascript"][(url.path as NSString).pathExtension]
    let fields = ["Content-Type": type ?? "application/octet-stream", "Content-Length": String(body?.count ?? 0)]
    task.didReceive(HTTPURLResponse(url: url, statusCode: body == nil ? 404 : 200, httpVersion: "HTTP/1.1", headerFields: fields)!)
    task.didReceive(body ?? Data())
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}

final class Under: NSObject, WKScriptMessageHandlerWithReply, WKNavigationDelegate {
  let picture = Picture()
  var webView: WKWebView!
  var painter: OpaquePointer?
  var opened: Any = NSNull()
  var counts = ["messages": 0, "shows": 0, "painted": 0, "dropped": 0, "away": 0, "repaints": 0]
  var events: [String] = []
  var current = 0
  var repainted: Any = NSNull()
  var active = true
  var back = false
  let drop = Int(launchArgument("drop") ?? "0") ?? 0

  func note(_ event: String) { events.append("\(Int(Date().timeIntervalSince1970 * 1000)) \(event)") }

  func start(in root: UIView) {
    for f in (try? FileManager.default.contentsOfDirectory(at: documents, includingPropertiesForKeys: nil)) ?? [] {
      try? FileManager.default.removeItem(at: f)
    }
    picture.frame = root.bounds
    picture.contentScaleFactor = UIScreen.main.scale
    root.addSubview(picture)
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(Files(), forURLScheme: "viewer")
    config.userContentController.addScriptMessageHandler(self, contentWorld: .page, name: "under")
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
    }
    center.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { _ in
      self.note("active")
      self.active = true
      guard self.back else { return }
      self.counts["repaints"]! += 1
      self.repainted = self.paint(self.current)
      self.webView.callAsyncJavaScript("return await globalThis.underReturn?.()", arguments: [:], in: nil, in: .page) { r in
        if case .failure(let e) = r { self.note("return failed: \(e)") }
      }
    }
    note("load")
    webView.load(URLRequest(url: URL(string: "viewer://app/lab/viewer-shell/under/index.html?drive=1")!))
  }

  func open() {
    let transport = try! JSONSerialization.jsonObject(with: Data(contentsOf: site.appendingPathComponent("wt/dev-transport.json"))) as! [String: Any]
    let metadata = try! String(contentsOf: site.appendingPathComponent("series/metadata"), encoding: .utf8)
    let layer = picture.layer as! CAMetalLayer
    let size = picture.bounds.size
    let scale = picture.contentScaleFactor
    var error: UnsafeMutablePointer<CChar>?
    painter = app_painter_open(Unmanaged.passUnretained(layer).toOpaque(), UInt32(size.width * scale), UInt32(size.height * scale),
                               Double(scale), transport["wt_url"] as! String, transport["cert_sha256"] as! String, metadata, &error)
    opened = painter == nil ? ["error": error.map(json) ?? NSNull()] : ["width": size.width * scale, "height": size.height * scale, "scale": scale]
    note("painter \(painter == nil ? "failed" : "open")")
  }

  /// The painter stops while the app is not active: Apple's rule, docs/native/evidence/paint-under-page.md §The way.
  func paint(_ index: Int) -> Any {
    guard let painter else { return ["frame": index, "painted": false, "reason": "no painter"] }
    guard active else {
      counts["away"]! += 1
      return ["frame": index, "painted": false, "reason": "away"]
    }
    return json(app_painter_show(painter, UInt32(index)))
  }

  func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage,
                             replyHandler: @escaping (Any?, String?) -> Void) {
    counts["messages"]! += 1
    let body = message.body as? [String: Any] ?? [:]
    if let i = body["show"] as? Int {
      counts["shows"]! += 1
      current = i
      if drop > 0 && counts["shows"]! % drop == 0 {
        counts["dropped"]! += 1
        return replyHandler(["frame": i, "painted": true, "differing": 0], nil)
      }
      let r = paint(i)
      if (r as? [String: Any])?["painted"] as? Bool == true { counts["painted"]! += 1 }
      return replyHandler(r, nil)
    }
    if body["state"] != nil {
      var state = painter.map { json(app_painter_state($0)) } as? [String: Any] ?? [:]
      state["opened"] = opened
      return replyHandler(state, nil)
    }
    if let mark = body["mark"] as? String {
      if let painter { _ = app_painter_save(painter, documents.appendingPathComponent(mark + ".rgba").path) }
      let state = painter.map { json(app_painter_state($0)) } ?? NSNull()
      let record: [String: Any] = ["page": body["page"] ?? NSNull(), "native": ["counts": counts, "events": events, "state": state, "opened": opened, "repainted": repainted,
                                   "opaque": arguments.contains("--opaque"), "drop": drop]]
      let data = try! JSONSerialization.data(withJSONObject: record, options: [.sortedKeys])
      try! data.write(to: documents.appendingPathComponent(mark + ".json"), options: .atomic)
      back = true
      return replyHandler(true, nil)
    }
    replyHandler(nil, "unknown message")
  }

  func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { note("content process terminated") }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  let under = Under()

  func application(_ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    under.start(in: window!.rootViewController!.view)
    return true
  }
}
