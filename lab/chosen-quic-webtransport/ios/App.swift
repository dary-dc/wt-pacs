import SwiftUI

@main
struct ChosenQuicApp: App {
    private let arm = UserDefaults.standard.string(forKey: "visit") ?? "fill"

    init() {
        let arm = self.arm
        Task.detached {
            let dir = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
            guard let plan = try? JSONDecoder().decode(Plan.self, from: Data(contentsOf: dir.appendingPathComponent("visit.json"))) else {
                try? Data("{\"error\":\"no visit.json\"}".utf8).write(to: dir.appendingPathComponent("done-\(arm).json"))
                return
            }
            await visit(arm, plan, dir)
        }
    }

    var body: some Scene { WindowGroup { Text(arm) } }
}
