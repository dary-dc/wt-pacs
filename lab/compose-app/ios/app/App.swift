// The app's Swift side: UniFFI's own Swift bindings behind the Compose app's Core, and the CAMetalLayer view the core
// paints into. docs/native/evidence/compose-app.md §The app, as built
import ComposeApp
import compose_app_core
import QuartzCore
import UIKit

final class SwiftCore: NSObject, Core {
    func open(url: String, cert: String, metadata: String, files: String) throws {
        try compose_app_core.open(url: url, certSha256: cert, metadata: metadata, files: files)
    }
    func show(index: Int32, reach: Int32) throws { try compose_app_core.show(index: UInt32(index), reach: UInt32(reach)) }
    func state() throws -> String { try compose_app_core.state() }
    func events(waitMs: Int32) throws -> String { try compose_app_core.events(waitMs: UInt32(waitMs)) }
    func paint(index: Int32, keep: String) throws -> String { try compose_app_core.paint(index: UInt32(index), keep: keep) }
    func sinceOpen() -> Double { compose_app_core.sinceOpen() }
}

/// A view whose layer is the CAMetalLayer the core's wgpu surface is made on, at the screen's pixels.
final class FrameView: UIView {
    override class var layerClass: AnyClass { CAMetalLayer.self }
    var attached = false

    override func layoutSubviews() {
        super.layoutSubviews()
        guard !attached, let screen = window?.screen, bounds.width > 0 else { return }
        let layer = self.layer as! CAMetalLayer
        layer.contentsScale = screen.scale
        let (width, height) = (UInt32(bounds.width * screen.scale), UInt32(bounds.height * screen.scale))
        layer.drawableSize = CGSize(width: Int(width), height: Int(height))
        do {
            try attachLayer(layer: UInt64(UInt(bitPattern: Unmanaged.passUnretained(layer).toOpaque())), width: width, height: height)
            attached = true
        } catch {
            NSLog("attach: \(error)")
        }
    }
}

final class SwiftSide: NSObject, AppleSide {
    let files: URL
    var view: FrameView?
    init(files: URL) { self.files = files }

    func makeView() -> UIView {
        let v = FrameView()
        view = v
        return v
    }
    func attached() -> Bool { DispatchQueue.main.sync { view?.attached ?? false } }
    func viewRect() -> String {
        DispatchQueue.main.sync {
            guard let v = view, let window = v.window else { return "null" }
            let at = v.convert(CGPoint.zero, to: window)
            let scale = window.screen.scale
            let drawable = (v.layer as! CAMetalLayer).drawableSize
            return "{\"x\":\(Int((at.x * scale).rounded())),\"y\":\(Int((at.y * scale).rounded())),"
                + "\"width\":\(v.bounds.width * scale),\"height\":\(v.bounds.height * scale),"
                + "\"drawable\":[\(drawable.width),\(drawable.height)],\"at\":[\(at.x),\(at.y)],\"scale\":\(scale),"
                + "\"screen\":\(screenRows(window))}"
        }
    }
    func read(name: String) -> String? { try? String(contentsOf: files.appendingPathComponent(name), encoding: .utf8) }
    func write(name: String, text: String) { try? text.write(to: files.appendingPathComponent(name), atomically: true, encoding: .utf8) }
}

/// The screen as UIKit gives it to this process, in points but `nativeBounds` (pixels); a compatibility size shows here.
func screenRows(_ window: UIWindow) -> String {
    let screen = window.screen
    let (b, n, f) = (screen.bounds.size, screen.nativeBounds.size, window.frame)
    return "{\"bounds\":[\(b.width),\(b.height)],\"nativeBounds\":[\(n.width),\(n.height)],\"scale\":\(screen.scale),"
        + "\"nativeScale\":\(screen.nativeScale),\"window\":[\(f.origin.x),\(f.origin.y),\(f.width),\(f.height)]}"
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?
    var side: SwiftSide?

    func application(_ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        let files = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        let side = SwiftSide(files: files)
        self.side = side
        let kind = UserDefaults.standard.string(forKey: "visit") ?? "plain"
        let window = UIWindow(frame: UIScreen.main.bounds)
        self.window = window
        if kind == "screen" {
            window.rootViewController = UIViewController()
            window.makeKeyAndVisible()
            DispatchQueue.main.async {
                side.write(name: "screen.json", text: screenRows(window))
                side.write(name: "done-screen.json", text: "{}")
            }
            return true
        }
        window.rootViewController = MainViewControllerKt.MainViewController(core: SwiftCore(), side: side, files: files.path, kind: kind)
        window.makeKeyAndVisible()
        return true
    }
}
