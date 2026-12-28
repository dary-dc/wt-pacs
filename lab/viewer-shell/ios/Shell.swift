// The product's viewer page in a WKWebView, served from the app's own scheme: docs/native/evidence/viewer-in-app-shell.md.
// Launched with `--page <path?query> --visit check|return|channels|cost|load|https|wt` (Channels.swift; cost: docs/app/evidence/link-total-cost.md;
// load and https: docs/app/evidence/leanest-link-on-the-iphone.md; gone, the page's process ending, `--recover none` the
// handler removed: docs/app/evidence/route-a-process-gone.md), or `--url` for a page not on the scheme; writes Documents/<visit>.json.
import Security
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

/// One line of `Documents/carrier.log`, Unix seconds first, read beside the relay's log: docs/app/evidence/scheme-check-stops-short.md.
let stampLog: FileHandle = {
  let url = documents.appendingPathComponent("carrier.log")
  FileManager.default.createFile(atPath: url.path, contents: nil)
  return try! FileHandle(forWritingTo: url)
}()
func stamp(_ line: String) {
  stampLog.write(Data(String(format: "%.3f %@\n", Date().timeIntervalSince1970, line).utf8))
}

func parsed(_ value: Any?) -> Any { (value as? String).flatMap { try? JSONSerialization.jsonObject(with: Data($0.utf8)) } ?? NSNull() }

/// One page session on `/carrier`: its body the relay's messages as records, `[kind u8][len u32 LE][payload]`, kinds
/// as client/transport/ts/app-session.ts reads them. docs/native/evidence/viewer-without-socket.md §The links
final class Carrier: NSObject, URLSessionWebSocketDelegate {
  /// The relay's address and the launch's key (`--relay-key`, from its `ws_url=` line); a page's query follows after `&`.
  static let relay = "ws://127.0.0.1:47100/?key=" + (launchArgument("relay-key") ?? "")
  static var sessions: [String: Carrier] = [:]
  static var next = 0
  static var carried = 0
  let id: String
  let task: WKURLSchemeTask
  var socket: URLSessionWebSocketTask!
  var stopped = false
  var answered = false

  init(_ task: WKURLSchemeTask) {
    Carrier.next += 1
    id = String(Carrier.next)
    self.task = task
    super.init()
    let query = task.request.url!.query.map { "&" + $0 } ?? ""
    let session = URLSession(configuration: .ephemeral, delegate: self, delegateQueue: .main)
    socket = session.webSocketTask(with: URL(string: Carrier.relay + query)!)
    socket.maximumMessageSize = 64 << 20
    Carrier.sessions[id] = self
    stamp("carrier \(id) start, page at \(Carrier.pageAt(task.request.url!)), carriers open \(Carrier.sessions.count)")
    socket.resume()
    receive()
  }

  func urlSession(_ session: URLSession, webSocketTask: URLSessionWebSocketTask, didOpenWithProtocol protocol: String?) {
    stamp("carrier \(id) open")
    answer()
  }

  func receive() {
    socket.receive { result in
      DispatchQueue.main.async {
        switch result {
        case .success(.data(let d)): self.record(0, d); self.receive()
        case .success(.string(let s)): self.record(1, Data(s.utf8)); self.receive()
        case .success: self.receive()
        case .failure(let e):
          let code = self.socket.closeCode.rawValue
          let reason = self.socket.closeReason.flatMap { String(data: $0, encoding: .utf8) } ?? "\(e)"
          self.end(code == 0 ? 1006 : code, reason)
        }
      }
    }
  }

  /// The response goes out at the relay's open, as a WebSocket's dial settles at its 101.
  func answer() {
    guard !answered, !stopped else { return }
    answered = true
    let fields = headers.merging(["Content-Type": "application/octet-stream", "Carrier-Session": id, "Cache-Control": "no-store"]) { $1 }
    task.didReceive(HTTPURLResponse(url: task.request.url!, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: fields)!)
  }

  func record(_ kind: UInt8, _ payload: Data) {
    guard answered, !stopped else { return }
    stamp("carrier \(id) record \(kind) \(payload.count)")
    if kind == 0 { Carrier.carried += payload.count }
    var head = Data([kind])
    withUnsafeBytes(of: UInt32(payload.count).littleEndian) { head.append(contentsOf: $0) }
    task.didReceive(head + payload)
  }

  func end(_ code: Int, _ reason: String) {
    stamp("carrier \(id) end \(code)")
    Carrier.sessions[id] = nil
    guard !stopped else { return }
    if answered { record(2, try! JSONSerialization.data(withJSONObject: ["code": code, "reason": reason])) }
    else { task.didReceive(HTTPURLResponse(url: task.request.url!, statusCode: 502, httpVersion: "HTTP/1.1", headerFields: headers)!) }
    stopped = true
    task.didFinish()
  }

  /// `up` of a session, answered at once; the page's close is its abort, `stop` below.
  static func pageAt(_ url: URL) -> String {
    URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems?.first { $0.name == "at" }?.value ?? "?"
  }

  static func control(_ task: WKURLSchemeTask, _ url: URL) {
    let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems ?? []
    let value = { (name: String) in items.first { $0.name == name }?.value }
    let carrier = value("session").flatMap { sessions[$0] }
    if url.path.hasSuffix("/up"), let m = value("m") {
      let id = value("session") ?? "?"
      stamp("carrier \(id) up, page at \(value("at") ?? "?"), \(carrier == nil ? "no carrier" : "sending") \(m)")
      carrier?.socket.send(.string(m)) { error in stamp("carrier \(id) sent \(error == nil ? "ok" : "failed") \(m)") }
    }
    task.didReceive(HTTPURLResponse(url: url, statusCode: 204, httpVersion: "HTTP/1.1", headerFields: headers)!)
    task.didFinish()
  }
}

final class AppScheme: NSObject, WKURLSchemeHandler {
  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    let url = task.request.url!
    if url.path == "/carrier" { _ = Carrier(task); return }
    if ["/channels/stream", "/channels/pong", "/channels/next"].contains(url.path) { return Channels.current!.scheme(task, url) }
    if url.path == "/channels/probe" { return Shell.probed(task, url) }
    if url.path.hasPrefix("/carrier/") { return Carrier.control(task, url) }
    guard var body = try? Data(contentsOf: site.appendingPathComponent(url.path)) else {
      task.didReceive(HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: headers)!)
      return task.didFinish()
    }
    if url.path == "/wt/dev-transport.json", let link = Shell.link { body = Shell.transport(body, link) }
    let fields = headers.merging(["Content-Type": mimeType(url.path), "Content-Length": String(body.count)]) { $1 }
    task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: fields)!)
    task.didReceive(body)
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {
    Channels.current?.stopped(task)
    for c in Carrier.sessions.values where c.task === task {
      stamp("carrier \(c.id) stop")
      c.stopped = true
      c.socket.cancel(with: .normalClosure, reason: nil)
    }
  }
}

final class Shell: NSObject, WKNavigationDelegate {
  static var probes: [String] = []
  /// `--link buffer|buffer-slots|scheme|ws|auto` names the page's link over the site's transport file; auto is
  /// buffer-slots where the system offers it, else the scheme. docs/app/evidence/iphone-named-buffer-link.md
  static var link: String?
  let visit = launchArgument("visit") ?? "check"
  var webView: WKWebView!
  var native: [String: Any] = ["events": [String]()]
  var before: Any?
  var asking = false
  var lives = 0
  /// Set while a page asks back the slice the last one showed, so `track` does not store the new page's first.
  var restoring = false

  func note(_ event: String) {
    var events = native["events"] as! [String]
    events.append("\(Int(Date().timeIntervalSince1970 * 1000)) \(event)")
    native["events"] = events
  }

  func start(in window: UIWindow) {
    for v in ["check", "before", "return", "channels", "cost", "load", "https", "wt"] { try? FileManager.default.removeItem(at: documents.appendingPathComponent(v + ".json")) }
    stamp("launch \(visit)")
    var tick = Date()
    Timer.scheduledTimer(withTimeInterval: 0.1, repeats: true) { _ in
      let late = Date().timeIntervalSince(tick) - 0.1
      if late > 0.25 { stamp(String(format: "main late %.3f", late)) }
      tick = Date()
    }
    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(AppScheme(), forURLScheme: "viewer")
    if let asked = launchArgument("link") {
      // No visit reads the last one's cache, so each carries the whole series over its link.
      config.websiteDataStore = .nonPersistent()
      Shell.link = offerLink(asked, to: config.userContentController)
    }
    if Shell.link != nil && visit == "check", let url = Bundle.main.url(forResource: "main-meter", withExtension: "js") {
      let meter = try! String(contentsOf: url, encoding: .utf8)
      config.userContentController.addUserScript(WKUserScript(source: meter, injectionTime: .atDocumentStart, forMainFrameOnly: true, in: .page))
    }
    webView = WKWebView(frame: window.bounds, configuration: config)
    NamedLink.current?.webView = webView
    webView.navigationDelegate = self
    if #available(iOS 16.4, *) { webView.isInspectable = true }
    window.rootViewController!.view.addSubview(webView)
    let page = launchArgument("url") ?? "viewer://app" + (launchArgument("page") ?? "/client/viewer/index.html")
    native["url"] = page
    native["visit"] = visit
    restoring = stored() != nil
    note("load")
    webView.load(URLRequest(url: URL(string: page)!))
    if visit == "gone" { track() }
    let center = NotificationCenter.default
    center.addObserver(forName: UIApplication.didEnterBackgroundNotification, object: nil, queue: .main) { _ in self.note("background") }
    center.addObserver(forName: UIApplication.didReceiveMemoryWarningNotification, object: nil, queue: .main) { _ in self.note("memory warning") }
    // The gone visit's low-memory signal: UIKit's own memory warning, sent when `notifyutil` posts this name (lab only, private).
    CFNotificationCenterAddObserver(
      CFNotificationCenterGetDarwinNotifyCenter(), nil,
      { _, _, _, _, _ in DispatchQueue.main.async { _ = UIApplication.shared.perform(Selector(("_performMemoryWarning"))) } },
      "net.wtpacs.viewershell.memory-warning" as CFString, nil, .deliverImmediately)
    center.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { _ in
      self.note("active")
      if self.before != nil && !self.asking { self.asking = true; self.after() }
    }
  }

  func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
    note("loaded")
    switch visit {
    case "channels": Channels(webView, note: note).start()
    case "check": poll()
    case "cost": pollCost()
    case "load": load()
    case "gone": gone()
    case "https", "wt": Channels.whenSet(webView, "__" + visit) { page in write(self.visit, ["page": page, "probes": Shell.probes, "native": self.native]) }
    default: if before == nil { drive() }
    }
  }

  func offerLink(_ asked: String, to controller: WKUserContentController) -> String {
    native["linkAsked"] = asked
    guard asked.hasPrefix("buffer") || asked == "auto" else { return asked }
    let slots = Int(launchArgument("slots") ?? "") ?? 8
    guard NamedLink.offer(to: controller, slots: slots) != nil else {
      note("no named buffer on this system")
      return asked == "auto" ? "scheme" : "none"
    }
    let source = try! String(contentsOf: Bundle.main.url(forResource: "named-link", withExtension: "js")!, encoding: .utf8)
    let link = asked == "buffer" ? "buffer" : "buffer-slots"
    let prefix = "const SLOW_MS = \(Int(launchArgument("slow-ms") ?? "") ?? 0), PER_SLOT = \(link == "buffer-slots");\n"
    controller.addUserScript(WKUserScript(source: prefix + source, injectionTime: .atDocumentStart, forMainFrameOnly: true, in: .page))
    return link
  }

  /// The site's transport file with the link's client and address; the relay's address kept for ws.
  static func transport(_ body: Data, _ link: String) -> Data {
    var t = (try? JSONSerialization.jsonObject(with: body)) as? [String: Any] ?? [:]
    let (client, url) = ["buffer": ("app", "port:"), "buffer-slots": ("app", "port:"), "scheme": ("app", "viewer://app/carrier"), "ws": ("ws", Carrier.relay)][link] ?? ("app", "none:")
    t["client"] = client
    t["ws_url"] = url
    return try! JSONSerialization.data(withJSONObject: t)
  }

  /// The check's result once the page has set it: lab/viewer/hooks.js.
  func poll() {
    let read = "JSON.stringify({result: globalThis.__viewerResult ?? null, namedLink: globalThis.__namedLinkStats ?? null, mainMeter: globalThis.__mainMeter ?? null, userAgent: navigator.userAgent, isolated: globalThis.crossOriginIsolated, createWritable: typeof globalThis.FileSystemFileHandle?.prototype.createWritable})"
    webView.evaluateJavaScript(read) { value, _ in
      let read = parsed(value) as? [String: Any] ?? [:]
      guard let result = read["result"], !(result is NSNull) else {
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self.poll() }
        return
      }
      self.native["userAgent"] = read["userAgent"]
      self.native["crossOriginIsolated"] = read["isolated"]
      self.native["createWritable"] = read["createWritable"]
      self.native["link"] = Shell.link ?? NSNull()
      self.native["carried"] = ["buffer": NamedLink.current?.report ?? NSNull(), "bufferPage": read["namedLink"] ?? NSNull(), "schemeBytes": Carrier.carried]
      self.native["mainMeter"] = read["mainMeter"] ?? NSNull()
      write("check", ["page": result, "native": self.native])
    }
  }

  func pollCost() {
    webView.evaluateJavaScript("globalThis.__linkCost ? JSON.stringify(__linkCost) : null") { value, _ in
      guard value is String else { return DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self.pollCost() } }
      write("cost", ["page": parsed(value), "native": self.native])
    }
  }

  /// The page's answer to the https visit's fetch, open to any origin and any embedder.
  static func probed(_ task: WKURLSchemeTask, _ url: URL) {
    probes.append(url.query ?? "")
    let fields = ["Access-Control-Allow-Origin": "*", "Cross-Origin-Resource-Policy": "cross-origin", "Content-Type": "text/plain"]
    task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: fields)!)
    task.didReceive(Data("app".utf8))
    task.didFinish()
  }

  func carried() -> [String: Any] {
    ["link": Shell.link ?? NSNull(), "buffer": NamedLink.current?.report ?? NSNull(), "schemeBytes": Carrier.carried]
  }

  func load() {
    let source = try! String(contentsOf: Bundle.main.url(forResource: "load", withExtension: "js")!, encoding: .utf8)
    let order = launchArgument("order") ?? "idle,wheel,slider"
    webView.callAsyncJavaScript(source + "\nreturn JSON.stringify(await shellLoad(order.split(',')))", arguments: ["order": order], in: nil, in: .page) { result in
      let page = (try? result.get()).map(parsed) ?? ["error": String(describing: result)]
      self.webView.evaluateJavaScript("JSON.stringify(globalThis.__namedLinkStats ?? null)") { stats, _ in
        write("load", ["page": page, "order": order, "native": self.native, "carried": self.carried(), "bufferPage": parsed(stats)])
      }
    }
  }

  /// Trusts the run's throwaway CA, bundled as ca.der when the https visit is built in.
  func webView(
    _ webView: WKWebView, didReceive challenge: URLAuthenticationChallenge,
    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void
  ) {
    guard let trust = challenge.protectionSpace.serverTrust, let url = Bundle.main.url(forResource: "ca", withExtension: "der"),
      let der = try? Data(contentsOf: url), let ca = SecCertificateCreateWithData(nil, der as CFData)
    else { return completionHandler(.performDefaultHandling, nil) }
    SecTrustSetAnchorCertificates(trust, [ca] as CFArray)
    var error: CFError?
    let trusted = SecTrustEvaluateWithError(trust, &error)
    native["trustEvaluated"] = trusted ? "ok" : String(describing: error)
    completionHandler(trusted ? .useCredential : .performDefaultHandling, trusted ? URLCredential(trust: trust) : nil)
  }

  func drive() {
    let source = try! String(contentsOf: Bundle.main.url(forResource: "drive", withExtension: "js")!, encoding: .utf8)
    webView.callAsyncJavaScript(source + "\nreturn JSON.stringify(await shellDrive.before())", arguments: [:], in: nil, in: .page) { result in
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

  func stored() -> Int? {
    let data = try? Data(contentsOf: documents.appendingPathComponent("slice.json"))
    return (data.flatMap { try? JSONSerialization.jsonObject(with: $0) } as? [String: Any])?["kept"] as? Int
  }

  /// Each second, Documents/slice.json: what the page shows (null: it did not answer), and `kept`, the last slice it
  /// painted, which a page started after a death asks back.
  func track() {
    webView.evaluateJavaScript("document.getElementById('number')?.textContent ?? null") { value, _ in
      let shown = value as? String
      let painted = shown.flatMap { s in s.wholeMatch(of: #/(\d+) \/ \d+/#).flatMap { Int($0.1) } }
      let kept = self.restoring ? self.stored() : painted ?? self.stored()
      write("slice", ["at": Int(Date().timeIntervalSince1970 * 1000), "shown": shown as Any? ?? NSNull(), "kept": kept as Any? ?? NSNull(),
                      "life": self.lives, "events": self.native["events"]!])
    }
    DispatchQueue.main.asyncAfter(deadline: .now() + 1) { self.track() }
  }

  func gone() {
    let source = try! String(contentsOf: Bundle.main.url(forResource: "drive", withExtension: "js")!, encoding: .utf8)
    let life = lives
    let k = stored()
    let call = k.map { "shellDrive.back(\($0))" } ?? "shellDrive.gone()"
    webView.callAsyncJavaScript(source + "\nreturn JSON.stringify(await \(call))", arguments: [:], in: nil, in: .page) { result in
      let page = (try? result.get()).map(parsed) ?? ["error": String(describing: result)]
      self.restoring = false
      write(k == nil ? "first" : "recovered", ["page": page, "life": life, "asked": k as Any? ?? NSNull(), "native": self.native])
    }
  }

  func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
    note("content process terminated, \(Carrier.sessions.count) scheme sessions open")
    if launchArgument("recover") == "none" { return }
    lives += 1
    restoring = stored() != nil
    // The view itself survives (unlike Android's); reloading starts a new content process.
    if webView.url != nil { webView.reload() } else { webView.load(URLRequest(url: URL(string: native["url"] as! String)!)) }
  }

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
    // A build with a scene manifest (iOS 27's SDK, named-link.sh) gets its window from SceneDelegate.
    if Bundle.main.object(forInfoDictionaryKey: "UIApplicationSceneManifest") != nil { return true }
    window = UIWindow(frame: UIScreen.main.bounds)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    shell.start(in: window!)
    return true
  }
}

@objc(SceneDelegate)
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
  var window: UIWindow?

  func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
    window = UIWindow(windowScene: scene as! UIWindowScene)
    window!.rootViewController = UIViewController()
    window!.makeKeyAndVisible()
    (UIApplication.shared.delegate as! AppDelegate).shell.start(in: window!)
  }
}
