// The visit of Visit.swift on iOS 26's NetworkConnection: the control stream from openStream, every server stream from
// inboundStreams, the same check and pin. docs/app/evidence/chosen-quic-raw.md §Amended for NetworkConnection
import Foundation
import Network

@available(iOS 26.0, *)
func quicStack(pin: String, _ visit: Visit) -> QUIC {
    QUIC(alpn: ["wt-pacs/1"])
        .tls.certificateValidator { _, trust in queue.sync { acceptsLeaf(trust, pin: pin, visit) } }
        .idleTimeout(30_000)
        .initialMaxData(256 << 20)
        .initialMaxStreamDataUnidirectional(64 << 20)
        .initialMaxStreamDataBidirectionalLocal(1 << 20)
        .initialMaxUnidirectionalStreams(1000)
}

/// One envelope a stream, docs/WIRE.md §The envelope: its length first, so the stream's end is not needed.
@available(iOS 26.0, *)
func readFrame(_ stream: QUIC.Stream<QUICStream>) async throws -> [UInt8] {
    let head = [UInt8](try await stream.receive(exactly: 4).content)
    let envelopeLen = head.reduce(0) { $0 << 8 | Int($1) }
    return head + [UInt8](try await stream.receive(exactly: envelopeLen).content)
}

@available(iOS 26.0, *)
func readRefusals(_ control: QUIC.Stream<QUICStream>, _ visit: Visit) async {
    while let head = try? await control.receive(exactly: 4).content {
        let len = Int(head.withUnsafeBytes { $0.loadUnaligned(as: UInt32.self).littleEndian })
        guard let body = try? await control.receive(exactly: len).content else { return }
        queue.sync { visit.report.refusals.append(String(decoding: body, as: UTF8.self)) }
    }
}

@available(iOS 26.0, *)
func connectionVisit(_ arm: String, _ plan: Plan, _ dir: URL) {
    let visit = Visit(arm)
    let server = plan.servers["product"]!
    let wrongCert = arm == "connection-wrong-cert"
    let pin = wrongCert ? plan.servers["other"]!.sha256 : server.sha256
    let asks = arm == "connection-asks" ? plan.order.map(ask) : [fill(0, plan.count - 1)]
    visit.wanted = plan.count
    let note = { (text: String) in queue.sync { visit.report.events.append(text) } }
    let opened = DispatchSemaphore(value: 0)
    let endpoint = NWEndpoint.hostPort(host: NWEndpoint.Host(plan.ip), port: NWEndpoint.Port(rawValue: server.port)!)
    let connection = NetworkConnection(to: endpoint) { quicStack(pin: pin, visit) }
    connection.onStateUpdate { _, new in
        queue.sync { visit.state = "\(new)" }
        note("connection: \(new)")
        switch new {
        case .ready: opened.signal()
        case .failed, .cancelled:
            opened.signal()
            visit.done.signal()
        default: break
        }
    }
    // Registered before anything is sent, so no server stream can arrive unheard; it also starts the connection.
    let inbound = Task {
        do {
            try await connection.inboundStreams { stream in
                let id = stream.streamID
                do {
                    let bytes = try await readFrame(stream)
                    queue.sync { visit.inboundIds.append(id); visit.take(bytes) }
                } catch {
                    queue.sync { visit.report.failures.append("stream \(id): \(error)") }
                }
            }
        } catch {
            note("inboundStreams: \(error)")
        }
    }
    let dialled = opened.wait(timeout: .now() + dialSeconds) == .success
    var ready = false
    queue.sync {
        ready = dialled && visit.state == "ready"
        visit.report.sessions.append(SessionNote(opened: ready, state: dialled ? visit.state : "no answer in \(dialSeconds) s",
                                                 port: server.port, peerCertSha256: visit.peerCert, checked: visit.checks.count))
    }
    if ready && wrongCert { note("a session opened under a wrong pin") }
    var control: Task<Void, Never>?
    if ready && !wrongCert {
        control = Task {
            do {
                let stream = try await connection.openStream(directionality: .bidirectional)
                note("control (openStream): stream \(stream.streamID)")
                for message in asks { try await stream.send(message) }
                await readRefusals(stream, visit)
            } catch {
                queue.sync { visit.report.failures.append("control: \(error)") }
            }
        }
        if visit.done.wait(timeout: .now() + frameSeconds * Double(plan.count) / 8) == .timedOut {
            queue.sync { visit.report.events.append("carry: \(plan.count - visit.report.frames.count) frames not held") }
        }
    }
    control?.cancel()
    inbound.cancel()
    queue.sync { visit.report.events.append("inbound streams: \(visit.inboundIds.map(String.init).joined(separator: " "))") }
    write(visit, dir)
}
