// The smallest WKWebView app for docs/native/evidence/ios-shell.md: launched with `--url <url>`, it reports what the page
// measured to Documents/result.json. `{port}` and `{wssport}` in the URL become the loopback echoes' ports.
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

/// The page's file for a request path, isolated under /iso/.
func pageFile(_ path: String) -> (body: Data, headers: [String: String])? {
  var path = path
  var headers: [String: String] = [:]
  if path.hasPrefix("/iso/") {
    headers = isolation
    path = String(path.dropFirst(4))
  }
  guard let body = try? Data(contentsOf: pageDir.appendingPathComponent(path)) else { return nil }
  headers["Content-Type"] = mimeType((path as NSString).pathExtension)
  return (body, headers)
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
    if url.path.hasSuffix("/stream") { return stream(task) }
    guard let file = pageFile(url.path) else {
      task.didReceive(HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: [:])!)
      return task.didFinish()
    }
    task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: file.headers)!)
    task.didReceive(file.body)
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

/// The run's loopback certificate, signed by a CA only the app trusts, from the bundled loopback.p12.
func loopbackIdentity() throws -> sec_identity_t {
  let p12 = try Data(contentsOf: Bundle.main.url(forResource: "loopback", withExtension: "p12")!)
  var items: CFArray?
  let status = SecPKCS12Import(p12 as CFData, [kSecImportExportPassphrase as String: "probe"] as CFDictionary, &items)
  guard status == errSecSuccess, let item = (items as? [[String: Any]])?.first?[kSecImportItemIdentity as String] else {
    throw NSError(domain: NSOSStatusErrorDomain, code: Int(status))
  }
  return sec_identity_create(item as! SecIdentity)!
}

/// Echoes each binary WebSocket message back, on 127.0.0.1 only; over TLS when given an identity.
final class LoopbackEcho {
  let listener: NWListener
  private let queue = DispatchQueue(label: "echo")

  init(tls identity: sec_identity_t? = nil) throws {
    let ws = NWProtocolWebSocket.Options()
    ws.maximumMessageSize = 8 << 20
    let params: NWParameters
    if let identity {
      let tls = NWProtocolTLS.Options()
      sec_protocol_options_set_local_identity(tls.securityProtocolOptions, identity)
      params = NWParameters(tls: tls)
    } else {
      params = NWParameters.tcp
    }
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

/// Serves `page/` over http on 127.0.0.1 at a fixed port, isolated under /iso/: one GET per connection.
final class LoopbackPage {
  static let port: UInt16 = 8765
  let listener: NWListener
  private let queue = DispatchQueue(label: "page")

  init() throws {
    let params = NWParameters.tcp
    params.allowLocalEndpointReuse = true
    params.requiredLocalEndpoint = .hostPort(host: .ipv4(.loopback), port: NWEndpoint.Port(rawValue: Self.port)!)
    listener = try NWListener(using: params)
    listener.newConnectionHandler = { [queue] connection in
      connection.start(queue: queue)
      Self.serve(connection, Data())
    }
  }

  func start(ready: @escaping (UInt16) -> Void) {
    listener.stateUpdateHandler = { state in
      if case .ready = state { DispatchQueue.main.async { ready(Self.port) } }
    }
    listener.start(queue: queue)
  }

  private static func serve(_ connection: NWConnection, _ request: Data) {
    connection.receive(minimumIncompleteLength: 1, maximumLength: 1 << 16) { data, _, finished, error in
      let request = request + (data ?? Data())
      guard let end = request.range(of: Data("\r\n\r\n".utf8)) else {
        return error == nil && !finished ? serve(connection, request) : connection.cancel()
      }
      let line = String(decoding: request[..<end.lowerBound], as: UTF8.self).components(separatedBy: "\r\n")[0]
      let target = line.split(separator: " ").dropFirst().first.map(String.init) ?? "/"
      let file = pageFile(String(target.split(separator: "?")[0]))
      var head = file == nil ? "HTTP/1.1 404 Not Found\r\n" : "HTTP/1.1 200 OK\r\n"
      for (name, value) in file?.headers ?? [:] { head += "\(name): \(value)\r\n" }
      head += "Content-Length: \(file?.body.count ?? 0)\r\nConnection: close\r\n\r\n"
      connection.send(
        content: Data(head.utf8) + (file?.body ?? Data()),
        completion: .contentProcessed { _ in connection.cancel() })
    }
  }
}

final class Probe: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
  let report = Report()
  lazy var scheme = AppScheme(report: report)
  var webView: WKWebView!
  var servers: [String: Any] = [:]
  var ports: [String: UInt16] = [:]

  func start(in window: UIWindow) {
    try? FileManager.default.removeItem(at: resultFile)
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(scheme, forURLScheme: "probe")
    config.userContentController.add(self, name: "result")
    config.userContentController.add(self, name: "read")
    webView = WKWebView(frame: window.bounds, configuration: config)
    webView.navigationDelegate = self
    if #available(iOS 16.4, *) { webView.isInspectable = true }
    window.rootViewController!.view.addSubview(webView)
    let starts: [(String, () throws -> (Any, (@escaping (UInt16) -> Void) -> Void))] = [
      ("port", { let s = try LoopbackEcho(); return (s, s.start) }),
      ("wssport", { let s = try LoopbackEcho(tls: try loopbackIdentity()); return (s, s.start) }),
      ("page", { let s = try LoopbackPage(); return (s, s.start) }),
    ]
    for (name, make) in starts {
      do {
        let (server, start) = try make()
        servers[name] = server
        start { port in self.ready(name, port, count: starts.count) }
      } catch {
        report.native["\(name)Error"] = String(describing: error)
        ready(name, 0, count: starts.count)
      }
    }
  }

  private func ready(_ name: String, _ port: UInt16, count: Int) {
    ports[name] = port
    guard ports.count == count else { return }
    var url = launchArgument("url") ?? "probe://app/probe.html"
    for (name, port) in ports { url = url.replacingOccurrences(of: "{\(name)}", with: String(port)) }
    load(url)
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

  /// Trusts the run's two throwaway CAs, bundled as ca.der and loopback-ca.der, and records every challenge asked.
  func webView(
    _ webView: WKWebView, didReceive challenge: URLAuthenticationChallenge,
    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void
  ) {
    let space = challenge.protectionSpace
    var asked = report.native["challenges"] as? [String] ?? []
    asked.append("\(space.host):\(space.port) \(space.authenticationMethod)")
    report.native["challenges"] = asked
    let cas = ["ca", "loopback-ca"].compactMap { name in
      (try? Data(contentsOf: Bundle.main.url(forResource: name, withExtension: "der")!))
        .flatMap { SecCertificateCreateWithData(nil, $0 as CFData) }
    }
    guard let trust = space.serverTrust, cas.count == 2 else { return completionHandler(.performDefaultHandling, nil) }
    SecTrustSetAnchorCertificates(trust, cas as CFArray)
    var error: CFError?
    let trusted = SecTrustEvaluateWithError(trust, &error)
    report.native[space.host == "127.0.0.1" ? "loopbackTrustEvaluated" : "trustEvaluated"] =
      trusted ? "ok" : String(describing: error)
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
final class AppDelegate: UIResponder, UIApplicationDelegate {}

/// The scene life cycle: an app built with the iOS 27 SDK without it does not launch (Apple TN3187).
@objc(SceneDelegate)
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
  var window: UIWindow?
  let probe = Probe()

  func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
    let window = UIWindow(windowScene: scene as! UIWindowScene)
    window.rootViewController = UIViewController()
    window.makeKeyAndVisible()
    self.window = window
    probe.start(in: window)
  }
}
