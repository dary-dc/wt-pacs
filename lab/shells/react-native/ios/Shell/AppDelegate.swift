// Our page whole in React Native's screen, as the component OurPage: docs/app/evidence/shell-react-native.md §6.
// Plain.swift is the plain shell's AppScheme and Lab (lab/page-whole/ios), copied in by ../run.sh.
import Network
import React
import React_RCTAppDelegate
import ReactAppDependencyProvider
import UIKit
import WebKit

/// The relay's transport file, set once before React Native starts.
var transport = Data()
let lab = Lab.attach()

@main
class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  let monitor = NWPathMonitor()
  var reactNativeDelegate: ReactNativeDelegate?
  var reactNativeFactory: RCTReactNativeFactory?

  /// The relay starts on the first path the monitor reports, and React Native after it.
  func application(
    _ application: UIApplication,
    didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil
  ) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    monitor.pathUpdateHandler = { [self] path in
      if reactNativeFactory == nil { start(network: networkName(path), launchOptions) }
      else { relay_network_changed(networkName(path)) }
    }
    monitor.start(queue: .main)
    return true
  }

  func start(network: UInt64, _ launchOptions: [UIApplication.LaunchOptionsKey: Any]?) {
    var bytes = [UInt8](repeating: 0, count: 16)
    guard SecRandomCopyBytes(kSecRandomDefault, bytes.count, &bytes) == errSecSuccess else { return }
    let key = bytes.map { String(format: "%02x", $0) }.joined()
    let file = try? Data(contentsOf: site.appendingPathComponent("wt/dev-transport.json"))
    var made = file.flatMap { try? JSONSerialization.jsonObject(with: $0) } as? [String: Any] ?? [:]
    let port = relay_start(made["wt_url"] as? String ?? "", made["cert_sha256"] as? String ?? "", key, network)
    guard port > 0 else { return }
    made["client"] = "ws"
    made["ws_url"] = "ws://127.0.0.1:\(port)/?key=\(key)"
    transport = try! JSONSerialization.data(withJSONObject: made)
    lab?.note("relay started on \(port)")

    RCTRegisterModule(OurPageManager.self)
    let delegate = ReactNativeDelegate()
    let factory = RCTReactNativeFactory(delegate: delegate)
    delegate.dependencyProvider = RCTAppDependencyProvider()
    reactNativeDelegate = delegate
    reactNativeFactory = factory
    factory.startReactNative(withModuleName: "Shell", in: window, launchOptions: launchOptions)
    lab?.note("react native started")
  }

  func applicationWillTerminate(_ application: UIApplication) {
    monitor.cancel()
    relay_stop()
  }
}

class ReactNativeDelegate: RCTDefaultReactNativeFactoryDelegate {
  override func sourceURL(for bridge: RCTBridge) -> URL? { bundleURL() }

  override func bundleURL() -> URL? { Bundle.main.url(forResource: "main", withExtension: "jsbundle") }
}

/// A WKWebView made with our configuration, which react-native-webview makes inside its own view.
final class OurPage: UIView {
  var webView: WKWebView?

  override func didMoveToWindow() {
    super.didMoveToWindow()
    guard window != nil, webView == nil else { return }
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(AppScheme(transport: transport), forURLScheme: "viewer")
    let view = WKWebView(frame: bounds, configuration: config)
    view.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    view.navigationDelegate = lab
    addSubview(view)
    view.load(URLRequest(url: URL(string: "viewer://app" + (lab?.page ?? "/client/viewer/index.html"))!))
    webView = view
    lab?.note("page loading in \(Int(bounds.width))x\(Int(bounds.height)), safe area \(Int(safeAreaInsets.top))+\(Int(safeAreaInsets.bottom)) pt")
  }
}

@objc(OurPageManager)
final class OurPageManager: RCTViewManager {
  override func view() -> UIView! { OurPage() }
}
