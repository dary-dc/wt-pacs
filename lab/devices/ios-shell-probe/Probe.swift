// The smallest WKWebView app for docs/native/evidence/ios-shell.md: launched with `--url <url>`, it reports what the page
// measured to Documents/result.json. `{port}` in the URL becomes the loopback echo's port.
import Network
import UIKit
import WebKit

let pageDir = Bundle.main.resourceURL!.appendingPathComponent("page")
let isolation = ["Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp"]
let resultFile = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
  .appendingPathComponent("result.json")

func launchArgument(_ name: String) -> String? {
  let args = ProcessInfo.processInfo.arguments
  guard let i = args.firstIndex(of: "--" + name), i + 1 < args.count else { return nil }
  return args[i + 1]
}

func mimeType(_ ext: String) -> String {
  ["html": "text/html", "js": "text/javascript", "mjs": "text/javascript", "wasm": "application/wasm"][ext]
    ?? "application/octet-stream"
}

final class Report {
  var native: [String: Any] = [:]

  func write(page: [String: Any]) {
    var all = page
    all["native"] = native
    let data = try! JSONSerialization.data(withJSONObject: all, options: [.sortedKeys])
    try! data.write(to: resultFile, options: .atomic)
  }
}

/// Serves `page/` on probe://app/, isolated under /iso/, and /stream in pieces the page must read before the next.
final class AppScheme: NSObject, WKURLSchemeHandler {
  static let pieces = 8
  static let pieceBytes = 64 * 1024
  let report: Report
  private var pageRead = 0
  private let readSignal = DispatchSemaphore(value: 0)
  private var stopped = Set<ObjectIdentifier>()

  init(report: Report) { self.report = report }

  func pageHasRead(_ bytes: Int) {
    pageRead = bytes
    readSignal.signal()
  }

  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    var path = url.path
    if path.hasSuffix("/stream") { return stream(task) }
    var headers: [String: String] = [:]
    if path.hasPrefix("/iso/") {
      headers = isolation
      path = String(path.dropFirst(4))
    }
    guard let body = try? Data(contentsOf: pageDir.appendingPathComponent(path)) else {
      task.didReceive(HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: [:])!)
      return task.didFinish()
    }
    headers["Content-Type"] = mimeType(url.pathExtension)
    task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers)!)
    task.didReceive(body)
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) { stopped.insert(ObjectIdentifier(task)) }

  private func stream(_ task: WKURLSchemeTask) {
    let headers = ["Content-Type": "application/octet-stream"]
    task.didReceive(HTTPURLResponse(url: task.request.url!, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers)!)
    let piece = Data(repeating: 0x5a, count: Self.pieceBytes)
    DispatchQueue.global().async {
      var waitsTimedOut = 0
      for k in 1...Self.pieces {
        DispatchQueue.main.sync { if !self.stopped.contains(ObjectIdentifier(task)) { task.didReceive(piece) } }
        if k == Self.pieces { break }
        while DispatchQueue.main.sync(execute: { self.pageRead }) < k * Self.pieceBytes {
          if self.readSignal.wait(timeout: .now() + 10) == .timedOut { waitsTimedOut += 1; break }
        }
      }
      DispatchQueue.main.sync {
        self.report.native["streamPiecesSent"] = Self.pieces
        self.report.native["streamWaitsTimedOut"] = waitsTimedOut
        if !self.stopped.contains(ObjectIdentifier(task)) { task.didFinish() }
      }
    }
  }
}

/// Echoes each binary WebSocket message back, on 127.0.0.1 only.
final class LoopbackEcho {
  let listener: NWListener
  private let queue = DispatchQueue(label: "echo")

  init() throws {
    let ws = NWProtocolWebSocket.Options()
    ws.maximumMessageSize = 8 << 20
    let params = NWParameters.tcp
    params.defaultProtocolStack.applicationProtocols.insert(ws, at: 0)
    params.requiredLocalEndpoint = .hostPort(host: .ipv4(.loopback), port: .any)
    listener = try NWListener(using: params)
    listener.newConnectionHandler = { [queue] connection in
      connection.start(queue: queue)
      Self.echo(connection)
    }
  }

  func start(ready: @escaping (UInt16) -> Void) {
    listener.stateUpdateHandler = { [listener] state in
      if case .ready = state { DispatchQueue.main.async { ready(listener.port!.rawValue) } }
    }
    listener.start(queue: queue)
  }

  private static func echo(_ connection: NWConnection) {
    connection.receiveMessage { data, context, _, error in
      if let data, let meta = context?.protocolMetadata(definition: NWProtocolWebSocket.definition)
        as? NWProtocolWebSocket.Metadata, meta.opcode == .binary
      {
        let reply = NWConnection.ContentContext(
          identifier: "echo", metadata: [NWProtocolWebSocket.Metadata(opcode: .binary)])
        connection.send(content: data, contentContext: reply, isComplete: true, completion: .idempotent)
      }
      if error == nil { echo(connection) }
    }
  }
}

final class Probe: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
  let report = Report()
  lazy var scheme = AppScheme(report: report)
  var webView: WKWebView!
  var echo: LoopbackEcho?

  func start(in window: UIWindow) {
    try? FileManager.default.removeItem(at: resultFile)
    let config = WKWebViewConfiguration()
    for name in ["probe", "tauri", "capacitor"] { config.setURLSchemeHandler(scheme, forURLScheme: name) }
    config.preferences.isElementFullscreenEnabled = launchArgument("fullscreen") == "1"
    if launchArgument("lockdown") == "1" { config.defaultWebpagePreferences.isLockdownModeEnabled = true }
    config.userContentController.add(self, name: "result")
    config.userContentController.add(self, name: "read")
    webView = WKWebView(frame: window.bounds, configuration: config)
    webView.navigationDelegate = self
    if #available(iOS 16.4, *) { webView.isInspectable = true }
    window.rootViewController!.view.addSubview(webView)
    let template = launchArgument("url") ?? "probe://app/probe.html"
    do {
      echo = try LoopbackEcho()
      echo!.start { port in self.load(template.replacingOccurrences(of: "{port}", with: String(port))) }
    } catch {
      report.native["echoError"] = String(describing: error)
      load(template)
    }
  }

  private func load(_ url: String) {
    report.native["url"] = url
    webView.load(URLRequest(url: URL(string: url)!))
  }

  func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
    if message.name == "read" { return scheme.pageHasRead(message.body as! Int) }
    let page = (try? JSONSerialization.jsonObject(with: Data((message.body as! String).utf8))) as? [String: Any]
    report.write(page: page ?? ["unparsed": message.body])
  }

  /// Trusts the run's throwaway CA, bundled as ca.der, for the https checks.
  func webView(
    _ webView: WKWebView, didReceive challenge: URLAuthenticationChallenge,
    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void
  ) {
    guard let trust = challenge.protectionSpace.serverTrust,
      let der = try? Data(contentsOf: Bundle.main.url(forResource: "ca", withExtension: "der")!),
      let ca = SecCertificateCreateWithData(nil, der as CFData)
    else { return completionHandler(.performDefaultHandling, nil) }
    SecTrustSetAnchorCertificates(trust, [ca] as CFArray)
    var error: CFError?
    let trusted = SecTrustEvaluateWithError(trust, &error)
    report.native["trustEvaluated"] = trusted ? "ok" : String(describing: error)
    completionHandler(trusted ? .useCredential : .performDefaultHandling, trusted ? URLCredential(trust: trust) : nil)
  }

  func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
    report.write(page: ["navigationError": String(describing: error)])
  }

  func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
    report.write(page: ["navigationError": String(describing: error)])
  }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  let probe = Probe()

  func application(
    _ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    probe.start(in: window!)
    return true
  }
}
