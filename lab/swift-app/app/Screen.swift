// The Compose trial's one screen in SwiftUI: black, and the CAMetalLayer view the core paints into, 960 device pixels
// square, 300 below the top. docs/native/evidence/swift-app.md §The app, as built
import QuartzCore
import SwiftUI
import UIKit

/// Device pixels painted, 1:1 with the frame's samples, so the paint compares with the reference to the code.
let SIDE = 960

/// Device pixels kept clear above the view, below the system's status bar, so the screenshot shows the view alone.
let CLEAR = 300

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
            try Core.attach(layer, width: width, height: height)
            attached = true
        } catch {
            NSLog("attach: \(error)")
        }
    }
}

/// What the visit reads from the screen and the app's files; the view is touched on the main thread only.
final class Side {
    let files = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
    weak var view: FrameView?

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
    func read(_ name: String) -> String? { try? String(contentsOf: files.appendingPathComponent(name), encoding: .utf8) }
    func write(_ name: String, _ text: String) { try? text.write(to: files.appendingPathComponent(name), atomically: true, encoding: .utf8) }
}

/// The screen as UIKit gives it to this process, in points but `nativeBounds` (pixels); a compatibility size shows here.
func screenRows(_ window: UIWindow) -> String {
    let screen = window.screen
    let (b, n, f) = (screen.bounds.size, screen.nativeBounds.size, window.frame)
    return "{\"bounds\":[\(b.width),\(b.height)],\"nativeBounds\":[\(n.width),\(n.height)],\"scale\":\(screen.scale),"
        + "\"nativeScale\":\(screen.nativeScale),\"window\":[\(f.origin.x),\(f.origin.y),\(f.width),\(f.height)]}"
}

struct Frame: UIViewRepresentable {
    let side: Side
    func makeUIView(context: Context) -> FrameView {
        let v = FrameView()
        side.view = v
        return v
    }
    func updateUIView(_ view: FrameView, context: Context) {}
}

struct Screen: View {
    let side: Side
    @Environment(\.displayScale) private var scale

    var body: some View {
        ZStack(alignment: .topLeading) {
            Color.black
            Frame(side: side)
                .frame(width: CGFloat(SIDE) / scale, height: CGFloat(SIDE) / scale)
                .padding(.top, CGFloat(CLEAR) / scale)
        }
        .ignoresSafeArea()
    }
}

@main
struct SwiftApp: App {
    private let side = Side()

    init() {
        let side = side
        Thread { Visit(side).run() }.start()
    }

    var body: some Scene {
        WindowGroup { Screen(side: side) }
    }
}
