// The lab's visits, none of them the app's (lab/page-whole/ios/run.sh). Launched with `--visit fill|on-demand|first|
// return`, it picks the page and writes Documents/<visit>.json once the page answers; a step the host writes to
// Documents/ask (a slice, 1-based, or `after`) is asked and answered in Documents/step-<step>.json. The relay's stderr
// goes to Documents/relay.log, what the page, the web view and the path monitor said to Documents/events.json.
import Network
import UIKit
import WebKit

let documents = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]

final class Lab: NSObject, WKNavigationDelegate {
  static let check = "/client/viewer/index.html?check=1&deadline=300"
  static let result =
    "globalThis.__viewerResult ? JSON.stringify({result: __viewerResult, isolated: crossOriginIsolated, heights: globalThis.__heights ?? null}) : null"
  let visit: String
  let page: String
  let paths = NWPathMonitor()
  var events: [String] = []
  var webView: WKWebView?
  var finished = false

  static func attach() -> Lab? {
    let args = ProcessInfo.processInfo.arguments
    guard let i = args.firstIndex(of: "--visit"), i + 1 < args.count else { return nil }
    dup2(open(documents.appendingPathComponent("relay.log").path, O_WRONLY | O_CREAT | O_APPEND, 0o644), 2)
    return Lab(args[i + 1])
  }

  init(_ visit: String) {
    self.visit = visit
    page = ["fill": Lab.check, "on-demand": Lab.check + "&preset=on-demand"][visit] ?? "/client/viewer/index.html?preset=on-demand"
    super.init()
    note("visit \(visit)")
    paths.pathUpdateHandler = { [self] p in note("path \(p.status) \(p.availableInterfaces.map(\.name)) \(p.gateways)") }
    paths.start(queue: .main)
    let center = NotificationCenter.default
    center.addObserver(forName: UIApplication.didEnterBackgroundNotification, object: nil, queue: .main) { [self] _ in note("background") }
    center.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { [self] _ in note("active") }
    Timer.scheduledTimer(withTimeInterval: 0.5, repeats: true) { [self] _ in askIfAsked() }
  }

  func note(_ event: String) {
    if events.count < 200 { events.append("\(Int(Date().timeIntervalSince1970 * 1000)) \(event)") }
    try? JSONSerialization.data(withJSONObject: events).write(to: documents.appendingPathComponent("events.json"))
  }

  /// heights.js, the page's heights at each size it sends its view.
  func prepare(_ config: WKWebViewConfiguration) {
    let heights = try! String(contentsOf: Bundle.main.url(forResource: "heights", withExtension: "js")!, encoding: .utf8)
    config.userContentController.addUserScript(WKUserScript(source: heights, injectionTime: .atDocumentStart, forMainFrameOnly: true))
  }

  func noteInsets(_ when: String) {
    guard let view = webView else { return }
    let (safe, scroll) = (view.safeAreaInsets, view.scrollView.adjustedContentInset)
    note("\(when): web view \(view.bounds.width)x\(view.bounds.height) pt, safe area \(safe.top)+\(safe.bottom) pt, scroll inset \(scroll.top)+\(scroll.bottom) pt")
  }

  func write(_ name: String, _ page: Any) {
    noteInsets("result")
    let data = try! JSONSerialization.data(withJSONObject: ["page": page, "events": events], options: [.sortedKeys])
    try! data.write(to: documents.appendingPathComponent(name + ".json"), options: .atomic)
  }

  func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
    guard !finished else { return }
    finished = true
    self.webView = webView
    note("loaded \(webView.url?.absoluteString ?? "")")
    noteInsets("load")
    if visit == "fill" || visit == "on-demand" { return poll(Lab.result) { self.write(self.visit, $0) } }
    let drive = try! String(contentsOf: Bundle.main.url(forResource: "drive", withExtension: "js")!, encoding: .utf8)
    webView.evaluateJavaScript(drive)
    run(visit == "return" ? "before()" : "first()") { self.write(self.visit, $0) }
  }

  func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
    note("navigation failed: \(error)")
  }

  func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { note("content process terminated") }

  func askIfAsked() {
    let file = documents.appendingPathComponent("ask")
    guard webView != nil, let step = (try? String(contentsOf: file, encoding: .utf8))?.trimmingCharacters(in: .whitespacesAndNewlines),
      !step.isEmpty
    else { return }
    try? FileManager.default.removeItem(at: file)
    note("step \(step)")
    run(step == "after" ? "after()" : "ask(\(step))") { self.write("step-" + step, $0) }
  }

  /// Polls `read`, a JSON string or null, every half second until it is not null.
  func poll(_ read: String, _ done: @escaping (Any) -> Void) {
    webView!.evaluateJavaScript(read) { value, _ in
      guard let text = value as? String else {
        return DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self.poll(read, done) }
      }
      done((try? JSONSerialization.jsonObject(with: Data(text.utf8))) ?? text)
    }
  }

  /// `shellDrive.<call>` of drive.js, its result once it settles.
  func run(_ call: String, _ done: @escaping (Any) -> Void) {
    let slot = "__lab_" + call.filter { $0.isLetter || $0.isNumber }
    webView!.evaluateJavaScript(
      "shellDrive.\(call).then(r => globalThis.\(slot) = JSON.stringify(r), e => globalThis.\(slot) = JSON.stringify({error: String(e)})); 0")
    poll("globalThis.\(slot) ?? null", done)
  }
}
