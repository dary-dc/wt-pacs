// One visit of docs/app/evidence/chosen-quic-webtransport.md over web-transport-ffi's generated Swift, its record in the
// app's Documents as <arm>.json, then done-<arm>.json.
import CryptoKit
import Foundation

private let maxStreamBytes: UInt64 = 8 + 64 * 1024 * 1024

struct Plan: Decodable {
    let url: String
    let cert: String
    let count: Int
    let order: [Int]

    var pin: Data {
        Data(stride(from: 0, to: cert.count, by: 2).map { i in
            UInt8(cert.dropFirst(i).prefix(2), radix: 16)!
        })
    }
}

struct SessionNote: Codable {
    let opened: Bool
    var error: String?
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

actor Record {
    private(set) var report: Report

    init(_ arm: String) { report = Report(arm: arm) }

    func session(_ note: SessionNote) { report.sessions.append(note) }
    func event(_ text: String) { report.events.append(text) }
    func failure(_ text: String) { report.failures.append(text) }
    func refusal(_ text: String) { report.refusals.append(text) }

    /// `[4B BE envelope_len][4B BE display_index][coded frame]`, docs/WIRE.md §The envelope; one frame a stream.
    func take(_ stream: Data) {
        let bytes = [UInt8](stream)
        guard bytes.count >= 8 else { return report.failures.append("stream of \(bytes.count) bytes") }
        let envelopeLen = bytes[0..<4].reduce(0) { $0 << 8 | Int($1) }
        let index = bytes[4..<8].reduce(0) { $0 << 8 | Int($1) }
        if envelopeLen + 4 != bytes.count { report.failures.append("frame \(index): envelope_len \(envelopeLen), stream \(bytes.count)") }
        let digest = SHA256.hash(data: bytes[8...]).map { String(format: "%02x", $0) }.joined()
        if report.frames[String(index)] != nil { report.events.append("frame \(index) arrived twice") }
        report.frames[String(index)] = FrameNote(bytes: bytes.count - 8, sha256: digest)
    }
}

/// `[4B LE len][JSON]`, docs/WIRE.md §FoD messages.
func fod(_ json: String) -> Data {
    let body = Data(json.utf8)
    return withUnsafeBytes(of: UInt32(body.count).littleEndian) { Data($0) } + body
}

func fill(_ from: Int, _ to: Int) -> Data { fod("{\"op\":\"stream_frames\",\"from\":\(from),\"to\":\(to)}") }
func ask(_ frame: Int) -> Data { fod("{\"op\":\"request_frame\",\"frame\":\(frame)}") }

/// The session's one control stream (docs/WIRE.md: the client opens one), its refusals read as they come.
func control(_ session: Session, _ record: Record) async throws -> BiStream {
    let control = try await session.openBi()
    Task.detached {
        while true {
            guard let head = try? await control.recv.readExact(n: 4),
                  let body = try? await control.recv.readExact(n: UInt64(head.withUnsafeBytes { $0.loadUnaligned(as: UInt32.self).littleEndian }))
            else { return }
            await record.refusal(String(decoding: body, as: UTF8.self))
        }
    }
    return control
}

/// Sends `asks` and reads one media stream per frame of `wanted`, each as it comes.
func carry(_ session: Session, _ control: BiStream, _ asks: [Data], wanted: Int, _ record: Record) async throws {
    for message in asks { try await control.send.write(data: message) }
    try await withThrowingTaskGroup(of: Void.self) { group in
        for _ in 0..<wanted {
            let media = try await session.acceptUni()
            group.addTask { await record.take(try await media.readToEnd(limit: maxStreamBytes)) }
        }
        try await group.waitForAll()
    }
}

func visit(_ arm: String, _ plan: Plan, _ dir: URL) async {
    let record = Record(arm)
    var pin = plan.pin
    if arm == "wrong-pin" { pin[0] ^= 1 }
    do {
        let client = try Client(config: ClientConfig(serverCertificateHashes: [pin]))
        defer { try? client.close(code: 0, reason: "done") }
        let session: Session
        do {
            session = try await client.connect(url: plan.url)
            await record.session(SessionNote(opened: true))
        } catch {
            await record.session(SessionNote(opened: false, error: String(describing: error)))
            return await write(record, dir)
        }
        defer { session.close(code: 0, reason: "done") }
        switch arm {
        case "fill": try await carry(session, try await control(session, record), [fill(0, plan.count - 1)], wanted: plan.count, record)
        case "asks": try await carry(session, try await control(session, record), plan.order.map(ask), wanted: plan.count, record)
        default: await record.event("a session opened under a wrong pin")
        }
    } catch {
        await record.failure(String(describing: error))
    }
    await write(record, dir)
}

func write(_ record: Record, _ dir: URL) async {
    let report = await record.report
    try? JSONEncoder().encode(report).write(to: dir.appendingPathComponent("\(report.arm).json"))
    try? Data("{}".utf8).write(to: dir.appendingPathComponent("done-\(report.arm).json"))
}
