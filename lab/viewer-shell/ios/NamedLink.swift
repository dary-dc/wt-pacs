// The page's link to the relay over iOS 27's named buffer: one ring shared once, each message the relay sends written
// into its free slots, the page told by a script message and freeing the slot by its answer.
// docs/app/evidence/iphone-named-buffer-link.md §The link
import UIKit
import WebKit

final class NamedLink: NSObject, WKScriptMessageHandler, URLSessionWebSocketDelegate {
  /// Page-aligned, as the next WebKit train shares only page-aligned spans: iphone-named-buffer-link.md §The link.
  static let slotBytes = 1 << 20
  static var current: NamedLink?

  enum Item {
    case bytes(dial: Int, Data)
    case text(dial: Int, String)
  }

  let slots: Int
  let readOnly: UnsafeMutableRawPointer
  let writable: UnsafeMutableRawPointer
  /// `notice`: the mutant, a slot free again once the page is told of it rather than when the page answers.
  let freeAt = launchArgument("mutant") == "notice" ? "notice" : "answer"
  weak var webView: WKWebView?
  var free: [Int]
  var queue: [Item] = []
  var socket: URLSessionWebSocketTask?
  var dial = 0
  var reading = false
  var waitingForSlot = false
  var counts = ["messages": 0, "bytes": 0, "slotWrites": 0, "texts": 0, "fullWaits": 0, "maxOwed": 0, "overwrites": 0]
  var owed = Set<Int>()

  /// Offered when the system has `addBuffer:name:contentWorld:` (iOS 27), called by its selector so one build runs on 26.
  static func offer(to controller: WKUserContentController, slots: Int) -> NamedLink? {
    let selector = NSSelectorFromString("addBuffer:name:contentWorld:")
    guard controller.responds(to: selector) else { return nil }
    typealias AddBuffer = @convention(c) (AnyObject, Selector, NSData, NSString, WKContentWorld) -> Void
    let add = unsafeBitCast(controller.method(for: selector), to: AddBuffer.self)
    let link = NamedLink(slots: slots)
    add(controller, selector, NSData(bytesNoCopy: link.readOnly, length: slots * slotBytes, freeWhenDone: false), "ring", .page)
    for k in 0..<slots {
      add(controller, selector, NSData(bytesNoCopy: link.readOnly + k * slotBytes, length: slotBytes, freeWhenDone: false), "ring\(k)" as NSString, .page)
    }
    controller.add(link, contentWorld: .page, name: "link")
    current = link
    return link
  }

  init(slots: Int) {
    self.slots = slots
    let size = slots * NamedLink.slotBytes
    let fd = open(NSTemporaryDirectory() + "ring.bin", O_RDWR | O_CREAT | O_TRUNC, 0o600)
    ftruncate(fd, off_t(size))
    writable = mmap(nil, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0)!
    readOnly = mmap(nil, size, PROT_READ, MAP_SHARED, fd, 0)!
    close(fd)
    free = Array((0..<slots).reversed())
  }

  var report: [String: Any] {
    ["counts": counts, "slots": slots, "slotBytes": NamedLink.slotBytes, "freeAt": freeAt,
     "pageAligned": Int(bitPattern: readOnly) % Int(getpagesize()) == 0]
  }

  func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
    guard let m = message.body as? [String: Any], let op = m["op"] as? String else { return }
    switch op {
    case "dial": connect(m["d"] as! Int, m["url"] as! String)
    case "up":
      guard m["d"] as? Int == dial, let text = m["text"] as? String else { return }
      if text.hasPrefix("{\"link\":\"close\"") { shut() } else { socket?.send(.string(text)) { _ in } }
    case "free":
      let slot = m["slot"] as! Int
      owed.remove(slot)
      if freeAt == "answer" { free.append(slot) }
      pump()
    default: break
    }
  }

  /// A new dial replaces the last: what the last had not yet handed the page is dropped, as a closed socket's would be.
  func connect(_ d: Int, _ url: String) {
    shut()
    dial = d
    queue.removeAll()
    let query = url.firstIndex(of: "?").map { "&" + url[url.index(after: $0)...] } ?? ""
    let session = URLSession(configuration: .ephemeral, delegate: self, delegateQueue: .main)
    let task = session.webSocketTask(with: URL(string: Carrier.relay + query)!)
    task.maximumMessageSize = 64 << 20
    socket = task
    task.resume()
    read()
  }

  func shut() {
    socket?.cancel(with: .normalClosure, reason: nil)
    socket = nil
  }

  func urlSession(_ session: URLSession, webSocketTask: URLSessionWebSocketTask, didOpenWithProtocol protocol: String?) {
    guard webSocketTask === socket else { return }
    queue.append(.text(dial: dial, "{\"link\":\"open\"}"))
    pump()
  }

  /// One message at a time, and none while any of the last is not yet in the ring: a full ring stops the read.
  func read() {
    guard let task = socket, !reading, queue.isEmpty else { return }
    reading = true
    task.receive { result in
      DispatchQueue.main.async {
        self.reading = false
        guard task === self.socket else { return self.read() }
        switch result {
        case .success(.data(let data)):
          self.counts["messages"]! += 1
          self.counts["bytes"]! += data.count
          for at in stride(from: 0, to: data.count, by: NamedLink.slotBytes) {
            self.queue.append(.bytes(dial: self.dial, data.subdata(in: at..<min(at + NamedLink.slotBytes, data.count))))
          }
        case .success(.string(let s)): self.queue.append(.text(dial: self.dial, s))
        case .success: break
        case .failure(let e):
          let code = task.closeCode.rawValue
          let reason = task.closeReason.flatMap { String(data: $0, encoding: .utf8) } ?? "\(e)"
          let close = try! JSONSerialization.data(withJSONObject: ["link": "close", "code": code == 0 ? 1006 : code, "reason": reason])
          self.queue.append(.text(dial: self.dial, String(data: close, encoding: .utf8)!))
          self.socket = nil
        }
        self.pump()
      }
    }
  }

  /// Hands the page what is queued, in order; a part with no free slot waits for the page's answer.
  func pump() {
    while let item = queue.first {
      switch item {
      case .text(let d, let text):
        counts["texts"]! += 1
        tell(["d": d, "text": text])
      case .bytes(let d, let part):
        guard let slot = free.popLast() else {
          if !waitingForSlot { counts["fullWaits"]! += 1 }
          waitingForSlot = true
          return
        }
        waitingForSlot = false
        if owed.contains(slot) { counts["overwrites"]! += 1 }
        part.withUnsafeBytes { _ = memcpy(writable + slot * NamedLink.slotBytes, $0.baseAddress!, part.count) }
        counts["slotWrites"]! += 1
        owed.insert(slot)
        counts["maxOwed"] = max(counts["maxOwed"]!, owed.count)
        tell(["d": d, "slot": slot, "n": part.count])
        if freeAt == "notice" { free.insert(slot, at: 0) }
      }
      queue.removeFirst()
    }
    read()
  }

  func tell(_ m: [String: Any]) {
    webView?.callAsyncJavaScript("__namedLink(m)", arguments: ["m": m], in: nil, in: .page, completionHandler: nil)
  }
}
