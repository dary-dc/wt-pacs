import SwiftUI

@main
struct ChosenQuicRawApp: App {
    private let arm = UserDefaults.standard.string(forKey: "visit") ?? "fill"

    init() {
        let arm = self.arm
        Thread {
            let dir = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
            guard let plan = try? JSONDecoder().decode(Plan.self, from: Data(contentsOf: dir.appendingPathComponent("visit.json"))) else {
                try? Data("{\"error\":\"no visit.json\"}".utf8).write(to: dir.appendingPathComponent("done-\(arm).json"))
                return
            }
            if arm.hasPrefix("probe-") {
                probe(arm, plan, dir)
            } else if arm.hasPrefix("connection-") {
                if #available(iOS 26.0, *) { connectionVisit(arm, plan, dir) } else {
                    try? Data("{\"error\":\"NetworkConnection needs iOS 26\"}".utf8).write(to: dir.appendingPathComponent("done-\(arm).json"))
                }
            } else {
                visit(arm, plan, dir)
            }
        }.start()
    }

    var body: some Scene { WindowGroup { Text(arm) } }
}
