// One WKWebView on `--url`, its data store's proxy `--proxy host:port` (an HTTP CONNECT proxy) or none; writes the page's
// state to Documents/result.json once its fill ends, it shows an error, or `--seconds` pass. lab/page-through-our-proxy/ios.sh
import Network
import UIKit
import WebKit

let resultFile = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
  .appendingPathComponent("result.json")

func launchArgument(_ name: String) -> String? {
  let args = ProcessInfo.processInfo.arguments
  guard let i = args.firstIndex(of: "--" + name), i + 1 < args.count else { return nil }
  return args[i + 1]
}

// client/viewer/viewer.js status() and screen.js numberOf, read as lab/release-on-android/visits.py reads them.
let stateScript = """
  (() => {
    const t = (id) => document.getElementById(id)?.textContent ?? null;
    const slider = document.getElementById("slice");
    return JSON.stringify({ number: t("number"), status: t("status"), n: slider ? Number(slider.max) + 1 : null,
                            webTransport: typeof WebTransport });
  })()
  """

final class Visit: NSObject, WKNavigationDelegate {
  var webView: WKWebView!
  var started = Date()
  var seconds = 300.0
  var native: [String: Any] = [:]

  func start(in window: UIWindow) {
    let store = WKWebsiteDataStore.nonPersistent()
    if let proxy = launchArgument("proxy"), let colon = proxy.lastIndex(of: ":") {
      let host = String(proxy[..<colon]), port = NWEndpoint.Port(String(proxy[proxy.index(after: colon)...]))!
      store.proxyConfigurations = [ProxyConfiguration(httpCONNECTProxy: .hostPort(host: .init(host), port: port))]
      native["proxy"] = proxy
    }
    let config = WKWebViewConfiguration()
    config.websiteDataStore = store
    webView = WKWebView(frame: window.bounds, configuration: config)
    webView.isInspectable = true
    webView.navigationDelegate = self
    window.rootViewController!.view.addSubview(webView)
    seconds = Double(launchArgument("seconds") ?? "300")!
    native["url"] = launchArgument("url")
    native["token"] = launchArgument("token")
    webView.load(URLRequest(url: URL(string: launchArgument("url")!)!))
    poll()
  }

  func webView(_ webView: WKWebView, didFailProvisionalNavigation _: WKNavigation!, withError error: Error) {
    native["loadError"] = String(describing: error)
  }

  private func poll() {
    DispatchQueue.main.asyncAfter(deadline: .now() + 1) {
      self.webView.evaluateJavaScript(stateScript) { value, _ in
        let state = (value as? String).flatMap { try? JSONSerialization.jsonObject(with: Data($0.utf8)) } as? [String: Any] ?? [:]
        let status = state["status"] as? String ?? ""
        let elapsed = Date().timeIntervalSince(self.started)
        if status.contains(" · fill ") || status.contains("error: ") || elapsed > self.seconds || self.native["loadError"] != nil {
          self.native["elapsedS"] = elapsed
          self.native["page"] = state
          let data = try! JSONSerialization.data(withJSONObject: self.native, options: [.sortedKeys])
          try! data.write(to: resultFile, options: .atomic)
          self.webView.load(URLRequest(url: URL(string: "about:blank")!))
        } else {
          self.poll()
        }
      }
    }
  }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  let visit = Visit()

  func application(_: UIApplication, didFinishLaunchingWithOptions _: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    visit.start(in: window!)
    return true
  }
}
