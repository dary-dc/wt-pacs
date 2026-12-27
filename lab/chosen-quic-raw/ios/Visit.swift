// One visit of docs/app/evidence/chosen-quic-raw.md over Network.framework's QUIC, its record in the app's Documents as
// <arm>.json, then done-<arm>.json.
import CryptoKit
import Foundation
import Network

let queue = DispatchQueue(label: "visit")
let dialSeconds = 30.0
let frameSeconds = 60.0

struct Server: Decodable {
    let port: UInt16
    let sha256: String
}

struct Plan: Decodable {
    let ip: String
    let count: Int
    let order: [Int]
    let servers: [String: Server]
}

struct SessionNote: Codable {
    var opened: Bool
    var state: String
    var port: UInt16
    var peerCertSha256: String
    var checked: Int

    enum CodingKeys: String, CodingKey {
        case opened, state, port, checked
        case peerCertSha256 = "peer_cert_sha256"
    }
}

struct FrameNote: Codable {
    let bytes: Int
    let sha256: String
}

struct Report: Codable {
    let arm: String
    var sessions: [SessionNote] = []
    var events: [String] = []
    var failures: [String] = []
    var refusals: [String] = []
    var frames: [String: FrameNote] = [:]
}

func hex(_ bytes: some Sequence<UInt8>) -> String { bytes.map { String(format: "%02x", $0) }.joined() }

/// Every field is touched on `queue` only.
final class Visit {
    var report: Report
    var checks: [String] = []
    var peerCert = ""
    let done = DispatchSemaphore(value: 0)
    var wanted = 0
    var inboundIds: [UInt64] = []
    var state = "setup"

    init(_ arm: String) { report = Report(arm: arm) }

    /// `[4B BE envelope_len][4B BE display_index][coded frame]`, docs/WIRE.md §The envelope; one frame a stream.
    func take(_ bytes: [UInt8]) {
        guard bytes.count >= 8 else { return report.failures.append("stream of \(bytes.count) bytes") }
        let envelopeLen = bytes[0..<4].reduce(0) { $0 << 8 | Int($1) }
        let index = bytes[4..<8].reduce(0) { $0 << 8 | Int($1) }
        if envelopeLen + 4 != bytes.count { report.failures.append("frame \(index): envelope_len \(envelopeLen), stream \(bytes.count)") }
        if report.frames[String(index)] != nil { report.events.append("frame \(index) arrived twice") }
        report.frames[String(index)] = FrameNote(bytes: bytes.count - 8, sha256: hex(SHA256.hash(data: bytes[8...])))
        if report.frames.count >= wanted { done.signal() }
    }
}

/// `[4B LE len][JSON]`, docs/WIRE.md §FoD messages.
func fod(_ json: String) -> Data {
    let body = Data(json.utf8)
    return withUnsafeBytes(of: UInt32(body.count).littleEndian) { Data($0) } + body
}

func fill(_ from: Int, _ to: Int) -> Data { fod("{\"op\":\"stream_frames\",\"from\":\(from),\"to\":\(to)}") }
func ask(_ frame: Int) -> Data { fod("{\"op\":\"request_frame\",\"frame\":\(frame)}") }

/// QUIC under `wt-pacs/1`, the server's leaf accepted only when its SHA-256 is `pin`: the system's trust is not asked.
func quic(pin: String, _ visit: Visit) -> NWParameters {
    let options = NWProtocolQUIC.Options(alpn: ["wt-pacs/1"])
    options.idleTimeout = 30_000
    options.initialMaxData = 256 << 20
    options.initialMaxStreamDataUnidirectional = 64 << 20
    options.initialMaxStreamDataBidirectionalLocal = 1 << 20
    options.initialMaxStreamsUnidirectional = 1000
    sec_protocol_options_set_verify_block(options.securityProtocolOptions, { _, trust, complete in
        complete(acceptsLeaf(trust, pin: pin, visit))
    }, queue)
    return NWParameters(quic: options)
}

/// Called on `queue` only.
func acceptsLeaf(_ trust: sec_trust_t, pin: String, _ visit: Visit) -> Bool {
    let chain = SecTrustCopyCertificateChain(sec_trust_copy_ref(trust).takeRetainedValue()) as? [SecCertificate] ?? []
    let leaf = chain.first.map { hex(SHA256.hash(data: SecCertificateCopyData($0) as Data)) } ?? ""
    visit.peerCert = leaf
    visit.checks.append(leaf)
    return leaf == pin
}

/// Reads one server stream to its end, then hands it to `visit`.
func drain(_ stream: NWConnection, _ visit: Visit, _ bytes: [UInt8] = []) {
    stream.receive(minimumIncompleteLength: 1, maximumLength: 1 << 20) { data, _, complete, error in
        let bytes = bytes + (data.map([UInt8].init) ?? [])
        if let error { visit.report.failures.append("stream: \(error)"); return stream.cancel() }
        if complete { visit.take(bytes); return stream.cancel() }
        drain(stream, visit, bytes)
    }
}

func readRefusals(_ control: NWConnection, _ visit: Visit) {
    control.receive(minimumIncompleteLength: 4, maximumLength: 4) { head, _, _, error in
        guard let head, error == nil, head.count == 4 else { return }
        let len = Int(head.withUnsafeBytes { $0.loadUnaligned(as: UInt32.self).littleEndian })
        control.receive(minimumIncompleteLength: len, maximumLength: len) { body, _, _, _ in
            visit.report.refusals.append(String(decoding: body ?? Data(), as: UTF8.self))
            readRefusals(control, visit)
        }
    }
}

func visit(_ arm: String, _ plan: Plan, _ dir: URL) {
    let visit = Visit(arm)
    let server = plan.servers["product"]!
    let pin = arm == "wrong-cert" ? plan.servers["other"]!.sha256 : server.sha256
    let asks = arm == "asks" ? plan.order.map(ask) : [fill(0, plan.count - 1)]
    visit.wanted = plan.count
    let group = NWConnectionGroup(with: NWMultiplexGroup(to: .hostPort(host: NWEndpoint.Host(plan.ip), port: NWEndpoint.Port(rawValue: server.port)!)),
                                  using: quic(pin: pin, visit))
    let opened = DispatchSemaphore(value: 0)
    var state = "setup"
    group.newConnectionHandler = { stream in
        stream.start(queue: queue)
        drain(stream, visit)
    }
    group.stateUpdateHandler = { new in
        state = "\(new)"
        visit.report.events.append("group: \(new)")
        switch new {
        case .ready: opened.signal()
        case .failed, .cancelled:
            opened.signal()
            visit.done.signal()
        default: break
        }
    }
    group.start(queue: queue)
    let dialled = opened.wait(timeout: .now() + dialSeconds) == .success
    var ready = false
    queue.sync {
        ready = dialled && state == "ready"
        visit.report.sessions.append(SessionNote(opened: ready, state: dialled ? state : "no answer in \(dialSeconds) s",
                                                 port: server.port, peerCertSha256: visit.peerCert, checked: visit.checks.count))
    }
    if ready && arm == "wrong-cert" { queue.sync { visit.report.events.append("a session opened under a wrong pin") } }
    // The server reads the first bidirectional stream: the group's own, if it gives it up. docs/app/evidence/chosen-quic-raw.md
    let extracted = ready && arm != "wrong-cert" ? group.extract() : nil
    let control: NWConnection? = extracted ?? (ready && arm != "wrong-cert" ? NWConnection(from: group) : nil)
    if let control {
        control.stateUpdateHandler = { new in
            let stream = control.metadata(definition: NWProtocolQUIC.definition) as? NWProtocolQUIC.Metadata
            visit.report.events.append("control (\(extracted == nil ? "a new stream" : "extracted")): \(new), stream \(stream.map { String($0.streamIdentifier) } ?? "?")")
        }
        control.start(queue: queue)
        readRefusals(control, visit)
        for message in asks {
            control.send(content: message, completion: .contentProcessed { error in
                if let error { visit.report.failures.append("send: \(error)") }
            })
        }
        if visit.done.wait(timeout: .now() + frameSeconds * Double(plan.count) / 8) == .timedOut {
            queue.sync { visit.report.events.append("carry: \(plan.count - visit.report.frames.count) frames not held") }
        }
    }
    group.cancel()
    write(visit, dir)
}

func write(_ visit: Visit, _ dir: URL) {
    queue.sync {
        let arm = visit.report.arm
        try? JSONEncoder().encode(visit.report).write(to: dir.appendingPathComponent("\(arm).json"))
        try? Data("{}".utf8).write(to: dir.appendingPathComponent("done-\(arm).json"))
    }
}

func streamId(_ connection: NWConnection) -> String {
    (connection.metadata(definition: NWProtocolQUIC.definition) as? NWProtocolQUIC.Metadata).map { String($0.streamIdentifier) } ?? "?"
}

/// One way of putting the fill on the connection's first bidirectional stream, the one the server reads; not counted.
///   probe-plain: an NWConnection alone; probe-group-send: the group's own send; probe-before-start: a stream from the
///   group before it starts; probe-extract-before-start: the group's extract() before it starts; probe-plain-then-group:
///   an NWConnection, then a group to the same server.
func probe(_ arm: String, _ plan: Plan, _ dir: URL) {
    let visit = Visit(arm)
    let server = plan.servers["product"]!
    let endpoint = NWEndpoint.hostPort(host: NWEndpoint.Host(plan.ip), port: NWEndpoint.Port(rawValue: server.port)!)
    let ask = fill(0, plan.count - 1)
    visit.wanted = plan.count
    let note = { (text: String) in queue.async { visit.report.events.append(text) } }
    let sent: NWConnection.SendCompletion = .contentProcessed { error in if let error { note("send: \(error)") } }
    func watch(_ connection: NWConnection, _ name: String) {
        connection.stateUpdateHandler = { state in note("\(name): \(state), stream \(streamId(connection))") }
    }
    var plain: NWConnection?
    var group: NWConnectionGroup?
    if arm == "probe-plain" || arm == "probe-plain-then-group" {
        let connection = NWConnection(to: endpoint, using: quic(pin: server.sha256, visit))
        watch(connection, "plain")
        connection.start(queue: queue)
        connection.send(content: ask, completion: sent)
        plain = connection
        Thread.sleep(forTimeInterval: 5)
    }
    if arm != "probe-plain" {
        let made = NWConnectionGroup(with: NWMultiplexGroup(to: endpoint), using: quic(pin: server.sha256, visit))
        made.newConnectionHandler = { stream in
            note("incoming stream \(streamId(stream))")
            stream.start(queue: queue)
            drain(stream, visit)
        }
        made.stateUpdateHandler = { state in
            note("group: \(state)")
            if case .ready = state, arm == "probe-group-send" {
                made.send(content: ask) { error in note("group send: \(error.map { "\($0)" } ?? "done")") }
            }
        }
        if arm == "probe-before-start" || arm == "probe-extract-before-start" {
            let early: NWConnection? = arm == "probe-before-start" ? NWConnection(from: made) : made.extract()
            if let early {
                watch(early, "early")
                early.start(queue: queue)
                early.send(content: ask, completion: sent)
            } else {
                note("no stream before the group starts")
            }
        }
        made.start(queue: queue)
        group = made
    }
    _ = visit.done.wait(timeout: .now() + 45)
    plain?.cancel()
    group?.cancel()
    write(visit, dir)
}
