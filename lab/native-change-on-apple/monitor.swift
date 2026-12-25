// Apple's path monitors, the default one and one for each interface kind a runner's fake Ethernet may take: one line
// per update, the monitor's kind, its status and each usable interface as name:type.
import Foundation
import Network

setvbuf(stdout, nil, _IOLBF, 0)
let monitors: [(String, NWPathMonitor)] = [
    ("default", NWPathMonitor()),
    ("wiredEthernet", NWPathMonitor(requiredInterfaceType: .wiredEthernet)),
    ("other", NWPathMonitor(requiredInterfaceType: .other)),
]
let queue = DispatchQueue(label: "path-monitor")
for (kind, monitor) in monitors {
    monitor.pathUpdateHandler = { path in
        let interfaces = path.availableInterfaces.map { "\($0.name):\($0.type)" }.joined(separator: ",")
        print("\(kind) \(path.status) \(interfaces)")
    }
    monitor.start(queue: queue)
}
dispatchMain()
