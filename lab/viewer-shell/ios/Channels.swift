// The `channels` visit: the app's messages to our worker by a scheme response kept open and by a loopback WebSocket, against
// evaluateJavaScript and the page's main thread: docs/app/evidence/port-to-worker.md; the lean visit's arms beside them:
// docs/app/evidence/leanest-link-on-the-iphone.md. Writes Documents/channels.json.
import Network
import QuartzCore
import WebKit

final class Channels {
  static var current: Channels?
  let webView: WKWebView
  let note: (String) -> Void
  let plan: [String: Any]
  let blocks: [[String: Any]]
  var streams: [String: WKURLSchemeTask] = [:]
  var next: WKURLSchemeTask?
  var eachQueue: [Data] = []
  let offMain = DispatchQueue(label: "channels.offmain")
  var listener: NWListener?
  var socket: NWConnection?
  var listening = false
  var sends: [[Any]] = []
  var pings: [[Any]] = []
  var pingSent: [Int: Double] = [:]
  var socketPings: [[Any]] = []
  var socketPingSent: [Int: Double] = [:]
  var notes: [String] = []
  var ready: Any = NSNull()

  init(_ webView: WKWebView, note: @escaping (String) -> Void) {
    self.webView = webView
    self.note = note
    let data = try! Data(contentsOf: site.appendingPathComponent("channels/schedule.json"))
    plan = try! JSONSerialization.jsonObject(with: data) as! [String: Any]
    blocks = plan["blocks"] as! [[String: Any]]
    Channels.current = self
  }

  static func millis() -> Double { CACurrentMediaTime() * 1000 }

  func log(_ event: String) {
    notes.append(event)
    note(event)
  }

  func start() {
    listen { port in
      let open = self.plan["lean"] as? Bool == true ? "channelsLean()" : "channelsStream(\(port))"
      self.webView.evaluateJavaScript(open, completionHandler: nil)
      self.whenSet("__channelsReady") { ready in
        self.ready = ready
        self.log("ready")
        self.ping(0) { self.block(0) { self.ping(0) { self.collect() } } }
      }
    }
  }

  /// A WebSocket listener on 127.0.0.1, any port; `then` gets the port, or 0 when it was refused (the refusal logged).
  func listen(_ then: @escaping (UInt16) -> Void) {
    let ws = NWProtocolWebSocket.Options()
    ws.maximumMessageSize = 8 << 20
    let params = NWParameters.tcp
    params.defaultProtocolStack.applicationProtocols.insert(ws, at: 0)
    params.requiredLocalEndpoint = .hostPort(host: .ipv4(.loopback), port: .any)
    let listener: NWListener
    do { listener = try NWListener(using: params) } catch { log("listener: \(error)"); return then(0) }
    listener.newConnectionHandler = { connection in
      self.log("socket accepted")
      self.socket = connection
      connection.stateUpdateHandler = { state in self.log("socket \(state)") }
      connection.start(queue: .main)
      self.receive(connection)
    }
    listener.stateUpdateHandler = { state in
      self.log("listener \(state)")
      guard !self.listening else { return }
      switch state {
      case .ready: self.listening = true; then(listener.port!.rawValue)
      case .failed: self.listening = true; then(0)
      default: break
      }
    }
    listener.start(queue: .main)
    self.listener = listener
  }

  /// The worker's pongs on the socket, text `pong <seq> <worker ms>`.
  func receive(_ connection: NWConnection) {
    connection.receiveMessage { data, _, _, error in
      let now = Channels.millis()
      if let error { return self.log("socket receive: \(error)") }
      let words = data.flatMap { String(data: $0, encoding: .utf8) }?.split(separator: " ") ?? []
      if words.count == 3, let seq = Int(words[1]), let tw = Double(words[2]) {
        self.socketPings.append([self.socketPingSent[seq] ?? NSNull(), tw, now])
      }
      self.receive(connection)
    }
  }

  /// `/channels/stream?arm=` is kept open and written to; `/channels/next` is answered with the next message, whole;
  /// `/channels/pong` is the worker's answer to a ping on the `scheme-worker` stream.
  func scheme(_ task: WKURLSchemeTask, _ url: URL) {
    let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems ?? []
    let value = { (name: String) in items.first { $0.name == name }?.value }
    if url.path.hasSuffix("/next") { next = task; return answerNext() }
    let fields = headers.merging(["Content-Type": "application/octet-stream", "Cache-Control": "no-store"]) { $1 }
    task.didReceive(HTTPURLResponse(url: url, statusCode: url.path.hasSuffix("/stream") ? 200 : 204, httpVersion: "HTTP/1.1", headerFields: fields)!)
    if url.path.hasSuffix("/stream") { streams[value("arm") ?? "scheme-worker"] = task; return }
    let now = Channels.millis()
    if let seq = value("seq").flatMap(Int.init), let tw = value("tw").flatMap(Double.init) {
      pings.append([pingSent[seq] ?? NSNull(), tw, now])
    }
    task.didFinish()
  }

  func stopped(_ task: WKURLSchemeTask) {
    for (arm, t) in streams where t === task { streams[arm] = nil; note("\(arm) stream stopped by the page") }
    if next === task { next = nil }
  }

  func answerNext() {
    guard let task = next, !eachQueue.isEmpty else { return }
    next = nil
    let body = eachQueue.removeFirst()
    let fields = headers.merging(["Content-Type": "application/octet-stream", "Cache-Control": "no-store", "Content-Length": String(body.count)]) { $1 }
    task.didReceive(HTTPURLResponse(url: task.request.url!, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: fields)!)
    task.didReceive(body)
    task.didFinish()
  }

  /// The `scheme-pieces` arm's didReceive size, bytes.
  static let piece = 64 << 10

  /// u32 little-endian length, a kind byte (0 a message, 1 a ping), the body: worker.js reads it.
  static func framed(_ kind: UInt8, _ body: Data) -> Data {
    var head = Data()
    withUnsafeBytes(of: UInt32(body.count).littleEndian) { head.append(contentsOf: $0) }
    head.append(kind)
    return head + body
  }

  func push(_ kind: UInt8, _ body: Data, arm: String = "scheme-worker") { streams[arm]?.didReceive(Channels.framed(kind, body)) }

  func pushPieces(_ body: Data) {
    let framed = Channels.framed(0, body)
    for start in stride(from: 0, to: framed.count, by: Channels.piece) { streams["scheme-pieces"]?.didReceive(framed.subdata(in: start..<min(start + Channels.piece, framed.count))) }
  }

  /// didReceive from a queue of the app's own: WebKit runs it on the app's main run loop and waits (the page's §Source).
  func pushOffMain(_ body: Data) {
    let framed = Channels.framed(0, body)
    offMain.async { self.streams["scheme-offmain"]?.didReceive(framed) }
  }

  /// One frame, one binary WebSocket message.
  func pushSocket(_ kind: UInt8, _ body: Data) {
    let binary = NWConnection.ContentContext(identifier: "frame", metadata: [NWProtocolWebSocket.Metadata(opcode: .binary)])
    socket?.send(content: Channels.framed(kind, body), contentContext: binary, isComplete: true, completion: .idempotent)
  }

  func ping(_ i: Int, _ next: @escaping () -> Void) {
    if i == plan["pings"] as! Int { return DispatchQueue.main.asyncAfter(deadline: .now() + 0.2, execute: next) }
    let seq = pingSent.count
    var body = Data()
    withUnsafeBytes(of: UInt32(seq).littleEndian) { body.append(contentsOf: $0) }
    pingSent[seq] = Channels.millis()
    push(1, body)
    socketPingSent[seq] = Channels.millis()
    pushSocket(1, body)
    DispatchQueue.main.asyncAfter(deadline: .now() + 0.05) { self.ping(i + 1, next) }
  }

  func block(_ k: Int, _ next: @escaping () -> Void) {
    if k == blocks.count { return next() }
    let b = blocks[k]
    webView.evaluateJavaScript("setLoad('\(b["load"] as! String)')") { _, _ in self.send(b, 0) { self.block(k + 1, next) } }
  }

  func send(_ b: [String: Any], _ seq: Int, _ next: @escaping () -> Void) {
    let ms = { (key: String) in Double(self.plan[key] as! Int) / 1000 }
    if seq == plan["messages"] as! Int { return DispatchQueue.main.asyncAfter(deadline: .now() + ms("tailMs"), execute: next) }
    let block = b["block"] as! Int
    let bytes = Channels.message(block, seq, b["bytes"] as! Int)
    let arm = b["arm"] as! String
    let text = arm == "eval-main" ? bytes.base64EncodedString() : ""
    sends.append([block, seq, Channels.millis()])
    switch arm {
    case "scheme-pieces": pushPieces(bytes)
    case "scheme-offmain": pushOffMain(bytes)
    case "scheme-each": eachQueue.append(bytes); answerNext()
    case "socket-worker": pushSocket(0, bytes)
    case "eval-main": webView.callAsyncJavaScript("deliver(text)", arguments: ["text": text], in: nil, in: .page, completionHandler: nil)
    default: push(0, bytes, arm: arm)
    }
    DispatchQueue.main.asyncAfter(deadline: .now() + ms("gapMs")) { self.send(b, seq + 1, next) }
  }

  func collect() {
    webView.evaluateJavaScript("setLoad('idle'); channelsCollect()", completionHandler: nil)
    whenSet("__channels") { page in
      write("channels", ["system": "ios", "ready": self.ready, "plan": self.plan, "sends": self.sends, "pings": self.pings,
                        "socketPings": self.socketPings, "notes": self.notes, "page": page])
    }
  }

  func whenSet(_ name: String, _ then: @escaping (Any) -> Void) { Channels.whenSet(webView, name, then) }

  /// Polls `globalThis[name]`, a JSON string the page sets, every half second.
  static func whenSet(_ webView: WKWebView, _ name: String, _ then: @escaping (Any) -> Void) {
    webView.evaluateJavaScript("globalThis.\(name) ?? null") { value, _ in
      if value is String { return then(parsed(value)) }
      DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { whenSet(webView, name, then) }
    }
  }

  /// Block and sequence as little-endian u32, then byte i = (i + 7 block + 13 seq) mod 256: worker.js checks it.
  static func message(_ block: Int, _ seq: Int, _ size: Int) -> Data {
    var bytes = [UInt8](repeating: 0, count: size)
    for i in 0..<size {
      bytes[i] = i < 4 ? UInt8(truncatingIfNeeded: block >> (8 * i))
        : i < 8 ? UInt8(truncatingIfNeeded: seq >> (8 * (i - 4))) : UInt8(truncatingIfNeeded: i + 7 * block + 13 * seq)
    }
    return Data(bytes)
  }
}
