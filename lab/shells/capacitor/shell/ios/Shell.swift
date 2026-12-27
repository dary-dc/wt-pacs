// shell/ios/run.sh writes this, the plain shell's App.swift (its own @main app left out) and its Lab.swift into the
// template's App/CapacitorView.swift.
import Capacitor
import Network
import SwiftUI
import UIKit
import WebKit

/// The template's view, with the shell's controller in place of Capacitor's own: docs/app/evidence/shell-capacitor.md.
public struct CapacitorView: UIViewControllerRepresentable {
  public func makeUIViewController(context: Context) -> CAPBridgeViewController { ShellViewController() }

  public func updateUIViewController(_ vc: CAPBridgeViewController, context: Context) {}
}

let webDir = Bundle.main.resourceURL!.appendingPathComponent("public")
let launchTransport = FileManager.default.temporaryDirectory.appendingPathComponent("dev-transport.json")

/// Capacitor's router, but the launch's transport file and the extensionless metadata, which it would route to index.html.
struct ShellRouter: Router {
  var basePath = ""

  func route(for path: String) -> String {
    if path == "/wt/dev-transport.json" { return launchTransport.path }
    if path.hasPrefix("/series/") { return basePath + path }
    var capacitor = CapacitorRouter()
    capacitor.basePath = basePath
    return capacitor.route(for: path)
  }
}

/// As App.swift's Viewer: the relay starts on the monitor's first path, and only then does Capacitor load.
final class ShellViewController: CAPBridgeViewController {
  let lab = Lab.attach()
  let monitor = NWPathMonitor()
  var started = false
  var loading: NSKeyValueObservation?

  override func router() -> Router { ShellRouter() }

  override func viewDidLoad() {
    NotificationCenter.default.addObserver(forName: UIApplication.willTerminateNotification, object: nil, queue: .main) { _ in
      relay_stop()
    }
    monitor.pathUpdateHandler = { [self] path in
      if started { return relay_network_changed(networkName(path)) }
      started = true
      if open(network: networkName(path)) { load() }
    }
    monitor.start(queue: .main)
  }

  /// Capacitor's own viewDidLoad loads its start page, and the page follows it.
  func load() {
    super.viewDidLoad()
    let page = lab?.page ?? "/client/viewer/index.html"
    // Capacitor holds the navigation delegate, so the lab hears of the page's load from its isLoading.
    loading = webView?.observe(\.isLoading) { [lab] view, _ in
      guard !view.isLoading, view.url?.path == "/client/viewer/index.html" else { return }
      lab?.webView(view, didFinish: nil)
      view.evaluateJavaScript("JSON.stringify({origin: location.origin, secure: isSecureContext})") { value, _ in
        let row = try? JSONSerialization.data(withJSONObject: ["page": value ?? NSNull()])
        try? row?.write(to: documents.appendingPathComponent("origin.json"))
      }
    }
    webView?.load(URLRequest(url: URL(string: "capacitor://localhost" + page)!))
  }

  func open(network: UInt64) -> Bool {
    var bytes = [UInt8](repeating: 0, count: 16)
    guard SecRandomCopyBytes(kSecRandomDefault, bytes.count, &bytes) == errSecSuccess else { return false }
    let key = bytes.map { String(format: "%02x", $0) }.joined()
    let file = try? Data(contentsOf: webDir.appendingPathComponent("wt/dev-transport.json"))
    var transport = file.flatMap { try? JSONSerialization.jsonObject(with: $0) } as? [String: Any] ?? [:]
    let port = relay_start(transport["wt_url"] as? String ?? "", transport["cert_sha256"] as? String ?? "", key, network)
    guard port > 0 else { return false }
    transport["client"] = "ws"
    transport["ws_url"] = "ws://127.0.0.1:\(port)/?key=\(key)"
    return (try? JSONSerialization.data(withJSONObject: transport).write(to: launchTransport)) != nil
  }
}
