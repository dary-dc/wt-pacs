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

    /// `order` is `[from, to]` pairs, each either way, as the TypeScript client's `want` takes it.
    #[wasm_bindgen(js_name = want)]
    pub fn want(
        &self,
        order: js_sys::Array,
        forget: Vec<u32>,
        on_frame: js_sys::Function,
        on_error: Option<js_sys::Function>,
    ) -> Result<(), JsValue> {
        let order = order.iter().map(|pair| {
            let pair = js_sys::Array::from(&pair);
            let end = |k| pair.get(k).as_f64().filter(|v| v.fract() == 0.0 && (0.0..=f64::from(u32::MAX)).contains(v));
            match (pair.length(), end(0), end(1)) {
                (2, Some(a), Some(b)) => Ok([a as u32, b as u32]),
                _ => Err(JsValue::from_str("want: each range is [from, to], frame numbers")),
            }
        });
        let order = order.collect::<Result<Vec<_>, _>>()?;
        self.inner.want(order, forget, on_frame, on_error).map_err(|e| JsValue::from_str(&e))
    }

    #[wasm_bindgen(js_name = releaseWireBuffer)]
    pub fn release_wire_buffer(&self, buffer: js_sys::ArrayBuffer) {
        self.inner.release_wire_buffer(buffer);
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

/// The dial's timeout by the name the downloader tells it apart by, as transport-ts names it.
fn named(e: String) -> JsValue {
    if !e.starts_with("the dial did not settle") {
        return JsValue::from_str(&e);
    }
    let error = js_sys::Error::new(&e);
    error.set_name("DialTimeoutError");
    error.into()
}
