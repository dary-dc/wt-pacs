// The product's viewer page in a WKWebView, served from the app's own scheme: docs/native/evidence/viewer-in-app-shell.md.
// Launched with `--page <path?query> --visit check|return`; writes what the page reported to Documents/<visit>.json.
import UIKit
import WebKit

let site = Bundle.main.resourceURL!.appendingPathComponent("site")
let documents = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]

/// The headers the product's host sends the viewer (server/dev-server.py), its connect-src naming the loopback relay.
let headers = [
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Embedder-Policy": "require-corp",
  "Cross-Origin-Resource-Policy": "same-origin",
  "Content-Security-Policy":
    "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
    + "connect-src 'self' ws://127.0.0.1:*; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
]

func launchArgument(_ name: String) -> String? {
  let args = ProcessInfo.processInfo.arguments
  guard let i = args.firstIndex(of: "--" + name), i + 1 < args.count else { return nil }
  return args[i + 1]
}

func mimeType(_ path: String) -> String {
  if path.hasPrefix("/series/") { return "application/json" }
  let ext = (path as NSString).pathExtension
  return ["html": "text/html", "js": "text/javascript", "mjs": "text/javascript", "wasm": "application/wasm",
          "json": "application/json", "css": "text/css", "svg": "image/svg+xml"][ext] ?? "application/octet-stream"
}

func write(_ name: String, _ object: [String: Any]) {
  let data = try! JSONSerialization.data(withJSONObject: object, options: [.sortedKeys])
  try! data.write(to: documents.appendingPathComponent(name + ".json"), options: .atomic)
}

func parsed(_ value: Any?) -> Any { (value as? String).flatMap { try? JSONSerialization.jsonObject(with: Data($0.utf8)) } ?? NSNull() }

final class AppScheme: NSObject, WKURLSchemeHandler {
  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    guard let body = try? Data(contentsOf: site.appendingPathComponent(url.path)) else {
      task.didReceive(HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: headers)!)
      return task.didFinish()
    }
    let fields = headers.merging(["Content-Type": mimeType(url.path), "Content-Length": String(body.count)]) { $1 }
    task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: fields)!)
    task.didReceive(body)
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}

final class Shell: NSObject, WKNavigationDelegate {
  let visit = launchArgument("visit") ?? "check"
  var webView: WKWebView!
  var native: [String: Any] = ["events": [String]()]
  var before: Any?
  var asking = false

  func note(_ event: String) {
    var events = native["events"] as! [String]
    events.append("\(Int(Date().timeIntervalSince1970 * 1000)) \(event)")
    native["events"] = events
  }

  func start(in window: UIWindow) {
    for v in ["check", "before", "return"] { try? FileManager.default.removeItem(at: documents.appendingPathComponent(v + ".json")) }
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(AppScheme(), forURLScheme: "viewer")
    if visit == "return", let drive = try? String(contentsOf: Bundle.main.url(forResource: "drive", withExtension: "js")!, encoding: .utf8) {
      config.userContentController.addUserScript(WKUserScript(source: drive, injectionTime: .atDocumentEnd, forMainFrameOnly: true))
    }
    webView = WKWebView(frame: window.bounds, configuration: config)
    webView.navigationDelegate = self
    if #available(iOS 16.4, *) { webView.isInspectable = true }
    window.rootViewController!.view.addSubview(webView)
    let page = "viewer://app" + (launchArgument("page") ?? "/client/viewer/index.html")
    native["url"] = page
    native["visit"] = visit
    note("load")
    webView.load(URLRequest(url: URL(string: page)!))
    let center = NotificationCenter.default
    center.addObserver(forName: UIApplication.didEnterBackgroundNotification, object: nil, queue: .main) { _ in self.note("background") }
    center.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { _ in
      self.note("active")
      if self.before != nil && !self.asking { self.asking = true; self.after() }
    }
  }

  func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
    note("loaded")
    if visit == "check" { poll() } else if before == nil { drive() }
  }

  /// The check's result once the page has set it: lab/viewer/hooks.js.
  func poll() {
    let read = "JSON.stringify({result: globalThis.__viewerResult ?? null, userAgent: navigator.userAgent, isolated: globalThis.crossOriginIsolated})"
    webView.evaluateJavaScript(read) { value, _ in
      let read = parsed(value) as? [String: Any] ?? [:]
      guard let result = read["result"], !(result is NSNull) else {
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self.poll() }
        return
      }
      self.native["userAgent"] = read["userAgent"]
      self.native["crossOriginIsolated"] = read["isolated"]
      write("check", ["page": result, "native": self.native])
    }
  }

  func drive() {
    webView.callAsyncJavaScript("return JSON.stringify(await shellDrive.before())", arguments: [:], in: nil, in: .page) { result in
      self.before = (try? result.get()).map(parsed) ?? ["error": String(describing: result)]
      write("before", ["page": self.before!, "native": self.native])
    }
  }

  func after() {
    DispatchQueue.main.asyncAfter(deadline: .now() + 1) {
      self.webView.callAsyncJavaScript("return JSON.stringify(await shellDrive.after())", arguments: [:], in: nil, in: .page) { result in
        let after = (try? result.get()).map(parsed) ?? ["error": String(describing: result)]
        write("return", ["before": self.before!, "after": after, "native": self.native])
      }
    }
  }

  func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { note("content process terminated") }

  func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
    note("navigation failed: \(error)")
    write(visit, ["native": native])
  }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  let shell = Shell()

  func application(
    _ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    shell.start(in: window!)
    return true
  }
}
