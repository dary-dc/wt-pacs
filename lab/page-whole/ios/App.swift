// The product's viewer page whole in a WKWebView, only its transport native: docs/app/evidence/page-whole-iphone.md.
import Network
import UIKit
import WebKit

let site = Bundle.main.resourceURL!.appendingPathComponent("site")

/// The product's host's headers (server/dev-server.py), connect-src the relay alone.
let headers = [
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Embedder-Policy": "require-corp",
  "Cross-Origin-Resource-Policy": "same-origin",
  "Content-Security-Policy":
    "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
    + "connect-src 'self' ws://127.0.0.1:*; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
]

func mimeType(_ path: String) -> String {
  if path.hasPrefix("/series/") { return "application/json" }
  return ["html": "text/html", "js": "text/javascript", "mjs": "text/javascript", "wasm": "application/wasm",
          "json": "application/json", "css": "text/css", "svg": "image/svg+xml"][(path as NSString).pathExtension]
    ?? "application/octet-stream"
}

/// The page's files from the app's bundle; its transport file the launch's own, naming the relay and its key.
final class AppScheme: NSObject, WKURLSchemeHandler {
  let transport: Data

  init(transport: Data) { self.transport = transport }

  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    let body = url.path == "/wt/dev-transport.json" ? transport
      : url.path.contains("..") ? nil : try? Data(contentsOf: site.appendingPathComponent(url.path))
    guard let body else {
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

/// iOS names no network: one is told apart by the interface it leaves by and its gateways.
func networkName(_ path: NWPath) -> UInt64 {
  UInt64(truncatingIfNeeded: "\(path.availableInterfaces.first?.name ?? "") \(path.gateways)".hashValue)
}

final class Viewer {
  let monitor = NWPathMonitor()
  var webView: WKWebView?

  /// The relay starts on the first path the monitor reports, so no session opens on a network not yet named.
  func start(in window: UIWindow, page: String, delegate: WKNavigationDelegate?) {
    monitor.pathUpdateHandler = { [self] path in
      if webView == nil { open(in: window, page: page, delegate: delegate, network: networkName(path)) }
      else { relay_network_changed(networkName(path)) }
    }
    monitor.start(queue: .main)
  }

  func open(in window: UIWindow, page: String, delegate: WKNavigationDelegate?, network: UInt64) {
    var bytes = [UInt8](repeating: 0, count: 16)
    guard SecRandomCopyBytes(kSecRandomDefault, bytes.count, &bytes) == errSecSuccess else { return }
    let key = bytes.map { String(format: "%02x", $0) }.joined()
    let file = try? Data(contentsOf: site.appendingPathComponent("wt/dev-transport.json"))
    var transport = file.flatMap { try? JSONSerialization.jsonObject(with: $0) } as? [String: Any] ?? [:]
    let port = relay_start(transport["wt_url"] as? String ?? "", transport["cert_sha256"] as? String ?? "", key, network)
    guard port > 0 else { return }
    transport["client"] = "ws"
    transport["ws_url"] = "ws://127.0.0.1:\(port)/?key=\(key)"
    let config = WKWebViewConfiguration()
    (delegate as? Lab)?.prepare(config)
    config.setURLSchemeHandler(AppScheme(transport: try! JSONSerialization.data(withJSONObject: transport)), forURLScheme: "viewer")
    let view = WKWebView(frame: window.bounds, configuration: config)
    // The page takes the safe area itself (viewport-fit=cover): docs/app/evidence/page-whole-iphone.md §Two heights.
    view.scrollView.contentInsetAdjustmentBehavior = .never
    view.navigationDelegate = delegate
    window.rootViewController!.view.addSubview(view)
    view.load(URLRequest(url: URL(string: "viewer://app" + page)!))
    webView = view
  }

  func stop() {
    monitor.cancel()
    relay_stop()
  }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  let viewer = Viewer()
  let lab = Lab.attach()

  func application(
    _ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    viewer.start(in: window!, page: lab?.page ?? "/client/viewer/index.html", delegate: lab)
    return true
  }

  func applicationWillTerminate(_ application: UIApplication) { viewer.stop() }
}
