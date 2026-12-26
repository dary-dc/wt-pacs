// ios/run.sh writes this, the plain shell's App.swift (its own @main app left out) and its Lab.swift into Runner/AppDelegate.swift.
import Flutter
import Network
import UIKit
import WebKit

/// The plain shell's web view and relay (lab/page-whole/ios/App.swift) as Flutter's platform view `viewer`:
/// docs/app/evidence/shell-flutter.md.
@main
@objc class AppDelegate: FlutterAppDelegate, FlutterImplicitEngineDelegate {
  let lab = Lab.attach()

  override func application(
    _ application: UIApplication,
    didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    return super.application(application, didFinishLaunchingWithOptions: launchOptions)
  }

  func didInitializeImplicitFlutterEngine(_ engineBridge: FlutterImplicitEngineBridge) {
    engineBridge.pluginRegistry.registrar(forPlugin: "viewer")?.register(ViewerFactory(lab: lab), withId: "viewer")
  }

  override func applicationWillTerminate(_ application: UIApplication) { relay_stop() }
}

final class ViewerFactory: NSObject, FlutterPlatformViewFactory {
  let lab: Lab?
  var made: ViewerView?

  init(lab: Lab?) { self.lab = lab }

  func create(withFrame frame: CGRect, viewIdentifier viewId: Int64, arguments args: Any?) -> FlutterPlatformView {
    if let made { return made }
    let view = ViewerView(page: lab?.page ?? "/client/viewer/index.html", delegate: lab)
    made = view
    return view
  }
}

/// As App.swift's Viewer: the relay starts on the monitor's first path, the web view inside Flutter's view.
final class ViewerView: NSObject, FlutterPlatformView {
  let monitor = NWPathMonitor()
  let container = UIView()
  var webView: WKWebView?

  init(page: String, delegate: WKNavigationDelegate?) {
    super.init()
    monitor.pathUpdateHandler = { [self] path in
      if webView == nil { open(page: page, delegate: delegate, network: networkName(path)) }
      else { relay_network_changed(networkName(path)) }
    }
    monitor.start(queue: .main)
  }

  func view() -> UIView { container }

  func open(page: String, delegate: WKNavigationDelegate?, network: UInt64) {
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
    config.setURLSchemeHandler(AppScheme(transport: try! JSONSerialization.data(withJSONObject: transport)), forURLScheme: "viewer")
    let view = WKWebView(frame: container.bounds, configuration: config)
    view.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    view.navigationDelegate = delegate
    container.addSubview(view)
    view.load(URLRequest(url: URL(string: "viewer://app" + page)!))
    webView = view
  }
}
