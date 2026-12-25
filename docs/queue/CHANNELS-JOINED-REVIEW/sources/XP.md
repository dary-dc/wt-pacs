# Source check: docs/app/evidence/channels-cross-platform.md (XP), at eaa5ac374

Checked 2026-12-25. Sources were fetched with curl: raw.githubusercontent.com at the commits the page names, codeload
tarballs for the greps (NativeScript/docs, react-native-website docs/, capacitor, cordova-android, cordova-ios, wry),
and the vendor pages stripped to text. 40+ sources opened. Every source I tried was reachable (HTTP 200). One wrong
path was my own error, not the page's: Capacitor `JSTypes.swift` is at `ios/Sources/Capacitor/`, as the page says.

## Main finding

**#16 is falsified.** XP:293 and XP:308 say the UI-thread requirement for `JavaScriptReplyProxy` was **not found** on
P14. The P14 page (developer.android.com/reference/androidx/webkit/JavaScriptReplyProxy) puts the annotation on the
class itself: "Added in 1.3.0 Kotlin | Java @ UiThread public abstract class JavaScriptReplyProxy". So Capacitor's
"`resolve` → `javaScriptReplyProxy.postMessage` from the calling thread" (XP:293, XP:307–308, and "yes, `resolve`
from our thread (*read*)" in the answer table, XP:30) is called against an `@UiThread` contract when it runs off the
UI thread. The page should say the class is `@UiThread`. Answer (2) for Capacitor on Android becomes "the reply must
be posted to the UI thread", unless Capacitor's code already does that, which I did not check.

## 1. Absence and exclusive claims

| # | claim (XP:line) | source | verdict | verbatim / what was found |
|---|---|---|---|---|
| 1 | Fabric props: "no `ArrayBuffer` case (read)" (59) | rn@4c9d398 react-native-codegen/src/parsers/typescript/components/componentsUtils.js | SAYS | my grep for `ArrayBuffer` in the file: 0 hits |
| 2 | "codegen table lists no binary type" (57) | rnw@5c0e3fe docs/appendix.md | SAYS | my grep for arraybuffer, binary or blob: 0 hits |
| 3 | no RN docs page on `SurfaceView` or `CAMetalLayer` (62, 511) | rnw@5c0e3fe docs/ (tarball) | SAYS | my grep for SurfaceView, CAMetalLayer, TextureView or Metal over 421 files: 0 hits |
| 4 | `SharedArrayBuffer` in Hermes not found (66), scoped "not searched beyond jsi.h" | jsi.h | SAYS (within its stated scope) | 0 hits in jsi.h |
| 5 | Java/ObjC Turbo Modules: `Promise<ArrayBuffer>` refused (54) | Utils.js:84–85 | SAYS | "On Android it cannot work: the resolve path serializes through folly::dynamic, which cannot carry raw bytes." |
| 6 | MethodChannel codec: no `Uint16List` (136, 161) | flutter@bc1f407e message_codecs.dart | SAYS | the types are `_valueUint8List = 8`, `Int32List = 9`, `Int64List = 10`, `Float64List = 11`, `Float32List = 14` (lines 318–324); no Uint16List. Only `putUint16`/`getUint16` for sizes (551, 565) |
| 7 | `isolateGroupBound` carries no `@Since` (132) | dart sdk@39251cc9 ffi.dart:410–424 | SAYS | no `@Since` in the block; "NOTE: This is an experimental feature and may change in the future." (423). The api.dart.dev page has "experimental feature and may change in the future" |
| 8 | iOS `Texture`: 8-bit only (28, 147, 159) | FlutterDarwinExternalTextureMetal.mm:136–142 | SAYS | `kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange`/`FullRange` … `kCVPixelFormatType_32BGRA` … `"Unsupported pixel format: "` |
| 9 | Flutter GPU: no 16-bit integer format (152) | formats.dart | SAYS | the formats include `r16g16b16a16Float`, `r32Float` and the 8-bit UNorm formats; no 16-bit integer colour format |
| 10 | `isLeaf` / `NativeCallable.listener`: "only functions returning void are supported" (131) | F18 api.dart.dev | SAYS | phrase present verbatim; also "can be invoked from any thread" and "must be valid until the call completes" |
| 11 | BackgroundIsolateBinaryMessenger: "you can't receive unsolicited messages" (141) | F6 docs.flutter.dev/perf/isolates | SAYS | phrase present verbatim |
| 12 | dart:ffi: "none" (a link a plain app lacks), "without serialization overhead" (28, 169) | F2 docs.flutter.dev/interop | SAYS (quote) | "without serialization overhead"; "you're responsible for managing native memory lifetimes and threading"; "package:swiftgen (experimental)" all present |
| 13 | UnmanagedCallersOnly: "Must only have blittable arguments." (239) | M7 learn.microsoft.com | SAYS | present verbatim, with "Any method marked with UnmanagedCallersOnlyAttribute can be directly called from native code" |
| 14 | HybridWebView: "Android does not support custom schemes." / "iOS and Mac Catalyst do not allow interception of http and https requests." (246) | M22 | SAYS | both present verbatim; also "Internally, parameters and return values are JSON encoded.", "Avoid long-running work", `__hwvInvokeDotNet` |
| 15 | Capacitor: no public per-plugin route API; `setRouteProcessor` package-private (295) | capacitor@3172354 Bridge.java:1473 | SAYS | `void setRouteProcessor(RouteProcessor routeProcessor) {` (no modifier); `public void setWebViewClient(BridgeWebViewClient client) {` (1456) |
| 16 | `JavaScriptReplyProxy`: "UI-thread need **not found** on P14" (293, 308) | P14 developer.android.com/reference/androidx/webkit/JavaScriptReplyProxy | **DOES NOT SAY: contradicted** | the page shows "Added in 1.3.0 Kotlin \| Java @ UiThread public abstract class JavaScriptReplyProxy". Quote in Sources (319) "Post a String message to the injected JavaScript object which sent this JavaScriptReplyProxy": present |
| 17 | Capacitor iOS: `JSValue` has no `Data` (298) | ios/Sources/Capacitor/JSTypes.swift:5–14 | SAYS | extensions String, Bool, Int, Float, Double, NSNumber, NSNull, Array, Date, Dictionary; no Data |
| 18 | Capacitor: shared memory page↔native **not found** (302) | capacitor tarball | SAYS | my grep for `SharedArrayBuffer`: 0 hits in the whole tree |
| 19 | Cordova: extra `WKScriptMessageHandler`s undocumented, not found in V11 (337) | V11 cordova.apache.org ios/plugin.html | SAYS | "WKScriptMessageHandler" does not appear in the page text |
| 20 | Cordova: shared memory **not found** (338) | cordova-android, cordova-ios tarballs | SAYS | `SharedArrayBuffer`: 0 hits in both |
| 21 | Tauri Android: "Android does not have support to reading the request body" (32, 362) | tauri@3da5856 scripts/ipc-protocol.js:19 | SAYS | "// on Android we never use it because Android does not have support to reading the request body" (line 19; line 20 `const canUseCustomProtocol = osName !== 'android'`) |
| 22 | wry Android: empty request body (362, 367) | wry@135609e src/android/binding.rs:177 | SAYS | `let final_request = match request_builder.body(Vec::new()) {` |
| 23 | Tauri: shared memory **not found** (370) | wry tarball; tauri files fetched (ipc-protocol.js, process-ipc-message-fn.js, channel.rs) | SAYS (partial check) | 0 hits in wry and in those three files; I did not grep the whole tauri tree |
| 24 | NativeScript workers: "no such concept as object transferring" (410) | nsd@6af9886 content/guide/multithreading.md:360 | SAYS | "Currently, in NativeScript there is no such concept as object transferring." |
| 25 | "The runtime doesn't perform any locking" (411) | multithreading.md:356 | SAYS | "The runtime doesn't perform any locking or synchronization logic on native data access and API" |
| 26 | no "thread" in ios-marshalling.md (408) | nsd content/guide/ios-marshalling.md | SAYS | grep -i thread: 0 hits (361 lines) |
| 27 | no docs line on `SurfaceView`/`CAMetalLayer` in NativeScript (409, 511) | nsd content/ (1203 .md) | SAYS | 0 hits for SurfaceView, CAMetalLayer, TextureView or Metal |
| 28 | a `Pointer` read as an `ArrayBuffer` without `NSData` not found in N2, N3 (407) | native-modules.md, ios-runtime-types.md | SAYS | `ArrayBuffer` appears only with `bufferFromData` (nm:152, rt:135,138); the same across all of content/ |
| 29 | Android `ArrayBuffer.from`: "docs mention only ByteBuffer.wrap" (401) | nsd content/ | SAYS (consistent) | no `ArrayBuffer.from` or `NewDirectByteBuffer` anywhere in content/ |
| 30 | JNI: "Until a thread is attached, it has no JNIEnv, and cannot make JNI calls" (460) | C1 developer.android.com/ndk/guides/jni-tips | SAYS | present verbatim, with the AttachCurrentThread, copy and "can be very slow" quotes |
| 31 | `staticCFunction`: "It allows only unbound and non-capturing lambda functions." (467) | C11 kotlinlang.org | SAYS | present verbatim |
| 32 | NativeScript: "none found" (no link a plain app lacks), "without using (de)serialization or reflection" (33, 425) | N1:9 | SAYS (quote) | "…through JavaScript, without using (de)serialization or reflection. JavaScript executes on the main thread (aka the UI thread)." |
| 33 | RN: "no web view, no second process" (27, 81); Compose and MAUI: "none on the frame path" (29, 34, 256, 480) | — | not checkable | labelled *theory*; no source cited |

## 2. Positive and quoted claims

| # | claim (XP:line) | source | verdict | verbatim |
|---|---|---|---|---|
| 34 | JSI thread rules (50, 52, 77) | jsi.h:162–166, 226, 333, 688 | SAYS | "The APIs must not be called from multiple threads concurrently." (333); "cannot be used safely from multiple threads at once" (688–689); "You have no control over which thread it is called on." (226); "The user must ensure that access to the contents of the buffer is properly synchronised." (165–166) |
| 35 | Hermes external `ArrayBuffer`, 0 copies (51) | hermes@859a8ce hermes.cpp:3193 | SAYS | `vm::JSArrayBuffer::setExternalDataBlock(runtime_, lv.buf, data, size, buffer);` |
| 36 | Java/ObjC copy args, return zero-copy (53) | Utils.js:80–81 | SAYS | "Platform-native (Java/Kotlin and ObjC) TurboModules copy ArrayBuffer arguments and return ArrayBuffers zero-copy from synchronous methods" (a comment split over lines 80–81) |
| 37 | Legacy Architecture end, interop kept (58) | rnw blog 2025-10-08 0.82 :38, :52 | SAYS | "These are the last versions that allow you to use the Legacy Architecture." (38); "We will keep the interop layers in the codebase for the foreseeable future." (52) |
| 38 | Nitro zero-copy, not thread-safe (63) | nitro@970d7d4 array-buffers.md | SAYS | "…native is zero-copy." (line 9, the sentence starts on line 8); "**not thread-safe**" (156); "// wrap (no copy)" (172, 187) |
| 39 | root isolate on the platform main thread (28, 128, 170) | FlutterDartProject.mm:233; FlutterEngineFlags.java:193–194 | SAYS what is quoted; the inference has a gap | "FLTEnableMergedPlatformUIThread=false is no longer allowed."; "Accepts {@code enabled} (the default) or {@code mergeAfterLaunch}. {@code disabled} is not supported on Android." Neither file says "root isolate": they say the UI and platform threads are merged. On Android, `mergeAfterLaunch` is an allowed setting, so "always on the main thread" holds only for the default |
| 40 | `textureFrameAvailable` "Must be called on the platform thread" (147, 166) | FlutterTexture.h:48–58 | SAYS | "Textures must be registered on the platform thread." (48–49); "Must be called on the platform thread." (55); "…copyPixelBuffer] on the raster thread." (57). It is a header comment, so *read* fits better than *source* (XP:28) |
| 41 | Dart_PostCObject: any thread; external typed data not copied (133) | dart_native_api.h:33–36, 121–122 | SAYS | "The data for kTypedData is copied on message send and ownership remains with the caller. The ownership of data for kExternalTyped is passed to the VM on message send…"; "This function may be called on any thread when the VM is running" |
| 42 | MethodChannel and task-queue quotes (136–140) | F1 platform-channels | SAYS | "booleans, numbers, Strings, byte buffers, Lists, and Maps"; "invoked on the main thread"; "invoked on the UI thread"; "FlutterStandardTypedData(bytes: Data)"; "a background thread if using a Task Queue": all present |
| 43 | platform-view quotes (148) | F7 | SAYS | "Causes thread merging of raster & platform", "Renders to texture -> Uploads to Impeller", "SurfaceViews lose accessibility", "available starting from Flutter 3.44", "Android API 34 or later": all present |
| 44 | Pigeon quotes (142–143) | F24 pub.dev/packages/pigeon | SAYS | "typed data cross directly", "Direct execution on caller thread", "Every value is encoded into one message and copied", "Preview", "Flutter 3.50.0 or higher is strongly recommended", "all calls across platform channel APIs (such as pigeon methods) are asynchronous": all present |
| 45 | MAUI blittable arrays pinned (236) | M5 best-practices | SAYS | "pinned by the marshaller instead of being copied to an intermediate buffer" |
| 46 | CoreCLR reverse P/Invoke makes a managed thread (239) | dotnet/runtime@ba7e71b threading.md:41–45 | SAYS | "A managed thread is created in the following situations: … 3. Native code calls managed code on a native thread which is not yet associated with a managed thread (via "reverse p/invoke" or COM interop)." |
| 47 | Mono unattached threads (239) | marshal-lightweight.c:703–709 | SAYS | "This icall is special cased in the JIT so it works in native-to-managed wrappers in unattached threads." |
| 48 | `__Internal` (236) | macios@0ce4869 src/Foundation/NSThread.cs:37 | SAYS | `[DllImport ("__Internal")]` |
| 49 | Capacitor bridge JSON (292, 293, 296, 298) | native-bridge.ts:915, 925, 92; MessageHandler.java:97 | SAYS | `win.androidBridge.postMessage(JSON.stringify(data));`; `win.webkit.messageHandlers.bridge.postMessage(data);`; `data: uint8ArrayToBase64(encodedData),`; `javaScriptReplyProxy.postMessage(data.toString());` (97, after the `isUsingLegacyBridge` branch at 94) |
| 50 | Capacitor docs (292, 293, 317) | P10 capacitorjs.com/docs/plugins/android | SAYS | "A client can send any data that can be JSON serialized"; "supports JSON-serializable data types" |
| 51 | Cordova docs (326, 328, 334, 335, 343) | V10, V11 | SAYS | "it runs on the WebCore thread, as does the execute method"; "Thread-safe"; "Plugin methods ordinarily execute in the same thread as the main interface."; "any ArrayBuffer the JavaScript sends to a native side will be converted to NSData*"; "The sendPluginResult method is thread-safe"; `overrideSchemeTask`: all present |
| 52 | Tauri iOS binary, fallback text (360–361) | process-ipc-message-fn.js:8–15, 28–29 | SAYS | `contentType: 'application/octet-stream'` for `ArrayBuffer`/views/arrays; in the JSON path `return Array.from(new Uint8Array(val))` (29, not 19–20 as XP:361 cites) |
| 53 | Tauri Channel `Send + Sync`; thresholds (363, 364, 375) | channel.rs:220, 42–48 | SAYS, one quote cut short | `type OnMessageFn = Box<dyn Fn(InvokeResponseBody) -> crate::Result<()> + Send + Sync>;`. The comment continues "…on Android System WebView **and WebView2**", and XP:363 cuts it before those words. Raw thresholds: 16384 (Android/Windows), 1024 (others) |
| 54 | Tauri docs (360, 364, 365, 368, 380) | T10, T11, T12 | SAYS | "Commands without the async keyword are executed on the main thread unless defined with #[tauri::command(async)]"; "To return array buffers in an optimized way, use tauri::ipc::Response"; "event payloads are always JSON strings making them not suitable for bigger messages"; "Channels are designed to be fast and deliver ordered data"; "On Android native commands are scheduled on the main thread"; "Load the application library statically": all present |
| 55 | NativeScript Android post-and-wait; multithreaded option (402–403) | nsa@9be27f9 Runtime.java:1873–1876, 1958–1964; nsd configuration/nativescript.md:603 | SAYS | `if (enableMultithreadedJavascript \|\| isWorkThread) {`; `boolean success = threadScheduler.post(r);` … `r.wait(QUEUED_CALL_LIVENESS_CHECK_MS);`; "Android only. Enable the multithreaded JavaScript engine. Defaults to `false`." |
| 56 | NativeScript iOS lock; Android zero-copy (401, 408) | nsi ArgConverter.mm:429; nsa ArrayBufferHelper.cpp:86–90, 112 | SAYS | `v8::Locker locker(isolate);`; `ArrayBuffer::NewBackingStore(data, size, BackingStore::EmptyDeleter, nullptr)`; `memcpy(copy, byteArrayElements, bufferRemainingSize);` |
| 57 | NativeScript `bufferFromData`, `FunctionReference`, `createNativeView` (406, 408, 409) | rt.md:138; nm.md:126; cne.md:164 | SAYS | "Wraps an NSData instance in an ArrayBuffer, without copying its bytes. The buffer keeps the data alive."; "Wraps a JS function so it can be passed as a C function pointer"; "// return UIView or android.view.View instance" |
| 58 | Compose `UIKitView` below the canvas; Metal on main (468, 473, 482) | compose-multiplatform-core@6296e8b UIKitInteropProperties.ios.kt:33–39, 72; MetalRedrawer.ios.kt:78, 158; MetalView.ios.kt:68 | SAYS | "When false, the interop view will be placed below the Metal drawing canvas, with a transparent cut-out in place of the interop view. The default value is false."; `@property:ExperimentalComposeUiApi val placedAsOverlay: Boolean = false,`; `makeMetalContext(device.objcPtr(), queue.objcPtr())`; `check(NSThread.isMainThread)`; `override fun layerClass() = CAMetalLayer` |
| 59 | Kotlin/Native bridge runtime init (467) | kotlin@cd1cb3f CodeGenerator.kt:136, 1424–1426; Runtime.cpp:66, 202–205 | SAYS | `functionGenerationContext.needsRuntimeInit = isCToKotlinBridge`; `call(llvm.initRuntimeIfNeeded, emptyList())`; `THREAD_LOCAL_VARIABLE RuntimeState* runtimeState = kInvalidRuntime;`; `Kotlin_initRuntimeIfNeeded() { if (!isValidRuntime()) { initRuntime(); } }` |
| 60 | cinterop Beta and pinning (465) | C7 kotlinlang.org native-c-interop | SAYS | "The C libraries import is in Beta", "@ExperimentalForeignApi", "allows getting the address of a pinned array body", "pins the array before entering", "Kotlin objects could be pinned": all present |

Smaller notes on XP itself:
- **Line numbers.** XP:361 cites process-ipc-message-fn.js:19–20 for `Array.from(new Uint8Array(val))`. The line is 29; lines 19–20 are `const data = JSON.stringify(...)`. XP:136 cites message_codecs.dart:318–324; the list runs 318–324, as cited.
- **Labels.**
  - XP:33 labels "JavaScript runs on the UI thread" *read*, but it is a docs quote (N1:9), so *source*.
  - XP:28 labels `textureFrameAvailable` *source*, but it is a header comment, so *read*.
  - XP:30 labels Capacitor's (1) "no" *read* in the answer table and *theory* at XP:304. Not wrong, but not the same.
- **Not opened.** F9–F16, F19–F23, F25–F30, F32, F34, F36–F38, F41–F50; R3, R5–R11, R13–R27; M1–M4, M6, M8, M10–M24 except those listed above; P11–P13; T13; N4–N20 except those listed above; C2–C6, C8, C14–C16.

## 3. routes-by-channel.md (at eaa5ac374): the cells citing XP

| routes line | cell | where XP says it | verdict |
|---|---|---|---|
| 35 | Capacitor, Cordova: "JSON text, bytes as base64, both ways (*read*)" | XP:30–31, §4 rows 292–299, §5 rows 326–335, §4(1) and §5(1) at 304, 340 | SAYS. XP's (1) bullets label the conclusion *theory*, and the rows label it *read*. The Capacitor half rests on #16's P14 claim only for threads, not for format |
| 36 | Tauri 2: "none: our Rust is the command"; "iOS binary over `ipc://`; Android `invoke` JSON text (*read*)" | XP:32, §6 rows 360, 362, §6(2) 375–377 | SAYS (sources #21, #22, #52 confirm). XP also says that Android *responses* over 16 KiB come back as binary over `ipc://` (XP:363); the cell's "Android invoke JSON text" is right for the request and for small replies |
| 38 | N-co: "on iOS cinterop (**Beta**) or Kotlin → Swift → UniFFI: two bindings" | XP §8(1) 475–476 | **MISMATCH with XP.** XP says "UniFFI's generated Swift is not callable from Kotlin, so the binding is a C header plus cinterop (*theory*)". It does not offer Kotlin → Swift → UniFFI. XP's I6 (Swift export) runs Kotlin to Swift, not Kotlin calling Swift. The cell also cites *NC* §1, which I did not check; the "two bindings" route has no support in XP |
| 38 | N-co: "on iOS a second compositor above our layer" (*XP* §8) | XP:34 (answer); §8(3) 481–483 | SAYS, and XP labels §8(3) *theory*; the cell carries no label. C13 supports the placement: "placed below the Metal drawing canvas, with a transparent cut-out … The default value is false." "Second compositor" is XP's own description |
| 39 | N-fl: "`dart:ffi`, a typed list over our memory; our thread posts" | XP:28, §2(1) 154–156, §2(2) 162 | SAYS |
| 39 | N-fl: "a `Texture`: on iOS BGRA8 or 8-bit YUV only (*read*)" | XP:147, 159 (F33:136–142) | SAYS (#8) |
| 39 | N-fl: "**no**; the root isolate on the main thread" | XP:28 (*read*), XP:128, §2(3) 170 | SAYS. Gap from #39: the cited files say the UI and platform threads are merged; Android also allows `mergeAfterLaunch` |
| 40 | N-rn: "JSI `ArrayBuffer` over our buffer; our thread only by posting to the JS thread"; "a native view our painter draws"; "the JS thread a hop" | XP:27, §1(1)–(3) 72–84, row 62 | SAYS. The native-view row's support is *WA* §5.7 and *theory* (XP:62) |
| 41 | N-ma: "P/Invoke, `Span<T>` over our memory" | XP:29, rows 1, 3 (236, 238) | SAYS; row 3's zero-copy is *theory* from M6 |
| 41 | N-ma: "our own layer in a handler (*theory*)" | XP:29 "our core paints its own `CAMetalLayer` or `SurfaceView` in a handler (*theory*)"; rows 6–7 (241–242); §3(1) 248–249 | SAYS, with the label kept |
| 42 | NativeScript: "an `ArrayBuffer` over `NSData` or a direct `ByteBuffer` (*read*)" | XP:33; rows 400–401, 405–406; §7(1) | SAYS (#56, #57) |
| 42 | NativeScript: "**no**; JavaScript on the UI thread" | XP:33 "JavaScript runs on the UI thread (*read*)"; XP:394 and §7(2) 422 quote N1:9 | SAYS. Source confirmed: "JavaScript executes on the main thread (aka the UI thread)." XP labels it *read* where *source* fits |
| 66–68 | Flutter's iOS `Texture` BGRA8 or 8-bit YUV only (*XP* §2) | XP:147, 159 | SAYS. The "no loss of bit depth" that follows is the routes page's own *theory* |
| 78–81 | "the framework's own thread … (*XP* answer) … React Native's one JS thread; Flutter's and NativeScript's main thread" | XP:39–40 | SAYS. "None of its own in N-pl's Swift and N-ru" and the JNA quote come from *NC*, not XP |
| 100–101 | Compose: "a second compositor above our layer (*XP* §8)" | XP §8(3) 481–483 | SAYS (*theory* in XP; this section of routes is headed "(*theory*, provisional)") |
| 105–106 | the web shells: "adds no channel *RL* §7.2 lacks, *XP* answer" | XP:36–39, "no channel *RW* §7.2 lacks" (*theory*) | SAYS. XP calls the file *RW* and routes calls it *RL*; it is the same file, routes-without-a-link.md |

Mismatches, in order of weight:
1. **routes:38, N-co "Kotlin → Swift → UniFFI: two bindings".** XP §8(1) says UniFFI's Swift is not callable from Kotlin, so the binding is a C header plus cinterop.
2. **Inherited from XP #16.** Capacitor's Android "reply from any thread" rests on a "not found" that the source contradicts (`@UiThread` on `JavaScriptReplyProxy`). routes:35 does not state threads, so the cell itself stands.
3. **Labels dropped or changed.**
   - routes:38 drops XP's *theory* on "second compositor".
   - routes:42 inherits XP's *read* for a statement that is a *source* quote.
   - routes:35 says *read* where XP's bullets say *theory*.
4. **routes:39 "root isolate on the main thread".** It is right for the default only, per #39.
