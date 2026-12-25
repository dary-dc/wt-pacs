// The smallest macOS app with one WKWebView: `Probe --url <url>` serves page/ on probe://app/, trusts the bundled ca.der,
// removes its website data, then loads the URL. docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md on claude/work-ledger
import AppKit
import WebKit

let pageDir = Bundle.main.resourceURL!.appendingPathComponent("page")

func launchArgument(_ name: String) -> String? {
  let args = ProcessInfo.processInfo.arguments
  guard let i = args.firstIndex(of: "--" + name), i + 1 < args.count else { return nil }
  return args[i + 1]
}

final class AppScheme: NSObject, WKURLSchemeHandler {
  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    guard let body = try? Data(contentsOf: pageDir.appendingPathComponent(url.path)) else {
      task.didReceive(HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: [:])!)
      return task.didFinish()
    }
    let type = ["html": "text/html", "js": "text/javascript", "mjs": "text/javascript", "wasm": "application/wasm",
                "json": "application/json"][url.pathExtension] ?? "application/octet-stream"
    task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: ["Content-Type": type])!)
    task.didReceive(body)
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}

final class Probe: NSObject, NSApplicationDelegate, WKNavigationDelegate {
  var window: NSWindow!
  var webView: WKWebView!
  let scheme = AppScheme()

  func applicationDidFinishLaunching(_ note: Notification) {
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(scheme, forURLScheme: "probe")
    window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1024, height: 768),
                      styleMask: [.titled, .closable, .resizable], backing: .buffered, defer: false)
    webView = WKWebView(frame: window.contentView!.bounds, configuration: config)
    webView.autoresizingMask = [.width, .height]
    webView.navigationDelegate = self
    webView.isInspectable = true
    window.contentView!.addSubview(webView)
    window.center()
    window.makeKeyAndOrderFront(nil)
    NSApp.activate(ignoringOtherApps: true)
    let kit = Bundle(for: WKWebView.self)
    FileHandle.standardError.write(Data("webkit \(kit.bundlePath) \(kit.infoDictionary?["CFBundleVersion"] ?? "?")\n".utf8))
    let url = URL(string: launchArgument("url") ?? "probe://app/client/viewer/index.html")!
    let store = WKWebsiteDataStore.default()
    store.removeData(ofTypes: WKWebsiteDataStore.allWebsiteDataTypes(), modifiedSince: .distantPast) {
      self.webView.load(URLRequest(url: url))
    }
  }

  func webView(
    _ webView: WKWebView, didReceive challenge: URLAuthenticationChallenge,
    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void
  ) {
    guard let trust = challenge.protectionSpace.serverTrust,
      let der = try? Data(contentsOf: Bundle.main.url(forResource: "ca", withExtension: "der")!),
      let ca = SecCertificateCreateWithData(nil, der as CFData)
    else { return completionHandler(.performDefaultHandling, nil) }
    SecTrustSetAnchorCertificates(trust, [ca] as CFArray)
    let trusted = SecTrustEvaluateWithError(trust, nil)
    completionHandler(trusted ? .useCredential : .performDefaultHandling, trusted ? URLCredential(trust: trust) : nil)
  }
}

let app = NSApplication.shared
let probe = Probe()
app.delegate = probe
app.setActivationPolicy(.regular)
app.run()
