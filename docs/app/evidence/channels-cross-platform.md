# Every channel in the frameworks that write one app for both phones

*Written 2026-12-25 by one session at the owner's word: "we need to know about every possible channel in every possible
app route". **Read and theory: nothing was built, run or measured for this page.** Sources fetched 2026-12-25 UTC from the
vendors' pages and from shallow clones at the commits each section's Sources list names; every quote was copied from
that text. Labels: **source** (a vendor's words, quoted), **read** (source code at file:line), **theory** (reasoned, not
checked), **not found** (looked for in the places named and absent). Base: `claude/page-native-channels` `230602b40`.
Short names: *WA* [`ways-into-an-app.md`](ways-into-an-app.md) (its O-n sources), *RW*
[`routes-without-a-link.md`](routes-without-a-link.md) (§7.2 is the frame copied here), *FR*
[`features-by-route.md`](features-by-route.md), *LL* [`../../native/evidence/local-link-cost.md`](../../native/evidence/local-link-cost.md).
Not repeated: *WA* §4.2 and §5.7–5.11 (the trials, Nitro, UniFFI, react-native-webgpu, flutter_rust_bridge, MAUI's
floors) and *RW* §7.2 (the web view's own channels, which Capacitor, Cordova and Tauri ride on).*

**Decides:** nothing by itself. It gives CHANNELS-JOINED's table, for each cross-platform framework, its channels and
three answers: a frame with no copy, our core calling in from its own thread, and a link a plain native app would not have.

**Columns** (each section's table): **dir** ↓ our core to the framework's language, ↑ the framework's language to our core;
**as** binary or text; **ev** an event or a call that waits; **th** the threads; **cp** a frame's copies counted from our
core's buffer to where the framework's language or the screen reads it (0: it reads our memory, or no frame enters it);
**frame?** whether it can carry a decoded frame (512 × 512 × 16 bits, 512 KiB, or a GPU texture) or only gestures;
**from** the oldest version; **state**; **ours** what our code writes on each side; **source**.

## The answer

| framework | a frame with no copy | our core calls in from its own thread | a link a plain app would not have |
| --- | --- | --- | --- |
| **React Native** (§1) | yes: a `jsi::ArrayBuffer` over our buffer is external memory in Hermes; C++ Turbo Modules (0.87) and Nitro pass it as is; Java and ObjC modules copy (*read*). Or the frame stays out of JavaScript, painted into a native view (*WA* §5.7) | only by posting: JSI "cannot be used safely from multiple threads at once"; `CallInvoker::invokeAsync` runs our closure on the JS thread (*source*) | no web view, no second process; the one JS thread is the hop; the old bridge's interop layer remains (*theory*) |
| **Flutter** (§2) | yes into Dart: `asTypedList` over our memory, `Dart_PostCObject` with external typed data (*source*); to the screen a `Texture` our painter fills (*theory*), **8-bit only on iOS** (BGRA8 or 8-bit YUV, *read*): our painter windows the 16-bit sample first | yes, asynchronously: `NativeCallable.listener`, `Dart_PostCObject` from any thread (*source*); a synchronous call needs an experimental API; `textureFrameAvailable` on the platform thread (*source*) | none through `dart:ffi`; the root isolate is on the platform's main thread (*read*), so a long synchronous call holds the screen; platform channels serialise and hop; a `Texture` needs a small Kotlin or Swift plugin |
| **.NET MAUI** (§3) | yes: our core paints its own `CAMetalLayer` or `SurfaceView` in a handler (*theory*); C# reads our memory as `Span<T>`, blittable arrays pinned, not copied (*source*) | yes: a reverse P/Invoke on a thread the runtime has not seen attaches it (*source*, *read*) | none on the frame's path; `HybridWebView` is JSON text (*source*); `__Internal` for a static library under today's .NET for iOS shown only in its source (*read*) |
| **Capacitor** (§4) | no: plugin calls and results are JSON text, bytes as base64 (*read*); binary only as the body of its own scheme (3–5 copies, *LL*, *theory*) | accepted by its code, against a contract: `resolve` from any thread calls the `@UiThread` reply proxy with no hop (*read*) | yes: the web view, and a JSON bridge on `addWebMessageListener` or `WKScriptMessageHandler` (*read*) |
| **Cordova** (§5) | no: an `ArrayBuffer` crosses as base64 both ways (*read*); binary only as a scheme body | yes: `sendPluginResult` "Thread-safe" (*source*) | yes: the web view, JSON and base64; Android's call in is synchronous `addJavascriptInterface` by default (*read*) |
| **Tauri 2 on phones** (§6) | no: on iOS binary both ways over `ipc://`; on Android `invoke` is JSON text ("Android does not have support to reading the request body", *read*), a large raw reply fetched back over `ipc://` | yes: `Channel` is `Send + Sync` (*read*) | yes: the web view and a serialisation or a scheme body; but no C ABI or plugin class between our Rust and the bridge (*read*) |
| **NativeScript** (§7) | yes, in the runtimes' code, not their docs: an `ArrayBuffer` over `NSData` or a direct `ByteBuffer` (*read*) | yes, with a cost: iOS under the engine's lock on our thread; Android posts to the JS thread and waits, unless a default-off option (*read*) | none found: "without using (de)serialization or reflection" (*source*); JavaScript runs on the UI thread (*read*) |
| **Compose Multiplatform** (§8) | yes: our surface under Compose, `AndroidExternalSurface`, a `UIKitView` "below the Metal drawing canvas" (*read*, *theory*) | yes: JNI after `AttachCurrentThread`; Kotlin/Native's bridges start the runtime on a new thread (*read*) | none on the frame's path; on iOS a second compositor above our layer; C interop is **Beta** and opt-in (*source*); UniFFI's Swift is not callable from Kotlin, so a C header and cinterop (*theory*) |

Read across (*theory*): the five with no web view (React Native, Flutter, MAUI, NativeScript, Compose Multiplatform)
can carry a frame with no copy and need not carry it at all, since our painter can draw into a native surface the framework
hosts; the three that keep a web view (Capacitor, Cordova, Tauri) add a JSON or scheme-body link on top of *RW* §7.2's
channels and no channel *RW* §7.2 lacks. The framework language's own thread is the cost every one charges: React Native's
JS thread, Flutter's and NativeScript's main thread.

## 1. React Native

Same on Android and iOS unless the row says. The runtime is Hermes on its own JavaScript thread (R22: "a separate
thread, the **JavaScript thread** (JS thread), and a [Hermes](https://reactnative.dev/docs/hermes) JavaScript").
Latest released 0.89.1, nightly 0.90.0 (R24); the main-branch rows below are marked when no release lists them.

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JSI `HostFunction` / `HostObject` (installed by a C++ module) | ↑ call, value returned ↓ | any JSI value; `ArrayBuffer` below | sync call | the JS thread only: "The APIs must not be called from multiple threads concurrently" (R1:333); HostObject dtor: "You have no control over which thread it is called on" (R1:226) | as the value | yes, as an `ArrayBuffer` | JSI predates the New Architecture; ArrayBuffer over native memory 0.71 (R8:4213) | stable | Rust C ABI + C++ host object (theory) | R1:207 "callable from JavaScript using Function::createFromHostFunction()" |
| `jsi::ArrayBuffer(runtime, shared_ptr<MutableBuffer>)` | ↓ | bytes, our memory | a value | made on the JS thread; "The user must ensure that access to the contents of the buffer is properly synchronised" (R1:165) | **0** (read: Hermes `setExternalDataBlock(runtime_, lv.buf, data, size, buffer)`, R2:3193) | yes, 512 KiB; no GPU texture | 0.71: "Added ability to construct ArrayBuffers from existing memory buffers." (R8:4213) | stable | a `MutableBuffer` subclass over the Rust buffer, kept alive by `shared_ptr` (theory) | R1:1556; R2:3180–3194 |
| `CallInvoker::invokeAsync` / `invokeSync` (our thread into JS) | ↓ | a C++ closure taking `jsi::Runtime&` | async event; or a sync wait | any native thread posts; the closure runs on the JS thread (theory; R1:688 "cannot be used safely from multiple threads at once") | 0 if the closure wraps a `MutableBuffer` (theory) | yes, with the row above | in `pure-cxx-modules` "accepts a pointer to the `CallInvoker`, to communicate with JS if needed" (R26:146) | stable | C++ holding the invoker; Rust calls a C callback (theory) | R3:31 "virtual void invokeAsync(CallFunc &&func) noexcept = 0;", R3:38 `invokeSync` |
| C++ Turbo Module (codegen spec), `ArrayBuffer` arg/return | ↑ args, ↓ return | bytes | sync methods; async (Promise) | sync on the JS thread (theory); `AsyncArrayBuffer` "May outlive the TurboModule call and be transferred across threads" (R6, main only, not in CHANGELOG) | return 0: `toJs` returns `{rt, buf}` (R6:56–58); `acquire` "Zero-copy if the input has a native MutableBuffer; copies otherwise." (R6) | yes | 0.87: "Add `ArrayBuffer` support to C++ TurboModules" (R7:735) | stable; `Promise<ArrayBuffer>` C++ only (R4:111) | Rust C ABI + C++ module + TS spec | R4:80–81 "Platform-native (Java/Kotlin and ObjC) TurboModules copy ArrayBuffer arguments and return ArrayBuffers zero-copy from synchronous methods" |
| Java/Kotlin Turbo Module, `com.facebook.react.bridge.ArrayBuffer` (Android) | ↑ ↓ | bytes, a direct `ByteBuffer` | sync; `Promise<ArrayBuffer>` refused: "the resolve path serializes through folly::dynamic, which cannot carry raw bytes" (R4:84–85) | sync on the JS thread; async on `nativeMethodCallInvoker_->invokeAsync` (R10 JavaTurboModule.cpp:52), a sync method being one "whose result is delivered synchronously" (:66) | args: 1 (R4:80); return owning: 0, "Returning a non-owning [ArrayBuffer] gives JS a copy" (R5:19); `arrayBufferWithOwnedBytes` "Aliases an existing direct [ByteBuffer] without copying" (R5:151, main only) | yes | 0.88: "Add ArrayBuffer support to Java TurboModules" (R7:476) | stable | Kotlin module + JNI to Rust, `NewDirectByteBuffer` over ours (theory) | R5:17 "produces a *new* JS `ArrayBuffer` object over the same bytes" |
| ObjC Turbo Module, `ArrayBuffer` as `NSMutableData *` (iOS) | ↑ ↓ | bytes | sync; async through `methodQueue` | sync `invokeSync`, async `invokeAsync` (R10 RCTTurboModule.mm:659, :664) | as R4:80: args copied, sync return zero-copy | yes | 0.87: "Add ArrayBuffer support to ObjC TurboModules" (R7:759); `NSMutableData *` restored in 0.88 (R7:563) | stable | ObjC module + Rust C ABI; `NSMutableData` over our bytes needs no-copy init (theory) | R7:563 "restoring `NSMutableData *` for ObjC TurboModule methods that take or return an `ArrayBuffer`" |
| Turbo Module `EventEmitter<T>` | ↓ | typed values; `ArrayBuffer` payload in C++ (R7:564) | events | emit from any thread under a mutex (R9 EventEmitter.h:96); delivered by `jsInvoker->invokeAsync(std::move(fn))` (R9 Function.h:75) | 0 with a `MutableBuffer` payload (theory) | yes, C++ only | `EventEmitter<ArrayBuffer>` "in 0.87 and it generated working code" (R7:564) | stable | C++ module, Rust callback into it (theory) | R26; R9 |
| Turbo Module primitive types (string, number, Object, Array, callbacks) | ↑ ↓ | text / maps: `ReadableMap`, `NSString`, `NSNumber` (R11:19–28) | sync, Promise, callback | as the rows above | base64 or a number array for bytes (theory) | gestures, small messages | New Architecture, default 0.76, only 0.82 (R12) | stable | TS spec, Kotlin / ObjC | R11 (codegen table lists no binary type; `ArrayBuffer` is in the generator, R4) |
| legacy bridge `NativeModules` (`RCT_EXPORT_METHOD`, `@ReactMethod`) through the interop layer | ↑ ↓ | serialised: "you can only pass serializable data from native code to JavaScript" (R14 android:567) | async; blocking-sync methods: "we do not recommend this" (R14 android:196) | "all native module async methods execute on one thread" (R14 android:1192); iOS: "React Native will create a separate GCD queue for it" (R14 ios:520) | ≥ 2, base64 (theory) | small messages | to 0.81; then interop only | Legacy Architecture: "0.81 or Expo SDK 54. These are the last versions that allow you to use the Legacy Architecture" (R12:38); interop kept "for the foreseeable future" (R12:52) | Java/ObjC | R13:31 "React Native needed to serialize and enqueue native functions calls with the bridge"; R19:61 `callFunction(... folly::dynamic &&arguments)` still in `cxxreact` (read) |
| Fabric native component (props) | ↑ | props of codegen types: Int32, Double, Float, boolean, string, ImageSource, Color… (R16 componentsUtils.js:164–263); no `ArrayBuffer` case (read) | async, at commit | "updates have to be performed on the main thread" (R15 ios:57); "native UI view updates are done on the main thread" (R15 ios:196) | — | no; small values | New Architecture | stable | TS spec; Kotlin `ViewManager` / ObjC++ `RCTViewComponentView` | R16; R11 |
| Fabric native commands (`codegenNativeCommands`) | ↑ | Int32, Double, Float, boolean, string, arrays; else "Unsupported param type" (R16 commands.js:63–105) | async call | the UI thread (theory) | — | no | New Architecture | stable | TS spec + native `receiveCommand` | R27:41 `codegenNativeCommands<NativeCommands>({` |
| Fabric component events (`DirectEventHandler`) | ↓ | small typed payloads (read, R16) | events | "the event is handled on a separate thread" (R15 android:138) | — | gestures, small messages | New Architecture | stable | as props | R15 |
| a native view hosting the GPU surface (`SurfaceView`/`TextureView`; a `UIView` with `CAMetalLayer`) under a Fabric component | none into JS: Rust paints | GPU | our render loop | view made on the main thread (R15); our render thread presents to the surface (theory; Android `ANativeWindow`, Apple `CAMetalLayer`, not checked here) | **0 into JS**; the frame never enters it | yes, the texture | not found as a React Native page: no `SurfaceView` or `CAMetalLayer` line in its docs (grep of `react-native-website/docs`) | — (theory) | the Fabric component + JNI/C ABI handing the surface to wgpu | *WA* §5.7 (the trial drew on the module's call thread); *WA* O32 (react-native-webgpu) |
| Nitro `ArrayBuffer` (HybridObject) | ↑ ↓ | bytes | sync / async | "not thread-safe" (R20:156); async callbacks need a `Dispatcher` (R21 worklets.md:48) | **0**: "Passing an `ArrayBuffer` between JS and native is zero-copy." (R20:8–9); C++ `ArrayBuffer::wrap(myData, 4096, ...)` "wrap (no copy)" (R20) | yes | V1 "requires React Native 0.88 or newer with the New Architecture" (R21); iOS 16 (R21:13) | third-party; latest 0.37.2, V1 only `1.0.0-nightly` (R24) | nitrogen spec, C++/Swift/Kotlin HybridObject over the Rust C ABI | R20; R21 callbacks.md:132 "callbacks are called asynchronously by default" |
| Nitro Hybrid View | ↑ props | as Fabric | async | main (theory) | — | no; hosts a `UIView` (R21 hybrid-views.md:30) | as Nitro | third-party | Swift/Kotlin view | R21 hybrid-views.md:43 "Nitrogen generates a React Native Fabric component for each Hybrid View." |
| react-native-worklets: worker runtime (`createWorkletRuntime`, `runOnRuntime`) | JS ↔ JS on another thread | serialised: `createSerializableArrayBuffer` (R22) | async | "on a separate worklet runtime on a separate thread" (R22 runOnRuntime.mdx:16) | **2** per hop: copied in (R23 .h:29 `data_(arrayBuffer.data(rt), ...)`) and out (R23 .cpp:17 `memcpy`) | yes, with two copies; a JSI host object crosses by `createSerializableHostObject` (R22), its own buffers then 0 (theory) | latest 0.15.0 (R24) | third-party | none native; a host object if bytes must stay ours | R22; R23 |
| shared memory between our core and JS | ↓↑ | memory | writes, no events | ours + JS thread, synchronised by us (R1:165) | 0 | yes | as `MutableBuffer` | stable (a pattern, not an API) | the `MutableBuffer` row, retained across calls | R1:162–166 "the region pointed to by data() may be modified by the user or the runtime"; `SharedArrayBuffer` in Hermes **not found** (not searched beyond jsi.h) |
| React Native `WebSocket` / `fetch` on loopback | ↓↑ | binary sent as base64: `NativeWebSocketModule.sendBinary(binaryToBase64(data), ...)` (R17 WebSocket.js:211); received `base64.toByteArray` (:252) | events | the networking module's, then JS | ≥ 3 (theory: socket, base64, decode) | yes, slowly | any | stable | a loopback server in Rust | R17 XMLHttpRequest.js:38 `'base64' \| 'blob' \| 'text'` |
| `<Image source={{uri: 'data:...base64'}}>` | ↓ | text (base64 PNG) | a prop | main | ≥ 3 + an encode (theory) | 8-bit image only (theory) | any | stable | encoder in Rust | R18:148 "You can use the `'data:'` URI scheme to use these images" |

Floors: Android `minSdk = "24"` (R25 libs.versions.toml:3); iOS `return '15.1'` (R25 helpers.rb:89) (read, main).

* **(1) A frame with no copy: yes** (*read*). A `jsi::ArrayBuffer` over our `MutableBuffer` is external memory in
  Hermes (R2:3193); a C++ Turbo Module returns it as is (R6:56–58); Nitro states "zero-copy" (R20:8–9). Java and ObjC
  Turbo Modules copy arguments (R4:80). The frame need not enter JS at all: our Rust paints a native view (*WA* §5.7).
  Pros: no copy, in one process. Cons: the buffer's lifetime and its synchronisation are ours (R1:165; R20:156). Needs:
  C++ beside the Rust, or Nitro (V1 needs 0.88, R21).
* **(2) Our core calling in from its own thread: yes, by posting, never directly** (*source*). JSI "cannot be used
  safely from multiple threads at once" (R1:688); a native thread hands a closure to `CallInvoker::invokeAsync` (R3:31)
  or a Turbo Module `EventEmitter` (R9), which runs it on the JS thread. Nitro's callbacks are asynchronous by default
  (R21). A worklet runtime is another JS thread, reached from JS, with copies (R23).
* **(3) A link a plain native app would not have:** no web view and no second process (*theory*, none found). The
  serialising bridge is gone since 0.82 (R12), but its interop layer remains (R12:52), primitive Turbo Module types and
  Fabric props are text or small values (R11, R16), and every call into JS goes through the one JS thread (R1, R3).
  With C++ JSI or Nitro the bytes cross as memory; the link is the JS thread hop, not a serialisation.

**Sources** (fetched 2026-12-25; `rn` = github.com/facebook/react-native@4c9d398adbf83248424fa1310bb216a3407ea253,
`rnw` = github.com/facebook/react-native-website@5c0e3fe15324bf8ce1e84dc28e682a44f1ff0f67, rendered at reactnative.dev)

* R1 rn:packages/react-native/ReactCommon/jsi/jsi/jsi.h (lines 162–235, 330–336, 685–700, 1553–1571)
* R2 github.com/facebook/hermes@859a8cef1d98c60f299fa9c95bcde744568dbde9:API/hermes/hermes.cpp (3180–3194, 3517)
* R3 rn:packages/react-native/ReactCommon/callinvoker/ReactCommon/CallInvoker.h
* R4 rn:packages/react-native-codegen/src/generators/modules/Utils.js (80–115)
* R5 rn:packages/react-native/ReactAndroid/src/main/java/com/facebook/react/bridge/ArrayBuffer.kt
* R6 rn:packages/react-native/ReactCommon/react/bridging/ArrayBuffer.h
* R7 rn:CHANGELOG.md (0.89.1 at line 3; 0.88.0 at 447; 0.87.0 at 672)
* R8 rn:CHANGELOG-0.7x.md (0.71.0 at line 4139)
* R9 rn:packages/react-native/ReactCommon/react/bridging/EventEmitter.h, Function.h
* R10 rn:packages/react-native/ReactCommon/react/nativemodule/core/platform/android/ReactCommon/JavaTurboModule.cpp; …/ios/ReactCommon/RCTTurboModule.mm
* R11 rnw:docs/appendix.md (https://reactnative.dev/docs/appendix)
* R12 rnw:website/blog/2025-10-08-react-native-0.82.mdx (https://reactnative.dev/blog/2025/10/08/react-native-0.82)
* R13 rnw:website/blog/2024-10-23-the-new-architecture-is-here.mdx
* R14 rnw:docs/legacy/native-modules-android.md, docs/legacy/native-modules-ios.md
* R15 rnw:docs/communication-android.md, docs/communication-ios.md
* R16 rn:packages/react-native-codegen/src/parsers/typescript/components/commands.js, componentsUtils.js
* R17 rn:packages/react-native/Libraries/WebSocket/WebSocket.js; Libraries/Network/XMLHttpRequest.js
* R18 rnw:docs/images.md
* R19 rn:packages/react-native/ReactCommon/cxxreact/NativeToJsBridge.h
* R20 github.com/mrousavy/nitro@970d7d4643acd7822a639aec907b1b52be48229a:docs/docs/types/array-buffers.md (https://nitro.margelo.com/docs/types/array-buffers)
* R21 nitro@970d7d4: docs/docs/getting-started/minimum-requirements.md, types/callbacks.md, guides/worklets.md, concepts/hybrid-views.md
* R22 github.com/software-mansion/react-native-reanimated@7aa72b34baea1157303601b421617f6263dfd87f:docs/docs-worklets/docs/ (tutorials/0-concurrency-model.mdx:23, threading/runOnRuntime.mdx, memory/createSerializableTyped.mdx, concepts/runtimeKinds.mdx)
* R23 reanimated@7aa72b3:packages/react-native-worklets/Common/cpp/worklets/SharedItems/Serializable/SerializableArrayBuffer.cpp, .h
* R24 https://registry.npmjs.org/ (`react-native` latest 0.89.1, nightly 0.90.0-nightly-20261225; `react-native-nitro-modules` latest 0.37.2, nightly 1.0.0-nightly.145; `react-native-worklets` latest 0.15.0)
* R25 rn:packages/react-native/gradle/libs.versions.toml; packages/react-native/scripts/cocoapods/helpers.rb
* R26 rnw:docs/the-new-architecture/pure-cxx-modules.md
* R27 rnw:docs/the-new-architecture/fabric-component-native-commands.md


## 2. Flutter

Fetched 2026-12-25. flutter/flutter at `bc1f407ef45d906508e3ac6ea83612030799b0db` (2026-12-24), dart-lang/sdk at
`39251cc9a906e0120066fb867773e3f159c06014` (2026-12-24), fzyzcjy/flutter_rust_bridge at `6ca5ad6141a1cd3c3f54af757e86b812bdc045d9`.
Pages read state "the documentation on this site reflects Flutter 3.50" (F8). Columns as *RW* §7.2; **dir** ↓ core to
Dart, ↑ Dart to core; **cp** a frame's copies counted from our core's buffer. Nothing measured. *WA* §5.8 already holds
the trial; this adds the channel list only. Paths shortened: `E/` = `engine/src/flutter/`, `A/` = `E/shell/platform/android/io/flutter/`, `D/` = `E/shell/platform/darwin/`.

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `dart:ffi` call (`@Native` / `lookupFunction`) into our C ABI | ↑ (return ↓) | binary: pointers, scalars, structs | a call that waits | the calling isolate's thread; the root isolate runs on the platform main thread (Android: "{@code disabled} is not supported on Android.", F36:193–194; iOS: "FLTEnableMergedPlatformUIThread=false is no longer allowed.", F35:233) | 0 (a pointer) **theory** | yes, as a pointer | Flutter 3.50: Android 24, iOS 15 (F10) | stable | a C ABI in Rust; Dart bindings (hand or FFIgen) | F2: "the generated bindings call native code without serialization overhead, you're responsible for managing native memory lifetimes and threading"; `isLeaf`: "small, short-running, non-blocking functions which are not allowed to call back into Dart" (F44:349–351) |
| `Pointer<Uint16>.asTypedList` (external typed data, optional finalizer) | ↓ | our memory as `Uint16List` | — (a view) | any isolate holding the pointer | **0** (source) | yes, 512×512×16-bit as is | finalizer `@Since('3.1')` (F44:994) | stable | Rust keeps the buffer alive until the finalizer | F21: "Creates a typed list view backed by memory in the address space." "The user has to ensure the memory range is accessible while using the returned list." "The address must be 2-byte aligned." (F44:979) |
| `NativeCallable.isolateLocal` | ↓ | as an FFI call | a sync call | "must be invoked from the same thread that created it"; "It will abort the process if invoked on any other thread." (F19; F44:381) | 0 (a pointer) **theory** | as a pointer | Dart 3.1 (F17 `@Since('3.1')`; F44:371) | stable | a C function pointer stored in Rust | F19 |
| `NativeCallable.listener` | ↓ | args as FFI values | an event; "only functions returning void are supported" | "can be invoked from any thread"; "the arguments will be sent over a SendPort to the Isolate that created the NativeCallable" (F18; F44:431–437) | 0 if a pointer is passed **theory**; "Resources passed to the callback … must be valid until the call completes" (F18) | as a pointer | Dart 3.1 (F17) | stable | as above, from a Rust thread | F18 |
| `NativeCallable.isolateGroupBound` | ↓ | as an FFI call | a sync call | "can be invoked from any thread"; "executed within the isolate group" (F20) | 0 **theory** | as a pointer | not found (F20, F44:424 carry no `@Since`) | "NOTE: This is an experimental feature and may change in the future." (F20; F44:423) | as above | F20: "an attempt to access any static or global field which is not shared between isolates in a group will result in a Error" |
| `Dart_PostCObject` to a `ReceivePort` (`SendPort.nativePort`; DL API) | ↓ | binary `Dart_CObject` | an event | "may be called on any thread when the VM is running" (F45:121–122) | **0** with `kExternalTypedData`, 1 with `kTypedData`: "The data for kTypedData is copied on message send … The ownership of data for kExternalTyped is passed to the VM" (F45:33–36) | yes | DL API: `F(Dart_PostCObject, …)` (dart_api_dl.h:55) | stable | Rust calls the DL symbol; a finalizer frees the frame | F45 |
| `Dart_NewNativePort` / `Dart_NewConcurrentNativePort` (a port answered in C) | ↑ | `Dart_CObject` | events | "then they will be dispatched to the provided native message handler" (F45:173–175); the concurrent one "using up to \|max_concurrency\| concurrent threads" (F45:190–192) | 0–1 as above **theory** | yes | DL API (dart_api_dl.h:59, 62) | stable | a C handler in Rust | F45 |
| flutter_rust_bridge (generated over the above) | ↓↑ | binary | calls (async by default, `#[frb(sync)]`), `Stream` via `StreamSink` (F48) | "Async Dart + Sync Rust: Dart is non-blocking, Rust uses thread pool"; "Sync Dart + Sync Rust: Dart is blocking, Rust is executed on main thread" (F48:6,8) | **0** for `Vec<u8>` async or stream: "when you are sending `Vec<u8>` … from Rust to Dart using asynchronous Dart mode or streaming in Android/iOS/… it automatically works"; sync mode "is possible" but not done: "feel free to open an issue about implementing this" (F47:11–17) | yes | not read | v2 current; "officially Flutter Favorite" (F50) | annotated Rust; generated Dart and Rust glue | F47, F48, F49: "Rust can call arbitrary Dart functions" |
| `MethodChannel` (Android: Kotlin/Java) | ↓↑ | binary via `StandardMessageCodec`: "booleans, numbers, Strings, byte buffers, Lists, and Maps" (F1); typed lists: `Uint8List`, `Int32List`, `Int64List`, `Float64List`, `Float32List`, no `Uint16List` (F40:318–324; F12) | an async call | handlers "invoked on the main thread" (F1); sends to Dart: "Methods marked with @UiThread must be executed on the main thread" thrown (F28:1361–1364, 1895–1899) | 2–3 **read/theory**: codec encode 1; Dart→host `MallocMapping::Copy` (F37:597); Java side "Flutter will copy the encoded message to Java's memory … at the cost of a copy" unless direct (F25:38–42); host→Dart >1000 B arrive as external `ByteData` (F38:77–83; F39:23) | possible, not by design | Flutter 3.50 floors (F10) | stable | a Kotlin plugin class + Dart; our core reached by JNI from Kotlin | F1, F12, F25, F28, F37 |
| `FlutterMethodChannel` (iOS: Swift/ObjC) | ↓↑ | as above; `Uint8List` ↔ "FlutterStandardTypedData(bytes: Data)" (F1) | an async call | "invoked on the UI thread" (F1); reply "can be invoked from any thread" (F32:204) | 2–3 **read/theory**: host→engine `CopyNSDataToMapping` (F34:29–31); engine→host `dataWithBytesNoCopy` (F34:36) after the Dart-side copy (F37:597) | possible, not by design | iOS 15 (F10) | stable | a Swift plugin + Dart; our core by C from Swift | F1, F32, F34 |
| `EventChannel` | ↓ (a stream) | as `MethodChannel` | events | Android sink methods `@UiThread` (F27:246, 255, 265); handler on a task queue if given: "Specifying null means execute on the platform thread" (F27:70–71) | as `MethodChannel` | small messages | as above | stable | a `StreamHandler` in Kotlin/Swift | F27 |
| `BasicMessageChannel` + `BinaryCodec` | ↓↑ | raw bytes: "unencoded binary messages represented using ByteData"; Android "be sure to use direct ByteBuffer … you will get empty ByteData objects in Dart" (F13) | async messages | as `MethodChannel` | 1–2 **read/theory** (no codec copy; F37:597, F25:38–42, F34:29–31) | possible | as above | stable | Kotlin/Swift handler | F13, F25 |
| task queue (`makeBackgroundTaskQueue`) | ↑ (host handlers) | as the channel | as the channel | host handler on "a background thread if using a Task Queue" (F1); "executes the tasks serially on a background thread" (F26:60) | as the channel | as the channel | not found (F1, F26) | stable | the queue passed to the channel | F1, F26 |
| `BackgroundIsolateBinaryMessenger` | ↑ then reply ↓ | as the channel | async | a non-root isolate; "you can't receive unsolicited messages from the host platform" (F6) | as the channel | as the channel | not read | stable | `RootIsolateToken` passed to the isolate | F6, F14 |
| Pigeon, platform channels | ↓↑ | `StandardMessageCodec` (F24) | async: "all calls across platform channel APIs (such as pigeon methods) are asynchronous" (F24) | "Main UI thread or custom background TaskQueue" (F24) | "Every value is encoded into one message and copied" (F24) | small | pigeon 31.1.0 | stable | a Dart schema; generated Kotlin/Swift/Dart | F24 |
| Pigeon, Native Interop (`useFfi` / `useJni`) | ↓↑ | "typed data cross directly" (F24) | calls, `Stream<T>` | "Direct execution on caller thread ( TaskQueue is not supported)" (F24) | 0 for typed data **source** (F24) | yes **theory** | "Flutter 3.50.0 or higher is strongly recommended" (F24) | "*Preview*" (F24) | as above | F24 |
| JNIgen (Android) / FFIgen for ObjC and Swift (iOS) | ↑ (callbacks ↓) | Java/ObjC objects | sync: "calling Android APIs directly and synchronously" (F4) | caller's; "UI-related Objective-C calls must run on the iOS main platform thread" (F5) | Java arrays: not read | not by design | not read | not labelled for Java, Kotlin, ObjC (F2); Swift without `@objc`: "package:swiftgen (experimental)" (F2) | generated Dart; Kotlin/Swift unchanged | F2, F4, F5 |
| `Texture` + `SurfaceProducer` (Android) | ↓ (our painter to the screen) | a GPU buffer | frames; "repainted autonomously … generally does not involve executing Dart code" (F11) | our thread draws into `getSurface()` **theory**; Flutter's image listener on `new Handler(Looper.getMainLooper())` (F30:569–570) | **0 CPU** **theory**; `ImageFormat.PRIVATE`, `HardwareBuffer.USAGE_GPU_SAMPLED_IMAGE` (F30:975–977) | yes, a GPU frame; formats a `Surface` takes: not read | ImageReader backend if "`SDK_INT >= API_LEVELS.API_29`" (F30:250–251), else SurfaceTexture; "Landed in version: 3.22", "In stable release: 3.24" (F9) | stable; "For Impeller, use of this API is recommended." (F9) | a Kotlin plugin: `createSurfaceProducer()`, the `Surface` to Rust (`ANativeWindow`), id to Dart | F9, F29:115–139, F30 |
| `Texture` + `createSurfaceTexture` (Android, older) | ↓ | GL texture | frames | frame listener "explicitly pass a Handler for the current thread" (F30:378–382) | 0 CPU **theory** | yes, GL | API 24 (F10) | "will continue to work … but are recommended to migrate" (F9) | Kotlin plugin; GL from Rust | F9, F29:79 |
| `Texture` + `FlutterTexture` `copyPixelBuffer` (iOS) | ↓ | `CVPixelBuffer` | pull: `textureFrameAvailable` "Must be called on the platform thread", then `copyPixelBuffer` "on the raster thread" (F31:55–57) | `registerTexture` on the platform thread (F31:49); our core must hop to main to signal **read** | **0 CPU** if IOSurface-backed **theory** | 8-bit only: `kCVPixelFormatType_32BGRA` or 420 YpCbCr8 biplanar, else "Unsupported pixel format" (F33:136–142) | iOS 15 (F10) | stable | a Swift class implementing `FlutterTexture`; Rust renders into the buffer (Metal) | F31, F33 |
| platform view, Android: TLHC (default), HC, HCPP | ↓ (a native view) | the view's own pixels | — | the view's; HC "Causes thread merging of raster & platform" (F7) | 0 of ours **theory**; TLHC "Renders to texture -> Uploads to Impeller"; HC "prior to Android 10 … copied each Flutter frame out of the graphic memory"; VD "additional intermediate graphic buffers" (F7) | yes: our `SurfaceView` / Vulkan swapchain **theory**; TLHC: "SurfaceViews lose accessibility" (F7) | HCPP "available starting from Flutter 3.44", "Android API 34 or later", Vulkan (F7) | TLHC, HC stable; HCPP "experimental" (F7) | a Kotlin `PlatformView` + `AndroidView`/`PlatformViewLink` | F7 |
| platform view, iOS: `UiKitView` | ↓ | the view's own pixels | — | UIKit main thread **theory** | 0 of ours **theory** | yes: a `CAMetalLayer` our wgpu draws **theory**; "ShaderMask and ColorFiltered widgets are not supported" (F8) | iOS 15 (F10) | stable; "iOS only uses Hybrid composition" (F8) | a Swift `FlutterPlatformView` + factory | F8 |
| isolate messages: `SendPort.send`, `Isolate.exit`, `TransferableTypedData` | Dart ↔ Dart | objects | events | between isolates | `send` "makes a copy of a mutable message"; `Isolate.exit` "sends the reference" (F6); TTD creation "will take time proportional to the number of bytes", sending "constant time" (F23; F46:1076–1080) | yes | not read | stable | Dart only | F6, F22, F23 |
| `decodeImageFromPixels` → `ui.Image` | ↓ (Dart to screen) | `Uint8List` | async callback | root isolate | ≥ 1 **theory** | `PixelFormat`: `rgba8888`, `bgra8888`, `rgbaFloat32`, `rFloat32`; no 16-bit integer (F15) | not read | stable | Dart only | F15, F16 |
| Flutter GPU `Texture.overwrite(ByteData)`; fragment shaders | ↓ (Dart to GPU) | `ByteData` | a call | root isolate | 1 upload **read** (F43:235) | formats include `r16g16b16a16Float`, `r32Float`, no 16-bit integer (F41:59–101); shaders: *WA* O38 | not read | off unless "Flutter GPU must be enabled via the Flutter GPU manifest setting" (F42:68–73) | Dart only | F41, F42, F43 |

* **(1) A frame with no copy: yes, both ways round.** Into Dart, `asTypedList` on a `Pointer<Uint16>` is "a typed list view
  backed by memory" (F21, **source**) and `Dart_PostCObject` hands over external typed data with no copy (F45:33–36,
  **source**); flutter_rust_bridge does this by itself for `Vec<u8>` in async or stream mode (F47, **source**). To the
  screen, a `Texture` over `SurfaceProducer` (Android) or an IOSurface `CVPixelBuffer` (iOS) that our wgpu painter fills
  takes no CPU copy (**theory**), and so does a platform view holding our own layer (**theory**). Cons: iOS's texture takes
  only BGRA8 or 8-bit YUV (F33:136–142, **read**), so the 16-bit sample is windowed to 8 bits in our painter first; every
  channel API (`MethodChannel`, `EventChannel`, Pigeon over channels) copies 2–3 times (**read**/theory) and has no
  `Uint16List` (F40:318–324, **read**).
* **(2) Our core calling in from its own thread: yes, asynchronously.** `NativeCallable.listener` and `Dart_PostCObject`
  accept any thread (F18, F45:121, **source**). A synchronous call from our thread needs `isolateGroupBound`, which is
  "experimental" (F20, **source**); `isolateLocal` "will abort the process" off its thread (F19, **source**). Host-side
  channel sends must run on the main thread, which Android enforces with an exception (F28:1895–1899, **read**). iOS's
  `textureFrameAvailable` "Must be called on the platform thread" (F31:55, **source**), so a frame painted on our thread
  costs one hop to main to be shown. On Android the `Surface` takes our thread's draw and Flutter hops itself
  (F30:569–570, **read**).
* **(3) A link a plain native app would not have.** Through `dart:ffi` there is none: same process, a C ABI, "without
  serialization overhead" (F2, **source**). But Dart's root isolate runs on the platform main thread (F35:233, F36:193,
  **read**), so a synchronous FFI call holds the interface (**theory**, as in *WA* §5.8). Platform channels add a
  serialisation and a main-thread hop (F1, F24, **source**). The `Texture` adds a Kotlin or Swift plugin, since textures are
  "created, managed, and updated using a platform-specific texture registry" (F11, **source**), plus Impeller's compositing
  pass over our frame (**theory**). No web view, no second process. Needs: a C ABI in Rust, and a texture or platform-view
  plugin in each of Kotlin and Swift.

Sources (fetched 2026-12-25)

* F1 https://docs.flutter.dev/platform-integration/platform-channels
* F2 https://docs.flutter.dev/interop
* F3 https://docs.flutter.dev/platform-integration/android/c-interop (and `/ios/c-interop`: both serve "Bind to native code using the legacy FFI plugin template"; "Since Flutter 3.38, we recommend using the package_ffi template with build hooks")
* F4 https://docs.flutter.dev/interop/jnigen
* F5 https://docs.flutter.dev/interop/ffigen
* F6 https://docs.flutter.dev/perf/isolates
* F7 https://docs.flutter.dev/platform-integration/android/platform-views
* F8 https://docs.flutter.dev/platform-integration/ios/platform-views
* F9 https://docs.flutter.dev/release/breaking-changes/android-surface-plugins
* F10 https://docs.flutter.dev/reference/supported-platforms ("Android … Supported 24 to 37"; "iOS … Supported 15 to 27")
* F11 https://api.flutter.dev/flutter/widgets/Texture-class.html
* F12 https://api.flutter.dev/flutter/services/StandardMessageCodec-class.html
* F13 https://api.flutter.dev/flutter/services/BinaryCodec-class.html
* F14 https://api.flutter.dev/flutter/services/BackgroundIsolateBinaryMessenger-class.html
* F15 https://api.flutter.dev/flutter/dart-ui/PixelFormat.html
* F16 https://api.flutter.dev/flutter/dart-ui/decodeImageFromPixels.html
* F17 https://api.dart.dev/dart-ffi/NativeCallable-class.html
* F18 https://api.dart.dev/dart-ffi/NativeCallable/NativeCallable.listener.html
* F19 https://api.dart.dev/dart-ffi/NativeCallable/NativeCallable.isolateLocal.html
* F20 https://api.dart.dev/dart-ffi/NativeCallable/NativeCallable.isolateGroupBound.html
* F21 https://api.dart.dev/dart-ffi/Uint16Pointer/asTypedList.html
* F22 https://api.dart.dev/dart-isolate/Isolate/exit.html
* F23 https://api.dart.dev/dart-isolate/TransferableTypedData-class.html
* F24 https://pub.dev/packages/pigeon (31.1.0)
* F25 flutter/flutter@bc1f407e:`A/plugin/common/BinaryCodec.java`
* F26 flutter/flutter@bc1f407e:`A/plugin/common/BinaryMessenger.java`
* F27 flutter/flutter@bc1f407e:`A/plugin/common/EventChannel.java`
* F28 flutter/flutter@bc1f407e:`A/embedding/engine/FlutterJNI.java`
* F29 flutter/flutter@bc1f407e:`A/view/TextureRegistry.java`
* F30 flutter/flutter@bc1f407e:`A/embedding/engine/renderer/FlutterRenderer.java`
* F31 flutter/flutter@bc1f407e:`D/common/framework/Headers/FlutterTexture.h`
* F32 flutter/flutter@bc1f407e:`D/common/framework/Headers/FlutterChannels.h`
* F33 flutter/flutter@bc1f407e:`D/graphics/FlutterDarwinExternalTextureMetal.mm`
* F34 flutter/flutter@bc1f407e:`D/common/buffer_conversions.mm`
* F35 flutter/flutter@bc1f407e:`D/ios/framework/Source/FlutterDartProject.mm`
* F36 flutter/flutter@bc1f407e:`A/embedding/engine/flags/FlutterEngineFlags.java`
* F37 flutter/flutter@bc1f407e:`E/lib/ui/window/platform_configuration.cc`
* F38 flutter/flutter@bc1f407e:`E/lib/ui/window/platform_message_response_dart.cc`
* F39 flutter/flutter@bc1f407e:`E/third_party/tonic/typed_data/dart_byte_data.cc` (`kExternalSizeThreshold = 1000`)
* F40 flutter/flutter@bc1f407e:`packages/flutter/lib/src/services/message_codecs.dart`
* F41 flutter/flutter@bc1f407e:`E/lib/gpu/lib/src/formats.dart`
* F42 flutter/flutter@bc1f407e:`E/lib/gpu/context.cc`
* F43 flutter/flutter@bc1f407e:`E/lib/gpu/lib/src/texture.dart`
* F44 dart-lang/sdk@39251cc9:`sdk/lib/ffi/ffi.dart`
* F45 dart-lang/sdk@39251cc9:`runtime/include/dart_native_api.h` (and `dart_api_dl.h`:55, 59)
* F46 dart-lang/sdk@39251cc9:`sdk/lib/isolate/isolate.dart`
* F47 fzyzcjy/flutter_rust_bridge@6ca5ad61:`website/docs/guides/types/translatable/zero-copy.md`
* F48 fzyzcjy/flutter_rust_bridge@6ca5ad61:`website/docs/guides/concurrency/overview.md`
* F49 fzyzcjy/flutter_rust_bridge@6ca5ad61:`website/docs/guides/direction/rust-call-dart.md`
* F50 https://cjycode.com/flutter_rust_bridge/

## 3. .NET MAUI

Android and iOS share every C# channel; they part at the native view (rows 6–7) and at library linking (row 1).

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 P/Invoke `[DllImport]` to our C ABI | ↑ | binary: pointers, blittable values | a call that waits | the C# caller's thread | 0: arrays of blittable primitives are "pinned by the marshaller instead of being copied to an intermediate buffer" (M5) | yes, both ways by pointer | .NET (M1); iOS static lib: `__Internal` (M8, M9) | stable | Rust `extern "C"` + a C# `static extern`; Android `.so` as `AndroidNativeLibrary` (M12), iOS `.a`/xcframework as `NativeReference` (M10) | M1 "P/Invoke is a technology that allows you to access structs, callbacks, and functions in unmanaged libraries"; M4 "On Unix-based platforms, the runtime will also try prepending lib ."; M9 (macios `src/Foundation/NSThread.cs:37`) `[DllImport ("__Internal")]` *read*; M8 "P/Invokes to methods in statically linked libraries (where the dll name is `__Internal`" |
| 2 `[LibraryImport]` (source-generated P/Invoke) | ↑ | as row 1 | call | as row 1 | as row 1 (*theory*: same blittable rule) | yes | .NET 7 (M3) | stable | as row 1, `static partial` | M3 "The P/Invoke source generator, included with the .NET 7 SDK and enabled by default, looks for LibraryImportAttribute on a static and partial method" |
| 3 our pointer seen as `Span<byte>` / `byte*` | ↓ | memory | — | any | 0: a span over our memory (*theory* from M6) | yes (CPU buffer) | not found (M6's applies-to list not served) | stable | Rust returns ptr+len and a release fn; C# `new Span<ushort>(p, n)` in `unsafe` | M6 "Creates a new Span<T> object from a specified number of T elements starting at a specified memory address." |
| 4 callback: `[UnmanagedCallersOnly]` + `delegate* unmanaged` | ↓ (core calls C#) | blittable args only | event, sync on the caller's stack | **our native thread**: CoreCLR "Native code calls managed code on a native thread which is not yet associated with a managed thread (via "reverse p/invoke"" creates a managed thread (M14); Mono's wrapper "is special cased in the JIT so it works in native-to-managed wrappers in unattached threads" (M15, *read*) | 0 if it passes ptr+len (*theory*) | yes as a pointer; UI work must hop to the main thread (M13) | not found (M7 applies-to not served) | stable | Rust holds an `extern "C" fn` pointer; C# a static method | M7 "Any method marked with UnmanagedCallersOnlyAttribute can be directly called from native code"; "Must only have blittable arguments."; M13 "call the static MainThread.BeginInvokeOnMainThread method" |
| 5 callback: delegate marshalled to fn ptr (iOS AOT: `[MonoPInvokeCallback]`) | ↓ | as row 4 | event | as row 4 | as row 4 | as row 4 | Xamarin-era, kept in .NET for iOS (M11) | stable | as row 4 + the attribute | M1 "you define a delegate that matches the signature and pass that into the external method. The runtime will take care of everything else."; M11 "with pure Ahead of Time compilation the compiler needs to know which methods will be called from the unmanaged code" |
| 6 handler hosting our native view — **iOS** `UIView` whose `layerClass` is `CAMetalLayer` | ↑ (C# hands the layer's handle to the core once) | a handle | call once, then the core presents | the core's paint thread presents to the layer (*theory*: as in *WA* §5.9); handler setup on the UI thread | 0 into C#: the frame never enters C# (*theory*) | **yes, GPU** (Metal, our wgpu) | MAUI (M16); `CAMetalLayer` bound (M17, *read*) | stable | C#: `ViewHandler<TVirtualView,TPlatformView>` + a `UIView` subclass with `[Export("layerClass")]` (M18); Rust: wgpu surface from the layer pointer | M16 "CreatePlatformView , which should create and return the native view that implements the cross-platform control"; M18 "the developer extends UIView, exporting the "layerClass" selector"; M17 (`src/coreanimation.cs:1346`) `interface CAMetalLayer {` |
| 7 handler hosting — **Android** `SurfaceView` → `ANativeWindow` | ↑ once | a JNI handle | call once | as row 6 | 0 into C# (*theory*) | **yes, GPU** (Vulkan) | MAUI (M16) | stable | C#: handler + `SurfaceView`, passes `JNIEnv.Handle` and the surface's handle to Rust over row 1, Rust calls `ANativeWindow_fromSurface` (*theory*) | M19 (`JNIEnv.cs:28`) `public static IntPtr Handle => JniEnvironment.EnvironmentPointer;` *read*; C2 "A pointer can be obtained using ANativeWindow_fromSurface() ." |
| 8 Java/Obj-C bindings (incl. Native Library Interop wrapper) | ↓↑ | typed; "primitive types" fit best | call / event | the platform's | not read | not read for bulk bytes | .NET 9 for `@(XcodeProject)` (M10) | stable | a Kotlin/Swift wrapper + generated C# | M2 "create your own abstraction or thin "wrapper" with a simplified API surface to the native SDKs"; "When wrappers involve only primitive types that .NET supports, existing binding tools can generate reliable definitions" |
| 9 `GraphicsView` + `PlatformImage` / `Image` from a stream | ↓ (C# to screen) | encoded image bytes | call (redraw) | UI thread (*theory*) | ≥2: into a stream, then decoded (*theory*) | an 8-bit encoded image only: "The standard platform image formats are supported" (M21) | MAUI | stable | C#: encode our frame, `PlatformImage.FromStream` | M20 "You can load images from a stream by the FromStream method, or from a byte array using the PlatformImage constructor." |
| 10 `HybridWebView` JS↔C# invoke | ↓↑ | **text: JSON** | async calls; `RawMessageReceived` event | the web view's page + the UI thread (*theory*) | ≥3 + base64 (*theory*) | messages; a frame only as text | .NET 9 (M23) | stable | C# target + JS | M22 "Internally, parameters and return values are JSON encoded."; the JS side builds `` `${window.location.origin}/__hwvInvokeDotNet?data=${encodeURIComponent(message)}` `` |
| 11 `HybridWebView`/`BlazorWebView` `WebResourceRequested` | ↓ (C# answers the page's fetch) | binary `Stream` | the page's request, answered | the web view's network thread (*theory*); "Avoid long-running work" (M22) | ≥2 (*theory*) | yes as bytes, into a web view (then *RW*'s routes) | .NET 10 (M24) | stable | C# handler + page `fetch` | M22 "provide a response via SetResponse(statusCode, statusDescription, contentType, streamOrTaskOfStream)"; "Android does not support custom schemes."; "iOS and Mac Catalyst do not allow interception of http and https requests." |

* **(1) A frame with no copy: yes (*theory*).** Two ways: our core paints its own `CAMetalLayer` / `Surface` hosted by a
  handler (rows 6–7), so no frame enters C#; or C# reads our buffer through a `Span` over our pointer (row 3) and hands
  pinned arrays back (row 1, M5). Pros: plain P/Invoke, no generator. Cons: `unsafe` C#, the lifetime contract is ours.
  Needs: one simulator build proving `__Internal` against our `.a` under today's .NET for iOS (the macios docs carry
  Xamarin.iOS wording, M8; current `NativeReference` accepts `.a`, M10).
* **(2) Our core calling from its own thread: yes (source).** A reverse P/Invoke on an unattached native thread makes it a
  managed thread on CoreCLR (M14) and is special-cased on Mono (M15); on iOS's AOT the target must be declared (M7/M11).
  UI changes hop to the main thread (M13).
* **(3) A forced link: none on the frame path (*theory*).** C# → Rust is an in-process native call (row 1); the web view
  and its JSON appear only if we choose rows 10–11. The one link a plain native app lacks is the C# runtime itself and the
  P/Invoke boundary in each direction.

**Sources (M)**, fetched 2026-12-25:
M1 learn.microsoft.com/en-us/dotnet/standard/native-interop/pinvoke ·
M2 …/dotnet/communitytoolkit/maui/native-library-interop/ ·
M3 …/dotnet/standard/native-interop/pinvoke-source-generation ·
M4 …/dotnet/standard/native-interop/native-library-loading ·
M5 …/dotnet/standard/native-interop/best-practices ·
M6 …/dotnet/api/system.span-1.-ctor ·
M7 …/dotnet/api/system.runtime.interopservices.unmanagedcallersonlyattribute ·
M8 dotnet/macios@0ce48694987fcd2d21d3f4562c42b0fe988b29cd:docs/website/mtouch-errors.md:2940-2942 ·
M9 same@:src/Foundation/NSThread.cs:37; src/Foundation/FieldAttribute.cs:47 ("Use "__Internal" for referencing symbols on libraries that are statically linked with your application.") ·
M10 same@:docs/building-apps/build-items.md:398-410 ("Static libraries (`*.a`)."); docs/native-library-interop.md:27 ("Starting in .NET 9, the .NET for iOS, Mac Catalyst, macOS, and tvOS SDKs support building Xcode framework projects") ·
M11 same@:docs/api/ObjCRuntime/MonoPInvokeCallbackAttribute.xml:11-19 ·
M12 dotnet/android@51ac5249887250ec850e41844e145a9f96d6457c:Documentation/docs-mobile/building-apps/build-items.md:406-410 ·
M13 learn.microsoft.com/en-us/dotnet/maui/platform-integration/appmodel/main-thread ·
M14 dotnet/runtime@ba7e71b3cf9c1489c4fe0d96563e12be3312be7e:docs/design/coreclr/botr/threading.md:45 ·
M15 same@:src/mono/mono/metadata/marshal-lightweight.c:703-709 ·
M16 learn.microsoft.com/en-us/dotnet/maui/user-interface/handlers/create (ms.date 2026-03-24) ·
M17 dotnet/macios@0ce48694…:src/coreanimation.cs:1346 ·
M18 same@:docs/api/UIKit/UIView.xml:425-433 ·
M19 dotnet/android@51ac5249…:src/Mono.Android/Android.Runtime/JNIEnv.cs:28 ·
M20 learn.microsoft.com/en-us/dotnet/maui/user-interface/graphics/images ·
M21 …/dotnet/maui/user-interface/controls/image ·
M22 …/dotnet/maui/user-interface/controls/hybridwebview (ms.date 2026-07-08) ·
M23 …/dotnet/maui/whats-new/dotnet-9 (lists HybridWebView) ·
M24 …/dotnet/maui/whats-new/dotnet-10 ("You can now intercept and respond to web requests made from BlazorWebView and HybridWebView").
Supported-platform floors: *WA* O43 (re-fetched as …/dotnet/maui/supported-platforms; unchanged).


## 4. Capacitor (9.2.1, ionic-team/capacitor@3172354a)

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Android** plugin call, JS→native: rides `addWebMessageListener`, falls back to `addJavascriptInterface` | ↑ | **text, JSON**: `win.androidBridge.postMessage(JSON.stringify(data))` (P1 native-bridge.ts:915); docs: "A client can send any data that can be JSON serialized" (P10) | event; the plugin answers by promise | listener on the UI thread (*RW* A1), then posted to one `HandlerThread("CapacitorPlugins")` (P2 Bridge.java:126, `taskHandler.post(currentThreadTask)` :835) | ≥ 4 (base64 in JSON, *theory*) | only as base64 in JSON (*theory*); no texture | minSdk 26 (P2 build.gradle:40); `@since 4.5.0` for the switch (P12) | stable; legacy kept: "Use legacy addJavascriptInterface instead of the new and more secure addWebMessageListener" (P12) | a Kotlin/Java `Plugin` class + `@PluginMethod`, a TS `registerPlugin` | read P2 MessageHandler.java:29-45: `WebViewCompat.addWebMessageListener(webView, "androidBridge", …)`, else `webView.addJavascriptInterface(this, "androidBridge")` |
| plugin result / `notifyListeners` event, native→JS: `JavaScriptReplyProxy.postMessage(String)`, else `evaluateJavascript` | ↓ | **text, JSON**: `javaScriptReplyProxy.postMessage(data.toString())` (P2 MessageHandler.java:97); "resolve() … supports JSON-serializable data types" (P10) | event (listeners are kept calls: `call.resolve(data)` per listener, Plugin.java:540) | caller's thread for the reply proxy (read: no hop in :96-97), though P14 marks the class "@UiThread public abstract class JavaScriptReplyProxy" (fetched 2026-12-25): a plugin answering from the `CapacitorPlugins` thread or ours breaks it, and what WebView then does is not read; legacy hops: `webView.post(() -> webView.evaluateJavascript(runScript, null))` (:115) | ≥ 4 (*theory*) | as above | as above | stable | `call.resolve(JSObject)` | read P2 MessageHandler.java:113-115: `"window.Capacitor.fromNative(" + data.toString() + ")"` |
| `bridge.eval` / `triggerJSEvent` | ↓ | script text | a call, async | "This method executes on the main thread automatically" (P2 Bridge.java:845); any thread may call (posts to main looper, :850-851) | string; base64 for bytes | text only | 1.x (*not checked*) | stable | Java | read P2 Bridge.java:849-851 |
| local server: `shouldInterceptRequest` → `WebViewLocalServer` (`https://localhost`, `/_capacitor_file_/`) | ↓ (the ask in the URL) | **binary stream** | a request | "invoked on a background thread … may be called on more than one thread" (P2 WebViewLocalServer.java:71-74) | 4–5 (*LL*, as *RW*'s scheme row) | yes, as a fetched body | minSdk 26 | stable; serves files/assets; no public per-plugin route API found (`setRouteProcessor` is package-private, Bridge.java:1473); the app may replace the client: `public void setWebViewClient(BridgeWebViewClient client)` (:1456) | a `BridgeWebViewClient` subclass, or files served via `convertFileSrc` (P11: "`file:///path/to/device/file` must be rewritten as `http://localhost/_capacitor_file_/…`") | read P2 BridgeWebViewClient.java:22-23 |
| CapacitorHttp (patched `fetch`/XHR through `/_capacitor_http_interceptor_`) | ↓↑ | response a **binary stream** (Android, WebViewLocalServer.java:179-190); request body **base64**: `data: uint8ArrayToBase64(encodedData)` (P1 native-bridge.ts:92); plugin form returns base64: `case ARRAY_BUFFER: case BLOB: return readStreamAsBase64(stream)` (HttpRequestHandler.java:258-260) | a request | WebView's IO pool | as the scheme row | yes (response) | P13: "native http support via patching fetch and XMLHttpRequest" | stable, off by default: "the patching of window fetch and XMLHttpRequest to use native libraries is disabled" (P13) | none: it reaches the network, not our core | P13 |
| a native view the plugin adds beside the web view | — | our memory | — | ours | **0** (*theory*) | yes, texture/surface ours | — | plain platform API, not a Capacitor channel | `bridge.getWebView()` / `getActivity()` (P2 Bridge.java:491,509) | read |
| **iOS** plugin call, JS→native: `WKScriptMessageHandler` named `bridge` | ↑ | **the six plist types, no binary**: `win.webkit.messageHandlers.bridge.postMessage(data)` (P1 :925) | event | delivered on the main thread (*RW*, not read here); work on a serial queue: `DispatchQueue(label: "bridge")` (P3 CapacitorBridge.swift:124), `dispatchQueue.async` (:474) | ≥ 4 (*theory*) | base64 only; `JSValue` has no `Data`: `extension String/Bool/Int/Float/Double/NSNumber/NSNull/Array/Date/Dictionary: JSValue` (P3 JSTypes.swift:5-14) | `platforms: [.iOS(.v16)]` (P3 Package.swift:7) | stable | Swift `CAPPlugin` + `CAPBridgedPlugin` | read P3 WebViewDelegationHandler.swift:22 `contentController.add(self, name: handlerName)`; :194 |
| plugin result / event, native→JS: `evaluateJavaScript` | ↓ | **text, JSON** (`JSONSerialization`, JSResultSerialization.swift:27) | a call | "`DispatchQueue.main.async { self.webView?.evaluateJavaScript(`" (P3 CapacitorBridge.swift:532-533): any thread may resolve | ≥ 4 (*theory*); bytes as base64 (`static func data(base64EncodedOrDataUrl:)`, Data+Capacitor.swift:4) | as above | 16 | stable | `call.resolve([...])` | read |
| `WKURLSchemeHandler` `WebViewAssetHandler` (`capacitor://localhost`) | ↓ | **binary stream** | a request | handler answers on main (`DispatchQueue.main.async`, WebViewAssetHandler.swift:181) | 3–4 (*LL* §2.2) | yes, as a fetched body | 16 | stable; `iosScheme … @default capacitor` (P12) | subclass `open class WebViewAssetHandler` (:6), or `open func webViewConfiguration(for:)` in `CAPBridgeViewController` (:126) to add our own `setURLSchemeHandler` | read P3 CAPBridgeViewController.swift:302 |
| CapacitorHttp (iOS) | ↓↑ | response body binary through the scheme task; request body base64 (as Android) | a request | `URLSession` delegate queue, then main (:181) | as above | yes | 16 | stable, off by default (P13) | none | read WebViewAssetHandler.swift:40-45 |
| shared memory page↔native | — | — | — | — | — | — | **not found** in the tree (grep `SharedArrayBuffer`, `addBuffer`: no hit in sources) | — | — | grep of P1–P3 |

* **(1) No-copy frame: no** (*theory*). Plugin calls and events are JSON text on both phones (P10, P1:915/925); bytes go as
  base64 (P1:92, HttpRequestHandler.java:260). The binary routes are the scheme handlers, at 3–5 copies (*LL*). Zero
  copies only with a native view of our own beside the web view, which is not Capacitor's channel.
* **(2) Our thread calling in: accepted by Capacitor's code, not by WebView's contract** (*read*). Android `resolve` →
  `javaScriptReplyProxy.postMessage` from the calling thread with no hop (MessageHandler.java:96-97, PluginCall.java
  `resolve`, at the pin and on `main`, fetched 2026-12-25), while P14 marks the class `@UiThread` (*corrected
  2026-12-25*: this said that need was **not found**); only the legacy `evaluateJavascript` path posts, and `eval`
  posts to the main looper (Bridge.java:850-851); iOS `toJs` hops to main (CapacitorBridge.swift:532). Plugin methods run on one framework thread
  per side (Bridge.java:126; CapacitorBridge.swift:124), not ours.
* **(3) Forced link: yes** — a web view (a renderer process) and a JSON bridge on every call; the Rust core sits behind a
  Kotlin/Swift plugin (JNI / C ABI) the framework does not write for us.

Sources (fetched 2026-12-25): P1 ionic-team/capacitor@3172354ac115f0adeedf6bc1b2465f18b7bd4c0b:core/native-bridge.ts ·
P2 same@:android/capacitor/{build.gradle, src/main/java/com/getcapacitor/{MessageHandler,Bridge,BridgeWebViewClient,WebViewLocalServer,Plugin}.java, …/plugin/util/HttpRequestHandler.java} ·
P3 same@:ios/{Package.swift, Sources/Capacitor/{CapacitorBridge,WebViewDelegationHandler,JSTypes,JSResultSerialization,Data+Capacitor,WebViewAssetHandler,CAPBridgeViewController}.swift} ·
P10 https://capacitorjs.com/docs/plugins/android and /docs/plugins/ios ("A client can send any data that can be JSON serialized, such as numbers, text, booleans, objects, and arrays") ·
P11 https://capacitorjs.com/docs/core-apis/web · P12 https://capacitorjs.com/docs/config · P13 https://capacitorjs.com/docs/apis/http (v9) ·
P14 https://developer.android.com/reference/androidx/webkit/JavaScriptReplyProxy ("Post a String message to the injected JavaScript object which sent this JavaScriptReplyProxy").


## 5. Cordova (cordova-android 15.1.1-dev @502e1367; cordova-ios 8.2.1-dev @4bb91edc)

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Android** exec `JS_OBJECT`: `addJavascriptInterface(exposedJsApi, "_cordovaNative")` | ↑, sync return of queued replies | **text, JSON**; ArrayBuffer → base64: "`// Process any ArrayBuffers in the args into a string.`" `args[i] = base64.fromArrayBuffer(args[i])` (V1 exec.js:82-86) | **a synchronous call**: `public String exec(…)` returns pending messages (V2 SystemExposedJsApi.java:41) | the JavaBridge background thread (*RW* A1); docs: "it runs on the WebCore thread, as does the execute method" (V10) | ≥ 4 (*theory*) | base64 only | `MIN_SDK_VERSION: 24` (V2 cdv-gradle-config-defaults.json:2) | stable, default | Java `CordovaPlugin.execute` + JS `cordova.exec` | read V2 SystemWebViewEngine.java:247 |
| exec `PROMPT`: `onJsPrompt` | ↑, sync | text | a synchronous call | "Unlike the @JavascriptInterface bridge, this method is always called on the UI thread." (V2 SystemWebChromeClient.java:137) | as above | base64 only | API 1 | fallback: "If argsJson was received by Java as null, try again with the PROMPT bridge mode." (V1 exec.js:96); used for init `prompt('', 'gap_init:' + …)` (:110) | none | read |
| native→JS `EVAL_BRIDGE` (default) | ↓ | script text; ArrayBuffer as `cordova.require('cordova/base64').toArrayBuffer('…')` (V2 NativeToJsMessageQueue.java:521-524) from `Base64.encodeToString(data, Base64.NO_WRAP)` (PluginResult.java:83) | a call | "`/** Uses webView.evaluateJavascript to execute messages. */`" posted `runOnUiThread` (:363-380) | ≥ 3 (*theory*) | base64 only | default: `nativeToJsBridgeMode = nativeToJsModes.EVAL_BRIDGE` (exec.js:56) | stable | `callbackContext.sendPluginResult` — docs: "`success (); // Thread-safe`" (V10) | read |
| native→JS `POLLING` (replies returned by exec / `retrieveJsMessages`) | ↓ | text, packed `'A'`+base64 for ArrayBuffer (:463-465) | rides the ↑ sync call | JavaBridge thread | as above | base64 only | — | kept: "Polls for messages using the JS->Native bridge." (exec.js:44) | none | read SystemExposedJsApi.java:53 |
| native→JS `ONLINE_EVENT` (toggles `setNetworkAvailable` so JS polls) | ↓ (a nudge) | no bytes | event | `delegate.runOnUiThread` (:331) | — | no | — | registered (SystemWebViewEngine.java:110); JS notes "For the ONLINE_EVENT to be viable, it would need to intercept all event listeners" (exec.js:49-51) | none | read |
| native→JS `LOAD_URL` | ↓ | script URL | a call | `runOnUiThread` (:302) | — | text | — | "For LOAD_URL to be viable, it would need to have a work-around for the bug where the soft-keyboard gets dismissed" (exec.js:46-47) | none | read CordovaWebViewImpl.java:116 |
| `WebViewAssetLoader` on `https://localhost` + plugin `getPathHandler()` (`shouldInterceptRequest`) | ↓ | **binary stream** | a request | WebView's IO pool (*RW*) | 4–5 (*LL*) | yes, as a fetched body | cordova-android 10+ (*not checked*) | stable: "Allow plugins to supply a PathHandler for the WebViewAssetHandler" (V2 CordovaPlugin.java:458) | a `CordovaPluginPathHandler` returning `WebResourceResponse` | read SystemWebViewClient.java:76-87, :437-438 |
| a native view beside the web view | — | our memory | — | ours | 0 (*theory*) | yes | — | platform API | `View getView()` (CordovaWebView.java:42) | read |
| **iOS** exec: `WKScriptMessageHandler` named `cordova` | ↑ | plist types; ArrayBuffer as `{CDVType: 'ArrayBuffer', data: base64.fromArrayBuffer(arg)}` (V3 exec.js:33-37) → `NSData initWithBase64EncodedString` (CDVInvokedUrlCommand.m:92); docs: "any ArrayBuffer the JavaScript sends to a native side will be converted to NSData*" (V11) | event | "Plugin methods ordinarily execute in the same thread as the main interface." (V11); queue yields at `MAX_EXECUTION_TIME = .008; // Half of a 60fps frame.` (CDVCommandQueue.m:32) | ≥ 4 (*theory*) | base64 only | `.iOS(.v13)` (V3 Package.swift:27) | stable | ObjC/Swift `CDVPlugin` | read V3 CDVWebViewEngine.m:29,218,499-507 |
| native→JS `evaluateJavaScript` (`nativeCallback`) | ↓ | text, JSON; `messageAsArrayBuffer` → `@"CDVType" : @"ArrayBuffer", @"data" :[data base64EncodedStringWithOptions:0]` (CDVPluginResult.m:53-57) | a call | "`// The sendPluginResult method is thread-safe`" (V11); off-main it hops: `performSelectorOnMainThread:@selector(evalJsHelper2:)` (CDVCommandDelegateImpl.m:103-104) | ≥ 3 | base64 only | 13 | stable | `[self.commandDelegate sendPluginResult:…]`; `runInBackground` = global queue (:169-171) | read :144 |
| `WKURLSchemeHandler` `CDVURLSchemeHandler` (`app://localhost`) + plugin `overrideSchemeTask:` | ↓ | **binary stream** (`didReceiveData:`, CDVURLSchemeHandler.m:168) | a request | main run loop (*RW* a1) | 3–4 (*LL*) | yes, as a body | 13 | stable: "You can create your own custom schemes or custom loading code … by implementing the `- (BOOL) overrideSchemeTask: (id <WKURLSchemeTask>)urlSchemeTask` method in a plugin." (V11) | a plugin method | read CDVWebViewEngine.m:180 `scheme = @"app";`, :237 |
| extra `WKScriptMessageHandler`s from settings | ↑ | plist types | event | main | — | no binary | 13 | in code, undocumented (*not found* in V11) | an object conforming to `WKScriptMessageHandler` | read CDVWebViewEngine.m:420-427 |
| shared memory page↔native | — | — | — | — | — | — | **not found** (grep of V1–V3) | — | — | — |

* **(1) No-copy frame: no** (*theory*). Every exec and plugin result is JSON text; ArrayBuffer crosses as base64 both ways
  on both phones (V1:85, V2 PluginResult.java:83, V3 CDVPluginResult.m:57, V11). Binary only via the scheme/path
  handlers (3–5 copies, *LL*), or zero with a native view outside the page.
* **(2) Our thread calling in: yes** (*source*): `sendPluginResult` is "Thread-safe" (V10) / "thread-safe" (V11); it
  queues and hops to the UI/main thread (NativeToJsMessageQueue.java:375; CDVCommandDelegateImpl.m:104). On Android
  `execute` itself runs on the JavaBridge thread and should hand work to `cordova.getThreadPool()` (V10).
* **(3) Forced link: yes** — a web view and a JSON+base64 bridge, with Android's JS→native call synchronous
  (`addJavascriptInterface` blocks the page, *RW* A1); the Rust core behind a Java/ObjC plugin via JNI / C ABI.

Sources (fetched 2026-12-25): V1 apache/cordova-android@502e1367f49ba977a97dbf1f8a0de6b58c07f8b6:cordova-js-src/exec.js ·
V2 same@:framework/{cdv-gradle-config-defaults.json, src/org/apache/cordova/{NativeToJsMessageQueue,PluginResult,CordovaPlugin,CordovaWebView,CordovaWebViewImpl}.java, …/engine/{SystemWebViewEngine,SystemExposedJsApi,SystemWebChromeClient,SystemWebViewClient}.java} ·
V3 apache/cordova-ios@4bb91edcd8b43a569e1d3ec891a4c5d2060136be:{Package.swift, cordova-js-src/exec.js, CordovaLib/Classes/Private/Plugins/CDVWebViewEngine/{CDVWebViewEngine,CDVURLSchemeHandler}.m, CordovaLib/Classes/Public/{CDVPluginResult,CDVInvokedUrlCommand,CDVCommandQueue}.m, CordovaLib/Classes/Private/CDVCommandDelegateImpl.m} ·
V10 https://cordova.apache.org/docs/en/latest/guide/platforms/android/plugin.html ("The plugin's JavaScript does not run in the main thread of the WebView interface; instead, it runs on the WebCore thread, as does the execute method") ·
V11 https://cordova.apache.org/docs/en/latest/guide/platforms/ios/plugin.html ("messageAsArrayBuffer expects NSData* and will convert it to an ArrayBuffer in the JavaScript callback").


## 6. Tauri 2 on mobile (tauri 2.13.1 @3da58562; wry 0.58.2 @135609ef)

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **iOS** `invoke` over the `ipc://` custom protocol (`fetch` POST) → `WKURLSchemeHandler` | ↑ request, ↓ response | **binary both ways**: `ArrayBuffer`/views sent as `'application/octet-stream'` (T1 process-ipc-message-fn.js:2-9) → `InvokeBody::Raw(Vec<u8>)` (T2 ipc/mod.rs:63); `tauri::ipc::Response` back as `APPLICATION_OCTET_STREAM` (protocol.rs:117-119), read by `response.arrayBuffer()` (ipc-protocol.js:51) | a call (promise) | WebKit tasks on main: "Responding or dropping consumes the `Task`, releasing the task on the main thread" (T4 url_scheme_handler.rs:228); command: "Commands without the async keyword are executed on the main thread unless defined with #[tauri::command(async)]", "Async commands are executed on a separate async task using async_runtime::spawn" (T10) | 3–4 (*LL* §2.2, as *RW*'s scheme row) | **yes**, as a body; no texture | iOS 15 default (`"15.0"`, T3 tauri-utils config.rs:951) | stable; "To return array buffers in an optimized way, use tauri::ipc::Response" (T10) | a Rust `#[tauri::command]` only; JS `invoke` | read T1 ipc-protocol.js:19-41 |
| `invoke` fallback over `window.ipc.postMessage` (`WKScriptMessageHandler` `ipc`) | ↑, reply ↓ by `eval` | **text**: whole message `JSON.stringify`, an `ArrayBuffer` arg becomes `Array.from(new Uint8Array(val))` (T1 process-ipc-message-fn.js:19-20) | event | main | ≥ 3, ~4× size as a number array (*theory*) | poorly (512 KiB → ~2 MB text, *theory*) | iOS 15 | fallback: "IPC custom protocol failed, Tauri will now use the postMessage interface instead" (ipc-protocol.js:61) | none | read T4 wry_web_view_delegate.rs:16,98 |
| **Android** `invoke` over `window.ipc.postMessage`: `addWebMessageListener` "ipc", else `addJavascriptInterface` | ↑ | **text, JSON** (as above): "on Android we never use it because Android does not have support to reading the request body" (T1 ipc-protocol.js:19-20); wry: `request_builder.body(Vec::new())` (T4 binding.rs:177) | event | listener on UI, then `Executors.newSingleThreadExecutor()` "Keep the UI thread available for handlers that wait on the main pipe" (T4 Ipc.kt:23,62) | ≥ 3, ~4× size (*theory*) | poorly (*theory*) | minSdk 24 default (T3 config.rs:4306) | stable | none (Rust command) | read T4 Ipc.kt:18,32 |
| Android command response (and `Channel<T>` message) | ↓ | `Raw` < 16 KiB: `new Uint8Array({bytes_as_json_array}).buffer` in an `eval` (T2 channel.rs:311-313); larger: queued, then JS fetches it over `ipc://` (`plugin:__TAURI_CHANNEL__|fetch`, :327-328) → `shouldInterceptRequest` → **binary** | event | `eval` from any thread via the event loop proxy (T5 tauri-runtime-wry lib.rs:243-256); fetch on WebView's IO pool, handler waits `rx.recv_timeout(MAIN_PIPE_TIMEOUT * 3)` (T4 mod.rs:299) | ≥ 5 for a frame: `env.byte_array_from_slice(bytes)` + `ByteArrayInputStream` (T4 binding.rs:259-261) + *LL*'s 4–5 | **yes**, as a fetched body | minSdk 24 | stable; thresholds are code comments: "Eval of raw bytes stays faster than fetch up to this size on Android System WebView" (channel.rs:42-44) | Rust | read T2 protocol.rs:396-413 |
| `tauri::ipc::Channel<InvokeResponseBody>` streaming | ↓ | binary via `Raw`: "the payload is then received in JavaScript as an `ArrayBuffer`. Note that a `Channel<Vec<u8>>` does *not* do this" (T2 channel.rs:155-157) | **event/stream**: "Channels are designed to be fast and deliver ordered data" (T11) | `OnMessageFn = Box<dyn Fn(InvokeResponseBody) -> … + Send + Sync>` (channel.rs:220): **any thread of ours** | iOS: `eval` ≤ 1 KiB, else fetch over the scheme (3–4); Android as the row above | yes | 2.0 | stable | Rust holds the `Channel` from a command arg | read |
| events (`emit`/`listen`) | ↓↑ | text: "event payloads are always JSON strings making them not suitable for bigger messages" (T11) | event | any (*theory*) | — | no | 2.0 | stable | Rust | T11 |
| `webview.eval(js)` | ↓ | script text | a call | any thread → event loop (T5 lib.rs:243-256) | base64 or number array | text only | 2.0 | stable | Rust | read T2 webview/mod.rs:2352 |
| our own URI scheme: `register_uri_scheme_protocol` / `register_asynchronous_uri_scheme_protocol` | ↓ (Android: no request body, T4 binding.rs:177) ↓↑ iOS | **binary**: handler returns `http::Response<T>` with `T: Into<Cow<'static, [u8]>>` (T2 app.rs:2398-2399) | a request | async form "allows you to process the request in a separate thread and respond asynchronously" (app.rs:2418-2419); `UriSchemeResponder` is `Send` (app.rs:2863) | Android ≥ 5 (copy into a Java `byte[]`, binding.rs:260, + *LL*); iOS 3–4 | **yes**, as a body | 2.0; origins: "Windows and Android: `http://<scheme_name>.localhost/<path>`", "macOS, iOS and Linux: `<scheme_name>://localhost/<path>`" (app.rs) | stable | a Rust closure | read |
| mobile plugin (Kotlin `@Command`, Swift `Plugin`) ↔ Rust `run_mobile_plugin` | ↓↑ | **text, JSON**: `serde_json::to_string(&payload)` (T2 plugin/mobile.rs:438); Kotlin `Channel.send(data: JSObject)` → `PluginResult(data).toString()` (T6 Channel.kt:26-27) | a call (callback) | "On Android native commands are scheduled on the main thread" (T12); Rust side via JNI on the activity's thread (mobile.rs:455-461) | ≥ 3 (*theory*) | base64/array only | 2.0 | stable | Kotlin/Swift plugin + Rust `PluginHandle` | T12; read |
| platform handles: `with_webview` → `PlatformWebview::jni_handle()` / `inner()` (WKWebView) / `view_controller()` | — | native handles | a call | `F: FnOnce(PlatformWebview) + Send + 'static` (webview/mod.rs:2028) | 0 for a native view we add (*theory*) | yes, a surface of ours beside the web view (*theory*, not a Tauri channel) | 2.0 | stable | Rust/Kotlin/Swift | read webview/mod.rs:204,231,237 |
| shared memory page↔Rust | — | — | — | — | — | — | **not found** (grep of T1–T6) | — | — | — |

* **(1) No-copy frame: no** (*theory*). The best binary routes are `ipc://` on iOS (`Response`/`InvokeBody::Raw`) and our
  own scheme, both a `WKURLSchemeHandler` or `shouldInterceptRequest` body at 3–5 copies (*LL*); Android `invoke` is JSON
  text both ways under 16 KiB (number arrays) and a fetch above. Zero only for a native surface outside the page.
* **(2) Our thread calling in: yes** (*read*): `Channel` is `Send + Sync` (channel.rs:220), `eval` and async scheme
  responders work from any thread (lib.rs:243-256; app.rs:2418). This is the one shell whose core *is* Rust, so no
  C ABI or plugin class is needed between our core and the bridge.
* **(3) Forced link: yes** — a web view (renderer process) with every frame crossing a serialisation or a scheme body;
  on Android the JS→Rust direction is text only (no request body, ipc-protocol.js:19-20). No second app process: Rust runs
  in the app (*theory*, from T12's "Load the application library statically").

Sources (fetched 2026-12-25): T1 tauri-apps/tauri@3da58562fd5bf671610d2d71d169665b44710498:crates/tauri/scripts/{ipc-protocol,process-ipc-message-fn}.js ·
T2 same@:crates/tauri/src/{ipc/{mod,protocol,channel}.rs, app.rs, plugin/mobile.rs, webview/mod.rs} · T3 same@:crates/tauri-utils/src/config.rs ·
T4 tauri-apps/wry@135609ef42eaa1a8b4a68805447625215b09231a:src/android/{kotlin/Ipc.kt, kotlin/RustWebViewClient.kt, binding.rs, mod.rs}, src/wkwebview/class/{url_scheme_handler,wry_web_view_delegate}.rs ·
T5 tauri@3da58562:crates/tauri-runtime-wry/src/lib.rs · T6 tauri@3da58562:crates/tauri/mobile/android/src/main/java/app/tauri/plugin/Channel.kt ·
T10 https://v2.tauri.app/develop/calling-rust/ ("Return values that implements serde::Serialize are serialized to JSON when the response is sent to the frontend") ·
T11 https://v2.tauri.app/develop/calling-frontend/ · T12 https://v2.tauri.app/develop/plugins/develop-mobile/ ·
T13 https://v2.tauri.app/concept/inter-process-communication/ ("all arguments and return data must be serializable to JSON" — the general claim; `Response` and `Raw` are the source-level exception, T2).

## 7. NativeScript

Our JavaScript calls the platform's classes directly, on V8 on both phones (N19: "V8 on one side, and Objective-C
reference counting or the Java garbage collector on the other"); runtimes 9.2 (N20). "JavaScript executes on the main
thread (aka the UI thread)." (N1:9). Our core is reached as a native class the runtime sees: on Android a Kotlin/Java
class (JNI to Rust), on iOS an Objective-C/Swift class or C functions from a header in `module.modulemap` (N7).

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Android** a JS call into a Java/Kotlin method (metadata, JNI) | ↑, return ↓ | marshalled Java types; "without using (de)serialization or reflection" (N1:9) | sync call | the main (UI) thread (N1:9) | as the value | yes, as the rows below | runtime 9.2; app `NS_DEFAULT_MIN_SDK_VERSION=21` (N18:24) | stable | Kotlin class + JNI to Rust; or `newJavaArray` (N4:482) | N4 |
| JS `ArrayBuffer` / typed array passed where Java takes a `ByteBuffer` | ↑ | bytes | sync | main | **0** (read: `env.NewDirectByteBuffer(data, ...)` over `buffer->Data()`, N14:197, :219) | yes | 9.2 (read) | stable (read; not in the docs) | Kotlin method taking `ByteBuffer`, JNI `GetDirectBufferAddress` in Rust | N14:191 `LinkNewJavaBuffer` |
| `ArrayBuffer.from(byteBuffer)` (Android) | ↓ | bytes | a call | main | **0** for a direct buffer (read: `NewBackingStore(data, size, BackingStore::EmptyDeleter, nullptr)`, N15:86–90); **1** for a heap buffer (`memcpy(copy, ...)`, N15:112) | yes | 9.2 (read) | stable (read); docs mention only `ByteBuffer.wrap([1]).array()` (N4:557) | Rust fills a direct `ByteBuffer` made by `NewDirectByteBuffer` over its memory (theory); its lifetime ours: `EmptyDeleter` frees nothing (read) | N15:22 `arrBufferCtorFunc->Set(context, ..."from"...)` |
| a Java callback into a JS-implemented interface / class, from our thread (Android) | ↓ | marshalled values | default: **posted and waited** in `dispatchCallJSMethodNative` (N16:1865): `threadScheduler.post(r)` then `r.wait(...)` (N16:1958, :1964) | runs on the runtime's thread; our thread blocks | as the value | yes, a `ByteBuffer` → `ArrayBuffer.from` (0, theory) | 9.2 | stable | a Kotlin interface JS implements; Rust calls it by JNI | N16:1873–1876 `if (enableMultithreadedJavascript \|\| isWorkThread)` runs in place |
| — `enableMultithreadedJavascript` | ↓ | as above | sync on the calling thread under the isolate lock (read, N16:1876–1885) | our thread | as above | as above | — | "Android only. Enable the multithreaded JavaScript engine. Defaults to `false`." (N5:603) | stable option | as above | N5 |
| **iOS** a JS call into an ObjC method or C function (metadata, libffi) | ↑, return ↓ | marshalled ObjC/C types; `Pointer`, `Reference`, `alloc` (N2:124–130) | sync call | the main thread (N1:9) | as the value | yes, as the rows below | iOS runtime 9.2; template `IPHONEOS_DEPLOYMENT_TARGET = 15.0` (N13) | stable | Rust C ABI in a header in `module.modulemap` (N7), or an ObjC class | N2 "`Pointer` \| iOS \| The `void*` wrapper" |
| JS `ArrayBuffer` passed where ObjC takes `NSData` | ↑ | bytes | sync | main | **0** (read: `NSDataAdapter ... initWithJSObject:buffer`, N8:970–973, pinning "`std::shared_ptr<v8::BackingStore> store_`", N9:23) | yes | 9.2 (read) | stable (read; the marshalling page lists no byte type, *WA* O114) | ObjC/C taking `NSData*` / `bytes` | N9:18 "Pins the bytes for the adapter's lifetime, which is the NSData contract native callers rely on." |
| `bufferFromData(nsdata)` (`ns:interop/ios`) | ↓ | bytes | a call | main | **0**: "Wraps an NSData instance in an ArrayBuffer, without copying its bytes. The buffer keeps the data alive." (N3:138) | yes, 512 KiB (theory); no texture | `ns:` modules "needs the NativeScript 9.2 runtimes" (N2:27) | stable | Rust buffer as `NSData` made with a no-copy initialiser (theory) | N2:152; read N10:210, :217–226 |
| `Pointer` / `Reference` over our memory (iOS) | ↓↑ | a `void*`, typed slots | calls | main | 0 (theory); reading it as an `ArrayBuffer` without `NSData`: **not found** (looked: N2, N3) | small values; a frame via `bufferFromData` | 9.2 | stable | C ABI returning a pointer | N3 "A JavaScript object can obtain a reference to the underlying native object" (ios-runtime-types.md:114) |
| an ObjC block / C function pointer called from our thread (iOS) | ↓ | marshalled values | **sync on our thread** under `v8::Locker locker(isolate);` (read, N11:429 in `ArgConverter::MethodCallback`, :402) | our thread, holding the isolate lock while the main thread waits or runs (theory) | as the value | yes, with `bufferFromData` | 9.2 | stable (read; docs do not state it: no "thread" in ios-marshalling.md, grep) | `FunctionReference` "Wraps a JS function so it can be passed as a C function pointer" (N2:126) | N11 |
| a native view returned by `createNativeView()` (`SurfaceView`/`TextureView`; a `UIView` with `CAMetalLayer`) | none into JS: Rust paints | GPU | our render loop | view made on the main thread (theory); our render thread presents (theory) | **0 into JS** | yes, the texture | stable API (N6) | stable | a NativeScript `View` subclass in JS + the surface handed to Rust by JNI / C ABI | N6:164 "// return UIView or android.view.View instance"; `SurfaceView`/`CAMetalLayer` in docs **not found** (grep of `content/`) |
| Workers (`new Worker`, `postMessage`) | JS ↔ JS | "Sends a JSON-serializable message" (N1:155); runtimes: structured clone with a transfer list (read: N12 Worker.mm:704–706; Android CallbackHandlers.cpp:2030–2034) | events | a worker thread | per the docs a copy; per the source a transfer may be 0 (read, not run) | yes, slowly by the docs | 9.x | stable; docs and source disagree: "Currently, in NativeScript there is no such concept as object transferring." (N1:360) | none | N1:356 "You can access a native object from more than one thread, without copying it" |
| a native object shared between the main thread and a worker | ↓↑ | memory (a `ByteBuffer`/`NSData`) | none: "The runtime doesn't perform any locking" (N1:356) | both | 0 (source) | yes | 9.x | stable | locking ours | N1:356 |

* **(1) A frame with no copy: yes, on both phones** (*read*, not run). iOS: an `ArrayBuffer` over an `NSData` "without
  copying its bytes" (N3:138), and an `ArrayBuffer` passed to ObjC as an `NSData` over V8's store (N8, N9). Android: a
  direct `ByteBuffer` read by `ArrayBuffer.from` over its address (N15:86–90), and a JS buffer handed to Java as a
  direct `ByteBuffer` (N14:219); a heap buffer copies once (N15:112). Or the frame never enters JS: our Rust paints a
  native view JS created (N6). Cons: Android's `EmptyDeleter` leaves the lifetime ours; the zero-copy paths are in the
  source, not the docs.
* **(2) Our core calling in from its own thread: yes, with a cost.** iOS: the callback runs on our thread under the
  isolate's lock (*read*, N11:429), so it serialises with the main thread's JS. Android: by default the call is posted
  to the runtime's thread and our thread waits (*read*, N16:1958–1964); with `enableMultithreadedJavascript` (default
  `false`, N5) it runs on ours under the lock (*read*). JS runs on the main thread (N1:9), so any call in competes with
  the UI.
* **(3) A link a plain native app would not have: none found** (*theory*). No web view, no second process, no
  serialisation on direct calls ("without using (de)serialization or reflection", N1:9). What it adds is the
  metadata-driven marshalling layer and, on Android, one JNI hop through a Java class to reach the Rust.

**Sources** (fetched 2026-12-25; `nsd` = github.com/NativeScript/docs@6af988607381e99a1972baf009a4a8e5db5c793c, rendered
at docs.nativescript.org; `nsi` = github.com/NativeScript/ios@5d09f56ef75c63a5401292c7b53226f17d16c435; `nsa` =
github.com/NativeScript/android@9be27f9061f9a75708f23ce31f1d70cc2ae7fe19)

* N1 nsd:content/guide/multithreading.md (https://docs.nativescript.org/guide/multithreading)
* N2 nsd:content/guide/native-modules.md
* N3 nsd:content/guide/ios-runtime-types.md
* N4 nsd:content/guide/android-marshalling.md
* N5 nsd:content/configuration/nativescript.md (597–603)
* N6 nsd:content/guide/create-custom-native-elements.md
* N7 nsd:content/guide/adding-native-code.md
* N8 nsi:NativeScript/runtime/Interop.mm
* N9 nsi:NativeScript/runtime/NSDataAdapter.mm
* N10 nsi:NativeScript/runtime/InteropTypes.mm (195–234)
* N11 nsi:NativeScript/runtime/ArgConverter.mm (402–440)
* N12 nsi:NativeScript/runtime/Worker.mm
* N13 nsi:project-template-ios/__PROJECT_NAME__.xcodeproj/project.pbxproj (356); package.json `9.2.0`; CHANGELOG.md (9.2.0, 2026-12-22)
* N14 nsa:test-app/runtime/src/main/cpp/JsArgConverter.cpp (185–240)
* N15 nsa:test-app/runtime/src/main/cpp/ArrayBufferHelper.cpp
* N16 nsa:test-app/runtime/src/main/java/com/tns/Runtime.java (1555–1575, 1868–1965)
* N17 nsa:test-app/build-tools/static-binding-generator/src/main/java/org/nativescript/staticbindinggenerator/generating/writing/impl/MethodsWriterImpl.java (328–341: the post-and-wait pattern only for `isForAndroidWorkerClass`; other classes go through `Runtime.callJSMethod`, N16)
* N18 nsa:test-app/gradle.properties; nsa:test-app/runtime/src/main/cpp/CallbackHandlers.cpp (2030–2098)
* N19 nsd:content/guide/object-lifetime.md
* N20 https://registry.npmjs.org/ (`@nativescript/ios` latest 9.2.1, `@nativescript/android` latest 9.2.0)

## 8. Compose Multiplatform

Android is Jetpack Compose on ART: the core is reached by plain JNI (*WA* §5.9's trial). iOS is Kotlin/Native: the core is
reached by cinterop on a C header, and Compose draws with Skia on its own Metal layer.

| channel | dir | as | ev | th | cp | frame? | from | state | ours | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 **Android** JNI (`external fun` / `RegisterNatives`), or UniFFI over it | ↓↑ | binary | call | caller's; a Rust thread calls Kotlin only after attach: "Until a thread is attached, it has no JNIEnv, and cannot make JNI calls" (C1) | `byte[]`: 0 or 1, "in others it will allocate a buffer on the native heap and copy the data over" (C1) | yes | Android's JNI | stable | Rust `#[no_mangle] Java_…` or UniFFI; Kotlin `external` | C1 "a thread started with pthread_create() or std::thread can be attached using the AttachCurrentThread()" |
| A2 **Android** direct `ByteBuffer` over our memory | ↓ | memory | — | any | 0: "the storage is not allocated on the managed heap, and can always be accessed directly from native code" (C1) | yes (CPU) | Android's JNI | stable | Rust `NewDirectByteBuffer`; Kotlin reads the buffer | C1 "Depending on how direct byte buffer access is implemented, accessing the data from managed code can be very slow." |
| A3 **Android** `AndroidExternalSurface` / `AndroidEmbeddedExternalSurface` → `ANativeWindow` | ↑ once | a `Surface` | call once; surface callbacks | the core's paint thread presents (*theory*, *WA* §5.9) | 0 into Kotlin | **yes, GPU** (Vulkan) | compose-foundation 1.7.0-alpha01 (C4) | stable | Kotlin composable + one JNI call; Rust `ANativeWindow_fromSurface` (C2) | C3 "Provides a dedicated drawing Surface as a separate layer positioned by default behind the window holding the AndroidExternalSurface composable."; "Provides a dedicated drawing Surface embedded directly in the UI hierarchy." |
| A4 **Android** `AndroidView { SurfaceView }` | ↑ once | as A3 | as A3 | as A3 | 0 into Kotlin | yes, GPU | Compose | stable | as A3 with a `View` | C5 "To include a view element or hierarchy, use the AndroidView composable." |
| A5 **Android** `Bitmap` → `ImageBitmap` → `Image`/`Canvas` | ↓ | 8-bit / F16 pixels | call | UI thread (*theory*) | ≥1: `copyPixelsFromBuffer` "Copy the pixels from the buffer" (C6) | only after converting 16-bit grey to a `Bitmap.Config` (C6 lists `ALPHA_8`, `RGBA_F16`, `RGBA_1010102`; *theory*) | Android | stable | Kotlin | C6 |
| I1 **iOS** cinterop: call our C ABI (`.def` + header) | ↑ | binary: `CPointer`, pinned arrays | call | caller's | 0: `usePinned`/`addressOf` "allows getting the address of a pinned array body"; `refTo` "pins the array before entering … and unpins the array after exiting" (C7) | yes | Kotlin/Native | **Beta**: "The C libraries import is in Beta . All Kotlin declarations generated by the cinterop tool from C libraries should have the @ExperimentalForeignApi annotation." (C7) | Rust `extern "C"` + a C header and `.def`; Kotlin opt-in calls | C7 "Kotlin objects could be pinned, i.e. their position in memory is guaranteed to be stable until they are unpinned" |
| I2 **iOS** our pointer read as `CPointer<UShortVar>` | ↓ | memory | — | any: "Objects are stored in a shared heap and can be accessed from any thread." (C8) | 0 (index `ptr[i]`); a `ByteArray` needs a copy (*theory*: no source line found for a `ByteArray` view over foreign memory) | yes (CPU) | Kotlin/Native | Beta (as I1) | Kotlin pointer reads | C7 "The .pointed property for CPointer<T> returns the lvalue of type T , pointed by this pointer." |
| I3 **iOS** callback `staticCFunction` | ↓ (core calls Kotlin) | C values | event, sync on caller's stack | **our native thread**: every C-to-Kotlin bridge emits `needsRuntimeInit = isCToKotlinBridge` → `call(llvm.initRuntimeIfNeeded…)`, and the runtime state is `THREAD_LOCAL_VARIABLE` (C9, C10, *read*) | 0 if ptr+len (*theory*) | as a pointer; Compose draws on main: `check(NSThread.isMainThread)` (C12, *read*) | Kotlin/Native | Beta (as I1) | Rust stores an `extern "C" fn`; Kotlin a top-level fn; context via `StableRef` (C7) | C11 "It allows only unbound and non-capturing lambda functions." |
| I4 **iOS** `UIKitView` hosting our `UIView` with a `CAMetalLayer` | ↑ once (`objcPtr()` of the layer, as Compose itself does: `makeMetalContext(device.objcPtr(), queue.objcPtr())`, C12 *read*) | a pointer | call once | the core's paint thread (*theory*); Compose's own Metal layer draws on the main thread (C12) | 0 into Kotlin | **yes, GPU** (Metal) | CMP 1.13.0: iOS 14 (C14) | stable composable; `placedAsOverlay` `@ExperimentalComposeUiApi` (C13) | Kotlin `UIKitView(factory = { our UIView })` + a `layerClass` override (`MetalView.ios.kt:68` `override fun layerClass() = CAMetalLayer`, C12) | C13 "When false, the interop view will be placed below the Metal drawing canvas, with a transparent cut-out in place of the interop view. The default value is false." |
| I5 **iOS** Skia `Image` over our memory → Compose `Canvas` | ↓ | pixels (`A16_UNORM`, `GRAY_8` among types, C15) | call | main (C12) | 0 into Skia: `Data.makeWithoutCopy(memoryAddr…)`; + GPU upload (*theory*) | yes, after a `ColorType` choice | skiko | stable (CMP); bridge to `ImageBitmap` not read | Kotlin with skiko | C15 "makeWithoutCopy uses NoopReleaseProc as a ReleaseProc, therefore memory needs to be cleaned up by caller side"; `makeRaster(…bytes: ByteArray…)` cites "Image_MakeRasterCopy" |
| I6 **iOS** Swift export (Kotlin to Swift, where UniFFI's Swift lives) | ↓↑ | typed | call | not read | not read | not read | Kotlin | **Beta** (C16) | — | C16 "Swift export, which is currently in Beta." |

* **(1) A frame with no copy: yes (*read* + *theory*).** The core paints its own surface under Compose: Android's
  `AndroidExternalSurface` (A3), iOS's `UIKitView` whose layer is a `CAMetalLayer`, placed by default "below the Metal
  drawing canvas, with a transparent cut-out" (I4, C13). Or Kotlin reads our buffer in place (A2, I2). Cons: cinterop is
  Beta and opt-in (C7); on iOS Kotlin does not call UniFFI's generated Swift itself, so the binding is either a C header
  plus cinterop, or a Kotlin interface the Swift side implements over UniFFI's Swift, as the trial does (`interface Core`,
  `lab/compose-app/app/src/commonMain/kotlin/net/wtpacs/composeapp/App.kt:17`; `final class SwiftCore: NSObject, Core`,
  `lab/compose-app/ios/app/App.swift:8`; *read*). *Corrected 2026-12-25:* this gave the C header as the only binding. Needs: the native view under the canvas tried once on a simulator (*WA* §5.9: run, no change).
* **(2) Our core calling from its own thread: yes (source/read).** Android: after `AttachCurrentThread` (C1). iOS: each
  C-to-Kotlin bridge initialises the runtime for the calling thread (C9, C10). Compose's drawing stays on the main
  thread (C12), so UI state hops there (*theory*).
* **(3) A forced link: none on the frame path (*theory*).** Android has JNI, as a plain Kotlin app does; iOS has the
  cinterop C boundary, as a plain Swift app has its C boundary. What a plain native iOS app does not have is a second
  compositor: our layer sits below Compose's own Metal layer through a cut-out (C13), and Compose draws all its UI on
  that layer (C12).

**Sources (C)**, fetched 2026-12-25:
C1 developer.android.com/ndk/guides/jni-tips ·
C2 developer.android.com/ndk/reference/group/a-native-window ·
C3 developer.android.com/reference/kotlin/androidx/compose/foundation/package-summary ·
C4 developer.android.com/jetpack/androidx/releases/compose-foundation ("AndroidExternalSurface and AndroidEmbeddedExternalSurface have been added", under 1.7.0-alpha01; "Moving the default minSdk from API 21 to API 23", under 1.10.0-alpha01) ·
C5 developer.android.com/develop/ui/compose/migrate/interoperability-apis/views-in-compose ·
C6 developer.android.com/reference/android/graphics/Bitmap ·
C7 kotlinlang.org/docs/native-c-interop.html ·
C8 kotlinlang.org/docs/native-memory-manager.html ·
C9 JetBrains/kotlin@cd1cb3ff26c4d9a9a7d0f9fdab22e248ed0e56ba:kotlin-native/backend.native/compiler/ir/backend.native/src/org/jetbrains/kotlin/backend/konan/llvm/CodeGenerator.kt:124-136, 1424-1426 ·
C10 same@:kotlin-native/runtime/src/main/cpp/Runtime.cpp:66, 202-205 ·
C11 kotlinlang.org/docs/mapping-function-pointers-from-c.html ·
C12 JetBrains/compose-multiplatform-core@6296e8bcba1826954ce9c38076c8c540f9598dd6 (jb-main):compose/ui/ui/src/iosMain/kotlin/androidx/compose/ui/window/MetalRedrawer.ios.kt:78, 158; …/window/MetalView.ios.kt:68 ·
C13 same@:compose/ui/ui/src/iosMain/kotlin/androidx/compose/ui/viewinterop/UIKitInteropProperties.ios.kt:33-39, 72; …/viewinterop/UIKitView.ios.kt:49 ·
C14 kotlinlang.org/docs/multiplatform/compose-compatibility-and-versioning.html ("Compose Multiplatform 1.13.0 supports the following platforms: Platform Minimum version Android Android 5.0 (API level 21) iOS iOS 14"); kotlinlang.org/docs/multiplatform/supported-platforms.html ("Compose Multiplatform UI framework Platform Stability level Android Stable iOS Stable") ·
C15 JetBrains/skiko@070702e0e15adb77d8ff4ce8f8d28533ac8fc92e:skiko/src/commonMain/kotlin/org/jetbrains/skia/Data.kt:28-35; …/Image.kt:28-30; …/ColorType.kt:82, 117 ·
C16 kotlinlang.org/docs/native-swift-export.html.

## Fixtures and limits

Read and theory throughout: no framework was built, no channel was run, no figure on this page is measured. Copies are
counted from our core's buffer on *LL* §2's basis and are *theory* unless a cell quotes them. The sources are the
vendors' pages and each project's default branch on 2026-12-25 at the commits named per section; a behaviour on the
default branch not yet in a release is marked where found (React Native's Java owned-bytes `ArrayBuffer`). Docs and code
disagree in places (NativeScript's workers "no such concept as object transferring" against both runtimes' `postMessage`
taking a transfer list); the code is quoted beside the docs. Not found, each section lists where it looked: a vendor page
on hosting a `SurfaceView` or `CAMetalLayer` in React Native or NativeScript; shared memory between the page and native in
Capacitor, Cordova or Tauri; how bulk bytes cross MAUI's Native Library Interop; the version that brought
`UnmanagedCallersOnly` and `Span(void*)`.

## For the owner, in plain words

You asked for every channel in every app route. This page covers the frameworks that write one app for both phones.
They fall in two groups. React Native, Flutter, .NET MAUI, NativeScript and Compose Multiplatform have no web page
inside: their own language calls our Rust code in the same program, and each can hand a picture to its language without
copying it, or better, never hand it over at all, because our code can draw straight into a surface the framework places
on the screen. What each charges is its own main thread: our code may only post work to React Native's JavaScript
thread, Flutter's and NativeScript's interface thread take every call, so a long call there freezes the screen. Flutter
has one hard limit: on the iPhone the surface it gives us takes only 8-bit pictures, so our painter must apply the
window before handing it over, which the browser's painter does today anyway. Capacitor, Cordova and Tauri keep a web
page and talk to it through the same web view channels our earlier page listed; on top of that, Capacitor and Cordova
turn every byte into text (base64), and Tauri sends bytes as bytes on the iPhone but as text on Android. So they add a
link a plain app would not have, and they offer no channel the web view lacks. Nothing here was run: it is what the
vendors and their source code say, for the joined table to weigh against the native routes.

**Owner's decisions:** none from this page alone; it feeds CHANNELS-JOINED.
