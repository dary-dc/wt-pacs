// The Compose trial's plain visit (docs/native/evidence/compose-app.md §The visit) on one thread of its own: the plan is
// the core's, so the visit says which frame is shown and paints it once held; its rows in the app's files.
import Foundation

private let STEPS = 10

private func parse(_ text: String) throws -> Any { try JSONSerialization.jsonObject(with: Data(text.utf8), options: [.fragmentsAllowed]) }
private func text(_ value: Any) throws -> String { String(decoding: try JSONSerialization.data(withJSONObject: value), as: UTF8.self) }

final class Visit {
    private let side: Side
    private let started = Date()
    private var steps: [Any] = []
    private var shown: [[String: Any]] = []
    private var native: [Any] = []
    private var paints: [Any] = []
    private var errors: [Any] = []
    private var arrived: [Int: Any] = [:]
    private var opened = false
    private var view: Any = NSNull()

    init(_ side: Side) { self.side = side }

    private func now() -> Double { Date().timeIntervalSince(started) * 1000 }

    private func step(_ name: String, _ extra: [String: Any] = [:]) {
        steps.append(extra.merging(["name": name, "at": now()]) { _, new in new })
    }

    /// Waits for `test`, taking the core's events meanwhile once it is open.
    private func until(_ what: String, _ seconds: Double, _ test: () throws -> Bool) throws {
        let t = Date()
        while try !test() {
            if Date().timeIntervalSince(t) > seconds { throw Failure(description: "\(what): not within \(Int(seconds)) s") }
            if opened { try take(waitMs: 50) } else { Thread.sleep(forTimeInterval: 0.05) }
        }
    }

    private func take(waitMs: Int) throws {
        for case let o as [String: Any] in try parse(Core.events(waitMs: waitMs)) as? [Any] ?? [] {
            guard let frame = o["frame"] as? Int else {
                native.append(o)
                continue
            }
            if !native.contains(where: { ($0 as? [String: Any])?["collectThread"] != nil }) {
                native.append(["collectThread": o["thread"] ?? NSNull()])
            }
            arrived[frame] = o["exact"] ?? NSNull()
        }
    }

    private func state() throws -> [String: Any] { try parse(Core.state()) as? [String: Any] ?? [:] }

    private func paint(_ i: Int, keep: String) throws {
        var r = try parse(Core.paint(i, keep: keep)) as? [String: Any] ?? [:]
        if keep.isEmpty { r["display"] = nil }
        r["i"] = i
        paints.append(r)
        shown.append(["i": i, "exact": arrived[i] ?? NSNull(), "at": now()])
    }

    /// The frame shown is `i`; painted once the store holds it.
    private func show(_ i: Int, keep: String) throws {
        try Core.show(i, reach: 0)
        try until("frame \(i) held", 120) { try arrived[i] != nil && state()["held"] as? Bool == true }
        try paint(i, keep: keep)
    }

    func run() {
        var n = 0
        do {
            let visit = try parse(side.read("visit.json") ?? "null") as? [String: Any] ?? [:]
            guard let meta = visit["metadata"] as? [String: Any], let count = meta["frameCount"] as? Int,
                  let url = visit["url"] as? String, let cert = visit["cert"] as? String else { throw Failure(description: "no visit.json") }
            n = count
            let mid = n / 2
            try until("the view's surface", 60) { side.attached() }
            step("open")
            try Core.open(url: url, cert: cert, metadata: text(meta), files: side.files.path)
            opened = true
            try Core.show(0, reach: 0)
            try until("first frame", 120) { arrived[0] != nil }
            try paint(0, keep: "first")
            step("first", ["exact": arrived[0] ?? NSNull()])
            save(n)
            try until("fill", 600) {
                let s = try state()
                return (s["exact"] as? Int ?? 0) + (s["inexact"] as? Int ?? 0) == n
            }
            let s = try state()
            step("fill", ["fillMs": Core.sinceOpen(), "seen": ["exact": s["exact"] ?? NSNull(), "inexact": s["inexact"] ?? NSNull()]])
            try show(mid, keep: "jump")
            step("jump", ["i": mid, "lastShown": shown.last ?? NSNull()])
            for k in 1...STEPS { try show((mid + k) % n, keep: k == STEPS ? "scroll" : "") }
            step("scroll", ["i": (mid + STEPS) % n, "lastShown": shown.last ?? NSNull()])
            view = try parse(side.viewRect())
        } catch {
            errors.append(["scope": "visit", "reason": "\(error)"])
        }
        Thread.sleep(forTimeInterval: 0.3)
        save(n)
        side.write("done-plain.json", "{}")
    }

    private func save(_ n: Int) {
        let rows: [String: Any] = [
            "kind": "plain", "missing": [], "n": n, "dpr": 1, "side": SIDE, "steps": steps, "shown": shown, "native": native,
            "paints": paints, "errors": errors, "view": view, "done": now(),
        ]
        side.write("plain.json", (try? text(rows)) ?? "{}")
    }
}
