// The Rust core's calls through wtpacs.h: the same calls the Compose app's Core interface names, none carrying a frame.
import QuartzCore

struct Failure: Error, CustomStringConvertible {
    let description: String
}

enum Core {
    /// One C call: its answer, or its failure's reason thrown.
    private static func call(_ c: (UnsafeMutablePointer<UnsafeMutablePointer<CChar>?>) -> Bool) throws -> String {
        var text: UnsafeMutablePointer<CChar>?
        let ok = c(&text)
        let answer = text.map { String(cString: $0) } ?? ""
        wtpacs_free(text)
        guard ok else { throw Failure(description: answer) }
        return answer
    }

    static func open(url: String, cert: String, metadata: String, files: String) throws {
        _ = try call { wtpacs_open(url, cert, metadata, files, $0) }
    }
    static func show(_ index: Int, reach: Int) throws { _ = try call { wtpacs_show(UInt32(index), UInt32(reach), $0) } }
    static func state() throws -> String { try call { wtpacs_state($0) } }
    static func events(waitMs: Int) throws -> String { try call { wtpacs_events(UInt32(waitMs), $0) } }
    static func paint(_ index: Int, keep: String) throws -> String { try call { wtpacs_paint(UInt32(index), keep, $0) } }
    static func sinceOpen() -> Double { wtpacs_since_open() }
    static func attach(_ layer: CAMetalLayer, width: UInt32, height: UInt32) throws {
        _ = try call { wtpacs_attach_layer(Unmanaged.passUnretained(layer).toOpaque(), width, height, $0) }
    }
}
