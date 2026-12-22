mod session;

use session::{ConnectOptions, TransportSession};
use wasm_bindgen::prelude::*;

#[wasm_bindgen(start)]
pub fn init() {
    #[cfg(feature = "console_error")]
    console_error_panic_hook::set_once();
}

#[wasm_bindgen]
pub struct TransportSessionHandle {
    inner: TransportSession,
}

#[wasm_bindgen]
impl TransportSessionHandle {
    #[wasm_bindgen(js_name = connect)]
    pub async fn connect(
        wt_url: String,
        cert_sha256: String,
        options: Option<ConnectOptions>,
    ) -> Result<TransportSessionHandle, JsValue> {
        let inner = TransportSession::connect(wt_url, cert_sha256, options)
            .await
            .map_err(named)?;
        Ok(Self { inner })
    }

    /// `on_head` runs once the frame's envelope head is read, before its body.
    #[wasm_bindgen(js_name = requestFrame)]
    pub fn request_frame(&self, frame_index: u32, on_head: Option<js_sys::Function>) -> js_sys::Promise {
        let asked = self.inner.request_frame(frame_index, on_head);
        wasm_bindgen_futures::future_to_promise(async move { asked.map_err(named)?.await.map_err(named) })
    }

    #[wasm_bindgen(js_name = fillFrames)]
    pub fn fill_frames(
        &self,
        from: u32,
        to: u32,
        on_frame: js_sys::Function,
        on_error: Option<js_sys::Function>,
        on_ended: Option<js_sys::Function>,
    ) -> Result<f64, JsValue> {
        self.inner
            .fill_frames(from, to, on_frame, on_error, on_ended)
            .map_err(|e| JsValue::from_str(&e))
    }

    #[wasm_bindgen(js_name = releaseWireBuffer)]
    pub fn release_wire_buffer(&self, buffer: js_sys::ArrayBuffer) {
        self.inner.release_wire_buffer(buffer);
    }

    #[wasm_bindgen(js_name = endStream)]
    pub async fn end_stream(&self) -> Result<(), JsValue> {
        self.inner.end_stream().map_err(|e| JsValue::from_str(&e))
    }

    #[wasm_bindgen(js_name = stats)]
    pub fn stats(&self) -> Result<JsValue, JsValue> {
        self.inner.stats().map_err(|e| JsValue::from_str(&e))
    }

    #[wasm_bindgen(js_name = close)]
    pub fn close(&self) {
        self.inner.close();
    }
}

/// The two errors the downloader tells apart by name, named as transport-ts names them.
fn named(e: String) -> JsValue {
    let name = if e.starts_with("timeout waiting for frame") {
        "FrameTimeoutError"
    } else if e.starts_with("the dial did not settle") {
        "DialTimeoutError"
    } else {
        return JsValue::from_str(&e);
    };
    let error = js_sys::Error::new(&e);
    error.set_name(name);
    error.into()
}
