// Apple's path monitor: one line per update, its status and each usable interface as name:type.
import Foundation
import Network

setvbuf(stdout, nil, _IOLBF, 0)
let monitor = NWPathMonitor()
monitor.pathUpdateHandler = { path in
    let interfaces = path.availableInterfaces.map { "\($0.name):\($0.type)" }.joined(separator: ",")
    print("\(path.status) \(interfaces)")
}
monitor.start(queue: DispatchQueue(label: "path-monitor"))
dispatchMain()
