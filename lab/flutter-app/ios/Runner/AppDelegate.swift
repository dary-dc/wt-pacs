import Accelerate
import Flutter
import UIKit

/// The texture the Dart shows, painted here from the Rust library's RGBA.
@main
@objc class AppDelegate: FlutterAppDelegate, FlutterImplicitEngineDelegate {
  private var frame: FrameTexture?

  override func application(
    _ application: UIApplication,
    didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    return super.application(application, didFinishLaunchingWithOptions: launchOptions)
  }

  func didInitializeImplicitFlutterEngine(_ engineBridge: FlutterImplicitEngineBridge) {
    GeneratedPluginRegistrant.register(with: engineBridge.pluginRegistry)
    let app = engineBridge.applicationRegistrar
    let channel = FlutterMethodChannel(name: "frame", binaryMessenger: app.messenger())
    channel.setMethodCallHandler { [weak self] call, result in
      let args = call.arguments as? [String: Any]
      switch call.method {
      case "launch":
        let texture = FrameTexture(side: args?["side"] as? Int ?? 0, registry: app.textures())
        self?.frame = texture
        let files = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0].path
        result(["texture": texture.id, "visit": UserDefaults.standard.string(forKey: "visit") ?? "plain", "files": files])
      case "present":
        guard let rgba = args?["rgba"] as? FlutterStandardTypedData else { return result(nil) }
        self?.frame?.present(rgba.data)
        result(["thread": Thread.isMainThread ? "main" : (Thread.current.name ?? "unnamed")])
      default:
        result(FlutterMethodNotImplemented)
      }
    }
  }
}

/// One BGRA pixel buffer per paint, handed to the engine when it asks.
final class FrameTexture: NSObject, FlutterTexture {
  let side: Int
  private(set) var id: Int64 = 0
  private let registry: FlutterTextureRegistry
  private let lock = NSLock()
  private var buffer: CVPixelBuffer?

  init(side: Int, registry: FlutterTextureRegistry) {
    self.side = side
    self.registry = registry
    super.init()
    id = registry.register(self)
  }

  func copyPixelBuffer() -> Unmanaged<CVPixelBuffer>? {
    lock.lock()
    defer { lock.unlock() }
    return buffer.map { Unmanaged.passRetained($0) }
  }

  func present(_ rgba: Data) {
    let attributes = [kCVPixelBufferMetalCompatibilityKey: true, kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary
    var made: CVPixelBuffer?
    guard CVPixelBufferCreate(nil, side, side, kCVPixelFormatType_32BGRA, attributes, &made) == kCVReturnSuccess, let pixels = made else { return }
    CVPixelBufferLockBaseAddress(pixels, [])
    rgba.withUnsafeBytes { from in
      var source = vImage_Buffer(
        data: UnsafeMutableRawPointer(mutating: from.baseAddress!), height: vImagePixelCount(side), width: vImagePixelCount(side), rowBytes: side * 4)
      var target = vImage_Buffer(
        data: CVPixelBufferGetBaseAddress(pixels), height: vImagePixelCount(side), width: vImagePixelCount(side),
        rowBytes: CVPixelBufferGetBytesPerRow(pixels))
      let rgbaToBgra: [UInt8] = [2, 1, 0, 3]
      vImagePermuteChannels_ARGB8888(&source, &target, rgbaToBgra, vImage_Flags(kvImageNoFlags))
    }
    CVPixelBufferUnlockBaseAddress(pixels, [])
    lock.lock()
    buffer = pixels
    lock.unlock()
    registry.textureFrameAvailable(id)
  }
}
