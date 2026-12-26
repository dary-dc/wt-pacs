# Inside a native app: every way between the app's language, our core and the screen

*Written 2026-12-25 by one session. **Read and theory: nothing was built or run for this page.** The routes are the
four with no web view and our core in Rust or C: Kotlin with Compose (N-co on Android), Swift with SwiftUI or UIKit,
full Rust (N-ru), Kotlin Multiplatform (N-co on iOS). Labels: **source** (a vendor's or a project's words, quoted, C-n
below), **read** (our code, at the path named), **theory** (reasoned, not checked); no figure here is measured. Short
names as in [`routes-without-a-link.md`](routes-without-a-link.md) (*RL*): *WA* [`ways-into-an-app.md`](ways-into-an-app.md),
*FR* [`features-by-route.md`](features-by-route.md), *RR* [`resources-by-route.md`](resources-by-route.md). What those
hold is cited, not repeated: the routes' screens and versions (*WA* §5.9–5.11), the page's channels (*RL* §7), each
need's native counterpart (*FR* §5).*

**Decides:** nothing alone. It fills the native routes' cells of the channel table the joined page builds: which
channel each route uses between the app's language and our core, and between our core and the screen, what each costs
in copies and threads, and what it binds us to.

## The answer

1. **No frame needs to cross into Kotlin or Swift on any of the four routes.** The trial's interface carries an index,
   a JSON string of state or events, and a window's address; the frames stay in Rust from the socket to the GPU (*read*,
   `lab/compose-app/core/src/lib.rs`: `show(index, reach)`, `state()`, `events(wait_ms)`, `paint(index, keep)`). So the
   language channel's per-byte cost (JNI's arrays, UniFFI's buffers) applies to gestures and states, not to pictures.
2. **The language channel is a call in one process, and it has a cheap and a dear form on Android.** UniFFI's Kotlin
   rides on JNA, whose interface mapping is "an order of magnitude (~10X) greater time than equivalent custom JNI"
   (C13); UniFFI switched to JNA's direct mapping in 0.30 (C10), which "can provide performance near that of custom JNI"
   (C13). On iOS, Swift calls the C ABI directly (C19). No figure for either is ours (**not measured**).
3. **The screen is never gray.** Every surface a phone shows accepts only colour formats: `CAMetalLayer` "must use one
   of … bgra8Unorm, bgra8Unorm_srgb, rgba16Float, rgb10a2Unorm, bgr10a2Unorm, bgra10_xr …" (C23); wgpu maps no
   single-channel format to a surface on Vulkan or Metal (C16). A 12- or 16-bit gray sample lives in a **texture**, and
   the window and level is a shader writing 8- or 10-bit colour. That is what our painter already does: an `R16Uint`
   texture in, `Rgba8Unorm` or `Bgra8Unorm` out (*read*, `client/native/src/paint.rs:193`, `window.rs:370`).
4. **`R16Uint` is the one 16-bit gray texture both systems promise.** Android's Vulkan baseline requires
   `SAMPLED_IMAGE` for `R16_UINT` and nothing for `R16_UNORM` (C6); wgpu's `R16Unorm` needs a feature that Vulkan grants
   only with storage support (C15). Metal's `r16Unorm` is "All" from Apple4, filter, write, colour, MSAA and blend on Apple2 and Apple3 (C22; *corrected 2026-12-25*: this said Apple3). Our painter's choice is the portable
   one (*read*); a normalised form would be filterable but is not promised on Android (*theory*).
5. **No phone's hardware decoder decodes our lossless codec.** Android's media formats list no JPEG 2000 (C8); Apple's
   ImageIO decoding JPEG 2000 on current iOS is **not confirmed**, HTJ2K **not found** (C26). The hardware AV1 decoders
   (Android 14 handhelds must have AV1, C9; iPhone from A17 Pro, C27) give 4:2:0 YCbCr, 8 or 10 bits (C7, C28), which the
   core can read on both (C7, C29) but which is not our 12–16-bit gray lossy payload (*theory*, `docs/av1/payload-format.md`).
   So decode stays software on every route, as *RL* §3 has it ("no SIMD on Arm", *read* there).
6. **What is written again is the same on the four routes** (§4): the screens in the app's language, and the planner
   if the browser's is kept in step; network, decode, cache and paint are `client/native` already. The routes differ
   in the number of bindings: Kotlin alone one (UniFFI or JNI), Swift alone one (C ABI or UniFFI), Kotlin Multiplatform
   two to one C ABI (cinterop for iOS, JNI or JNA for Android, C32 *theory*), full Rust none.

## 1. App language to core and back

Columns: **who** starts it; **dir** app → core ↓, core → app ↑; **as** binary or text; **wait** a call that returns,
or an event; **threads**; **copies** of a byte array from the source side's buffer to the other side's, *theory* unless
named; **frame** whether it could carry a decoded frame at 60 Hz without the app's language touching each byte;
**from** the oldest system; **state**; **ours** what our code writes each side.

| channel | who, dir | as | wait | threads | copies | frame | from | state | ours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **JNI**, array by `Get<Type>ArrayRegion` | Kotlin ↓, or Rust reading a Kotlin array | binary | a call | the caller's; a native thread must be attached: "Until a thread is attached, it has no JNIEnv, and cannot make JNI calls" (C1) | 1: "Doesn't require pinning or extra data copies" beyond the one (C1) | yes, at one copy a frame | every API ("All JNI 1.6 features are supported", C1) | stable | Rust: `extern "system" fn Java_…` (as `lab/compose-app/core/src/android.rs`); Kotlin: `external fun` (C33) |
| **JNI**, `Get<Type>ArrayElements` | as above | binary | a call | as above | 1 on ART: ``if (...IsMovableObject(array)) { *is_copy = JNI_TRUE; ... memcpy`` (C2, ART's source); "You must `Release` every array you `Get`" (C1) | as above | every API | stable | as above |
| **JNI**, `GetPrimitiveArrayCritical` | as above | binary | a call; the collector is held off while held | as above | 0: ART sets `*is_copy = JNI_FALSE` and blocks the moving GC (C2) | yes, if held briefly | every API | stable | as above |
| **JNI**, direct `ByteBuffer` (`NewDirectByteBuffer`, `GetDirectBufferAddress`) | either | binary | a call, then shared memory | any attached thread | 0: "can always be accessed directly from native code … accessing the data from managed code can be very slow" (C1) | yes | every API | stable; jni-rs: "Caller must ensure the lifetime of `data` extends to all uses of the returned `ByteBuffer`" (C12) | Rust: one allocation it owns; Kotlin: a `ByteBuffer` |
| **`@FastNative`**, **`@CriticalNative`** | Kotlin ↓ | numbers only for Critical: "do not use managed objects … must exclude the `JNIEnv` and `jclass` parameters" (C1) | a call; "Do not use these annotations for long-running methods" (C1) | the caller's | — (no arrays for Critical) | no (Critical); a direct buffer's address can cross as a number (*theory*) | "CTS-tested public API in Android 14"; "ignored on Android 7-"; `RegisterNatives` "strictly required" on 8–11 (C1) | stable from 14 | Kotlin: the annotation on a static `external fun`; Rust: registration |
| **JNI callback** from a Rust thread (`AttachCurrentThread`, then `Call…Method`) | Rust ↑ | any | a call into Kotlin on Rust's thread | Rust's, attached: "Attaching a natively-created thread causes a `java.lang.Thread` object to be constructed"; must "call `DetachCurrentThread()` before they exit" (C1); local refs "never automatically free[d] … until the thread detaches" (C1) | per argument as above | as above | every API | stable; jni-rs: re-attach "is cheap since it will only need to check thread local storage" (C12); no figure for attach's cost found, only "Attaching a thread is an expensive operation if it was not already attached" (C12 `java_vm.rs:509`) | Rust: an attached thread and a cached `jclass` ("`FindClass` from an attached native thread uses the system class loader", C1); Kotlin: the method, then a hop to the UI thread (*theory*) |
| **UniFFI**, Kotlin (over JNA) | Kotlin ↓, Rust ↑ by callback interface | records and strings "lowered to a byte buffer called a `RustBuffer`" (C10); `Vec<u8>` is `bytes`, "`ByteArray` in Kotlin" (C10) | a call; `async` Rust is a `suspend fun` (C10) | the caller's; Rust's threads into Kotlin: "the methods of the foreign class must be safe to call from multiple threads at once" (C10); JNA "has to attach and detach a Java thread into the native thread in every function call, which is a heavy operation" unless the Rust thread is attached (C10) | `Vec<u8>` about 2 each way: "Vectors are currently always passed by serializing to a buffer" (C11, *read* in its source); `&[u8]` borrowed, "no copy is made", Kotlin to Rust only, from a direct `ByteBuffer` (C10, 0.32) | no: 2 copies a frame each way (*theory*); a borrowed slice yes, ↓ only | JNA 5.12+ (C10) | "ready for production use" but "a long way from a 1.0 release"; 0.33.0 of 2026-11-20 has breaking changes (C10) | Rust: `#[uniffi::export]` (the trial: six functions, *read*); Kotlin: generated (1 345 lines in the trial, *WA* §5.9) |
| **UniFFI**, Swift | Swift ↓, Rust ↑ | as above; `bytes` is `Data` (C10) | a call; `async` | as above | `Vec<u8>` about 3 Swift → Rust, 2 back (C11, *read*); `&[u8]` borrowed from `Data` (C10) | as Kotlin | the app's floor | as above | Rust as above; Swift generated |
| **C ABI**, Swift's import | Swift ↓; Rust ↑ by a C function pointer | binary as `UnsafeRawBufferPointer`: "Copying … does not copy the underlying memory" (C19); "Swift imports any function declared in a C header as a Swift global function" (C20) | a call | the caller's; a callback on Rust's thread reaches the screen only on the main thread: "Manipulations to your app's user interface must occur on the main thread" (C21) | 0 by `withUnsafeBytes` on contiguous storage, "valid only for the duration of the closure's execution" (C19) | yes | every iOS | stable ("by default", C18) | Rust: `extern "C"` and a header (cbindgen, C14); Swift: a module map, "it needs to find a `module.modulemap` file" (C18) |
| — a **C function pointer** (callback) either way | the core ↑ | any | a call on the core's thread | the core's: "access to Rust data structures inside the callbacks is especially unsafe and proper synchronization mechanisms must be used" (C14) | 0 | yes | every system | stable; Swift: "a C function pointer cannot be formed from a … closure that captures context" (C20, the compiler's text), so a context pointer travels beside it (*theory*); Rust: a panic across a non-`-unwind` boundary "will cause the process to safely abort" (C14) | Rust: a registry of callbacks; Swift or Kotlin: a static function |
| **Kotlin/Native cinterop** (Kotlin Multiplatform on iOS) | Kotlin ↓; Rust ↑ by `staticCFunction` | binary by `usePinned`, which "pins an object, executes a block, and unpins it" (C30) | a call | the caller's; `staticCFunction` "allows only unbound and non-capturing lambda functions", objects by `StableRef` (C31) | 0 pinned (C30) | yes | the Kotlin/Native target's | "Kotlin/Native interop with C and Objective-C \| Beta"; "`staticLibraries` \| Experimental" (C32) | Rust: the C ABI; Kotlin: a `.def` file and `@ExperimentalForeignApi` call sites (C30) |
| **Kotlin → Swift → Rust** (the trial's iOS form) | Kotlin ↓ | strings and numbers | a call | the caller's | as UniFFI Swift | no frame crosses (*read*) | — | the trial's | Kotlin: an `interface Core` (`App.kt:18`); Swift: `SwiftCore` over UniFFI's Swift (`lab/compose-app/ios/app/App.swift`, 100 lines) |
| **none** (full Rust) | — | — | — | Rust's own; the system's only at start-up and for the network's word (*WA* §5.11) | — | — | — | — | small JNI and Objective-C calls for the network monitor (*WA* §5.11, *theory*) |

**The trial waits; it does not call back.** Its Kotlin pumps the core's events by a call that blocks up to 200 ms on
`Dispatchers.Default` and hands them to one thread (*read*, `Visit.kt:93–97`, `lib.rs:166`). No Rust thread enters
Kotlin, so JNA's attach per call (C10) does not arise there. A callback design would attach the tokio threads once
(`on_thread_start`, C10) or call through a C function pointer (*theory*).

## 2. Core to screen, with no copy through the app's language

Every row is the core's own, through wgpu (*read*: `lab/compose-app/core/src/gpu.rs` takes an `ANativeWindow` or a
`CAMetalLayer` as a wgpu surface). Columns as §1; **gray** whether it holds a 12- or 16-bit single-channel sample.

| surface | who, dir | gray | wait | threads | copies, decoded sample to screen | from | state | ours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Android `ANativeWindow`** from a `Surface` | the app hands it ↓, the core presents | no: `setBuffersGeometry`'s format is "one of the AHardwareBuffer_Format constants" (C3), and wgpu maps only colour formats to a Vulkan surface (C16) | the swapchain's present | "Android native objects are thread-safe by default" (C17): the core's paint thread | samples narrowed into a `Vec` 1 (`decode.rs` `copies()`, *read*), into wgpu's staging 1 and to the GPU 1 (*theory*), then one draw into the swapchain | NDK original (`ANativeWindow_fromSurface` carries no `__INTRODUCED_IN`, C3) | stable | Rust: 4 lines of JNI and the release (`android.rs`, 41 lines); Kotlin: the `Surface` |
| — its view: **`SurfaceView`** / Compose **`AndroidExternalSurface`** | | | | the system's compositor: "SurfaceFlinger directly composes buffers to the screen" (C5) | + 0 | Compose Foundation 1.6.0 (C5) | stable | Kotlin: the composable |
| — or **`TextureView`** / **`AndroidEmbeddedExternalSurface`** | | | | "composition is handled like any other UI widget, using the GPU. This can lead to increased power and memory bandwidth usage" (C5) | + 1 a frame, the composite (*theory*) | 1.6.0 | stable | as above |
| **`AHardwareBuffer`** | either: allocated by the core, shared with the app or the GPU | `R_16` (= `R16_UINT`) from API 35, "represented as an unsigned integer instead of implicit unsigned normalize"; `R_12` from 37 (C4); no `R16_UNORM` format (C4) | a lock or a fence | any | 0 if the core decodes into it (*theory*) | API 26 (allocate, lock); `isSupported` 29 (C4) | stable | Rust: the NDK calls; none in Kotlin |
| — imported to **Vulkan** or **GL** | the core | only colour and depth have a Vulkan equivalent; others "can: only be used with an external format" (C6) | | | 0 | the extension (C6) | stable | Rust: a `VkImage` handed to wgpu's `texture_from_raw` (C15); wgpu imports no `AHardwareBuffer` itself (C15, *not found*) |
| **`ASurfaceControl`** + `ASurfaceTransaction_setBuffer` | the core ↓ to the compositor | not shown: "the buffer must be allocated with AHARDWAREBUFFER_USAGE_GPU_SAMPLED_IMAGE as the surface control might be composited using the GPU" (C4); a composer taking a gray layer **not found** | a transaction | the core's | 0 if the buffer is the core's | API 29 (C4) | stable | Rust: buffer, transaction, fences; no wgpu path (*theory*) |
| **`SurfaceTexture`** / `ASurfaceTexture` | a producer (camera, decoder) → a GL texture | as its producer | per frame `updateTexImage` | the GL context's | 0 | API 28 for the NDK form (C4) | stable | a GL path beside wgpu's Vulkan (*theory*); none ours |
| **iOS `CAMetalLayer`** | the app's view ↓, the core presents | no: "You must use one of the following formats: bgra8Unorm, … rgba16Float, rgb10a2Unorm, …" (C23) | the drawable's present | the core's paint thread; the layer's view is UIKit's: `UiKitWindowHandle` "can only be safely used from the main thread" (C17) | as Android's window | Metal's floor | stable | Rust: `attach_layer` by the layer's address (`gpu.rs:72`); Swift: a `UIView` whose `layerClass` is `CAMetalLayer` (`App.swift`) |
| **`CVPixelBuffer`** / **`IOSurface`** | either | yes as a buffer: `OneComponent16` "16 bit little-endian one component", `OneComponent12` "12 bit … stored as 12 MSBs of 16 bits", `16Gray` big-endian (C24) | a lock for the CPU: "When accessing pixel data with the GPU, locking is not necessary" (C29) | any | 0 to a Metal texture: `makeTexture(descriptor:iosurface:plane:)` (iOS 11, C25), or `CVMetalTextureCache` "a live binding to the underlying `MTLTexture`" (C25) | IOSurface iOS 11 (C25); the formats' own iOS versions **not read** (Apple lists "iOS 4.0" for the enum) | stable | Rust: a `MTLTexture` to wgpu's `texture_from_raw` (C15, *theory*); none in Swift |
| — **`MTLPixelFormat.r16Unorm`, `r16Uint`** as a texture | the core | yes: r16Unorm "All" from Apple4 (Apple2–3: filter, write, colour, MSAA, blend; *corrected 2026-12-25*); r16Uint "Write Color MSAA" (C22); "All graphics and compute kernels can read or sample a texture with any pixel format" (C22) | | | | iOS 8 (C22) | stable | our painter's `R16Uint` (*read*) |
| **`AVSampleBufferDisplayLayer`** | the app ↓ | **not found**: no list of accepted pixel formats on its pages (C23) | `enqueue`, which "Apple discourages … in iOS 17 … Use enqueue(_:) on the sampleBufferRenderer instead" (C23) | the system's | 0 for a decoder's buffer (*theory*) | — | stable, its enqueue moved | none; it would replace the window and level shader with the system's (*theory*) |
| **`CALayer.contents`** with an `IOSurface` | | not found: Apple's page names "the CGImage" only (C23) | | | | | — | none |

**So, on both systems** (*theory* on C16, C22, C23): a 16-bit sample reaches the GPU as an integer texture with no copy
through Kotlin or Swift, and leaves it as 8- or 10-bit colour after our window and level. The one copy that could go is
wgpu's staging upload: decoding into an `AHardwareBuffer` or `IOSurface` that the GPU then imports. Neither import is in
wgpu itself (C15); both go through its raw-texture entry, unsafe, per backend. What that copy costs is **not measured**.

## 3. The hardware decoder's output

| | Android | iOS |
| --- | --- | --- |
| our lossless codec (HTJ2K) | not found: the image table lists "BMP, GIF, JPEG, PNG, WebP, HEIF and AVIF" (C8); no JPEG 2000 in the CDDs searched (C9) | ImageIO's JPEG 2000 on current iOS **not confirmed**; HTJ2K **not found**; hardware **not found** (C26) |
| AV1 | decoder "Android 10+", "mandatory beginning with Android 14" (C8); handhelds "[5.3/H-0-6] AV1" (C9); performance class "MUST support AV1 hardware decoder Main 10" (C9) | "A17 Pro includes a dedicated AV1 decoder" (C27); asked at run time by `VTIsHardwareDecodeSupported` (iOS 11, C28) |
| its output | to a `Surface`: "uses native video buffers without mapping or copying them to ByteBuffers… You normally cannot access the raw video data" (C7); to an `ImageReader`: `YUV_420_888`, `YCBCR_P010` (API 31, C7) | a `CVPixelBuffer`, IOSurface-backed when `kCVPixelBufferIOSurfacePropertiesKey` is given (C28); 10-bit as `420YpCbCr10BiPlanarVideoRange`, "10 bits in the MSBs of 16bits" (C24) |
| the core reads it | yes: `AImage_getPlaneData` (API 24), "`AMEDIA_IMGREADER_CANNOT_LOCK_IMAGE` if the AImage cannot be locked for CPU access"; `AImage_getHardwareBuffer` (26) then `AHardwareBuffer_lockPlanes` (29) for P010, which has no NDK `AImage` format (C7, *theory* for the route); P010 "MUST support … CPU-read" and "MUST be able to be sampled by the GPU" (C9) | yes: `CVPixelBufferLockBaseAddress` "before accessing pixel data with the CPU" (C29); as a Metal texture with no lock (C25) |
| fits our AV1 payload | **no** (*theory*): our lossy view is one gray plane of up to 16 bits less an offset (`docs/av1/payload-format.md`; `decode.rs` `payload`, *read*), which a Main 10 4:2:0 decoder does not carry past 10 bits | the same |

## 4. Which part of the browser client is written again

By the modules of *WA* §3 (its counts, at `67bb35c3d`); "native" means `client/native` already holds a twin (*read*,
`client/native/src/`, 3 287 lines today).

| module (*WA* §3) | Kotlin + Compose | Swift + SwiftUI/UIKit | Kotlin Multiplatform | full Rust |
| --- | --- | --- | --- | --- |
| transport, cache | native (`transport.rs`, `cache.rs`) | native | native | native |
| decoders and their glue | native (`decode.rs`); no hardware path (§3) | native | native | native |
| painter, the view and its clock | native (`paint.rs`, `screen.rs`, `view.rs`); its surface by one JNI call (§2) | native; the layer by its address | native; Android's call and iOS's layer both | native, winit's window (*WA* §5.11) |
| planner (661 lines) | `client/native`'s, "parity not shown", or the browser's ported to Kotlin, ~660 lines (*WA* §5.9, *theory*) | the same, in Swift (*theory*) | once in common Kotlin | `client/native`'s |
| downloader's order, re-dials, records | native; the network's word from `NetworkCallback` by a call into the core (`network_changed`, *read*) | native; `NWPathMonitor` the same way (*theory*) | native; two system calls | native; small JNI and Objective-C calls (*WA* §5.11) |
| interface, screens (1 303 lines) | **again**, Kotlin | **again**, Swift | **again**, once in common Kotlin (*WA* §5.9) | **again**, a Rust toolkit, none tried on a phone (*WA* §5.11) |
| telemetry | its records again beside the core's events (*theory*) | the same | the same, once | in Rust |
| bindings to keep | one (UniFFI or JNI) | one (C ABI or UniFFI) | **two** to one C ABI (cinterop, JNI or JNA), or the trial's Kotlin → Swift → UniFFI | none |

## Pros, cons and needs, in the frame of the other pages

| route | channel to the core | to the screen | pros | cons | needs |
| --- | --- | --- | --- | --- | --- |
| Kotlin + Compose (Android) | UniFFI over JNA's direct mapping (trial), or hand JNI | `ANativeWindow` in a `SurfaceView` | generated binding; no frame crosses; compositor direct (C5) | UniFFI 0.x breaks (C10); JNA's cost per call not ours to measure yet; the `Surface` needs hand JNI | a JNI or UniFFI call per gesture, under a frame's 16.7 ms (*theory*) |
| Swift + SwiftUI/UIKit (iOS) | C ABI, no runtime between (C18–C20) | `CAMetalLayer` | the plainest channel of all four; C interop stable | the main-thread rule for every callback that touches the screen (C21) | a header and module map |
| Kotlin Multiplatform | cinterop (Beta) on iOS, JNI on Android; or Kotlin → Swift → UniFFI | both of the above | one language for the screens | two bindings; cinterop Beta, `staticLibraries` Experimental (C32) | both systems' build of the core |
| full Rust | none | wgpu's surface on winit's window | no binding; one language | every screen in a Rust toolkit; winit "frequently only tested on newer iOS versions" (C17) | winit's mobile start-up; `android-activity` version "_must_ match" (C17) |

## Fixtures and limits

Read only. Vendors' pages and project sources fetched 2026-12-25 UTC at the heads named in the sources; nothing was
run, timed or built. Copy counts are *theory* from the code named; UniFFI's are read from its templates, not traced.
Our code read at `claude/page-native-channels` `230602b40`: `client/native/src/`, the Compose trial in
`lab/compose-app/` (Android 16 emulator and iOS 18.6 simulator, *WA* §5.9). No phone, no iPhone. Not found: a figure for
`AttachCurrentThread`'s cost (jni-rs calls it "expensive", C12), a composer accepting a gray layer, an NDK P010 `AImage` format, the formats
`AVSampleBufferDisplayLayer` accepts, JPEG 2000 in current ImageIO, wgpu's import of `AHardwareBuffer` or `IOSurface`.

## Sources (fetched 2026-12-25 UTC)

* C1 https://developer.android.com/training/articles/perf-jni; `libcore/dalvik/src/main/java/dalvik/annotation/optimization/{FastNative,CriticalNative}.java`
* C2 ART `runtime/jni/jni_internal.cc`, `platform/art` main at `6484611f`
* C3 `frameworks/native` `libs/nativewindow/include/android/native_window.h`, `include/android/native_window_jni.h`, main at `4f463a6b` (path corrected 2026-12-25)
* C4 https://developer.android.com/ndk/reference/group/a-hardware-buffer; https://developer.android.com/reference/android/hardware/HardwareBuffer; `frameworks/native/include/android/surface_control.h`, `surface_texture.h`
* C5 https://source.android.com/docs/core/graphics/arch-sv-glsv; androidx `compose/foundation/…/AndroidExternalSurface.android.kt` at `81a15b38`, Compose Foundation 1.6.0 release notes
* C6 Vulkan-Docs `chapters/memory.adoc` (AHB format equivalence) at `768c9c72`; Vulkan-Profiles `profiles/VP_ANDROID_baseline_2022.json` at `c63d97f5`; EGL-Registry `extensions/ANDROID/EGL_ANDROID_get_native_client_buffer.txt`
* C7 https://developer.android.com/reference/android/media/MediaCodec; `frameworks/av` `NdkMediaCodec.h`, `NdkImage.h`, `NdkImageReader.h` at `e2f09893`; https://developer.android.com/reference/android/graphics/ImageFormat
* C8 https://developer.android.com/media/platform/supported-formats
* C9 Android 10 and Android 14 Compatibility Definition Documents (§2.2.2, §5.1, §5.3.9, §5.12)
* C10 https://github.com/mozilla/uniffi-rs (README, CHANGELOG to v0.33.0, 2026-11-20); https://mozilla.github.io/uniffi-rs/latest/ (`internals/lifting_and_lowering`, `types/builtin_types`, `types/bytes`, `kotlin/gradle`, `types/callback_interfaces`, `futures`, `internals/design_principles`)
* C11 uniffi-rs main at `3c41e07`: `uniffi_core/src/ffi_converter_impls.rs`, Kotlin `ByteArrayHelper.kt`, `FfiConverterTemplate.kt`, Swift `RustBufferTemplate.swift`
* C12 jni-rs `v0.22.5`: CHANGELOG, `crates/jni/src/vm/java_vm.rs`, `objects/jprimitive_array.rs`, `env.rs`
* C13 https://github.com/java-native-access/jna/blob/master/www/FrequentlyAskedQuestions.md; `www/DirectMapping.md`
* C14 https://doc.rust-lang.org/nomicon/ffi.html; https://github.com/mozilla/cbindgen
* C15 wgpu trunk at `a0c9d51` (its `Cargo.toml` says 31.0.0; neither release tag; *corrected 2026-12-25*: this said 31.0.1): `wgpu-types/src/texture/format.rs`, `features.rs`, `wgpu-hal/src/vulkan/adapter.rs`, `wgpu/src/api/device.rs` (`create_texture_from_hal`)
* C16 the same: `wgpu-hal/src/vulkan/conv.rs` (`map_vk_surface_formats`), `wgpu-hal/src/metal/adapter.rs` (`surface_capabilities`)
* C17 raw-window-handle master at `1b859486` `src/android.rs`, `src/uikit.rs` (the quotes are not in 0.6.2; *corrected 2026-12-25*); winit master at `3673101`: `FEATURES.md`, `winit-android/src/lib.rs`, `winit-uikit/src/lib.rs`
* C18 https://www.swift.org/documentation/cxx-interop/
* C19 https://developer.apple.com/documentation/swift/unsaferawbufferpointer; `…/swift/array/withunsafebytes(_:)`
* C20 https://developer.apple.com/documentation/swift/using-imported-c-functions-in-swift; swiftlang/swift `include/swift/AST/DiagnosticsSIL.def`
* C21 https://developer.apple.com/documentation/uikit/uiview; `…/swift/mainactor`
* C22 https://developer.apple.com/metal/Metal-Feature-Set-Tables.pdf; `…/metal/mtlpixelformat/r16unorm`
* C23 https://developer.apple.com/documentation/quartzcore/cametallayer/pixelformat; `…/avfoundation/avsamplebufferdisplaylayer`, its `enqueue(_:)`; `…/quartzcore/calayer/contents`
* C24 CoreVideo's pixel-format constants as mirrored by the `core-video` crate 0.6.0 (`pixel_buffer.rs`); `…/corevideo/kcvpixelformattype_16gray`
* C25 https://developer.apple.com/documentation/iosurface; `…/metal/mtldevice/maketexture(descriptor:iosurface:plane:)`; `…/corevideo/cvmetaltexturecachecreatetexturefromimage(…)`
* C26 `…/uniformtypeidentifiers/uttype-swift.struct` (no `jpeg2000`); `…/coregraphics/cgpdfdataformat/jpeg2000` (PDF streams only)
* C27 https://www.apple.com/newsroom/2023/09/apple-unveils-iphone-15-pro-and-iphone-15-pro-max/
* C28 `…/videotoolbox/vtdecompressionsession`, `…/vtishardwaredecodesupported(_:)`; `…/corevideo/kcvpixelbufferiosurfacepropertieskey`
* C29 `…/corevideo/cvpixelbufferlockbaseaddress(_:_:)`
* C30 https://kotlinlang.org/docs/native-c-interop.html
* C31 https://kotlinlang.org/docs/mapping-function-pointers-from-c.html
* C32 https://kotlinlang.org/docs/components-stability.html; https://kotlinlang.org/docs/native-definition-file.html
* C33 https://kotlinlang.org/docs/java-interop.html

## For the owner, in plain words

You asked for every way the pieces of a fully native app talk. In a native app the screens are written in the phone's
own language (Kotlin on Android, Swift on iPhone) and our Rust does the network, the decoding and the drawing. Those two
talk by plain function calls inside one program, and in our trial no picture ever crosses between them: only "show
slice 37", a state, an event. So the costly ways of passing bytes between languages, which the vendors warn about, do
not touch the pictures. On the iPhone the call is the plainest there is, Swift calling C directly. On Android the tool
we used (UniFFI) rides on a library that can be ten times slower a call than hand-written glue in its old mode; it uses
the faster mode now, and either is small next to a frame at the rate we call it, but we have not timed it.

For the screen, our Rust draws straight into the phone's own surface, with nothing in between. No phone shows a 16-bit
gray picture directly: the screen takes only colour, so the gray goes to the graphics chip as a 16-bit texture and our
window and level turns it into colour there. That is what our painter already does, and the 16-bit texture it uses is
the one both systems promise. No phone's hardware decoder decodes our lossless pictures, and the AV1 hardware decoders
stop at 10 bits in colour layouts, so decoding stays in our software on every native route. What a native app writes
again is the same whichever language: the screens, and our browser planner if it is to stay identical. A Kotlin app
for both phones means two pieces of glue to our core, a Swift-only or Kotlin-only app one, a pure Rust app none but a
toolkit for screens never tried on a phone.
