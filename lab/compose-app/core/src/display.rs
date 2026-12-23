//! The controller's display object as the native painter takes it: `client/native/examples/paint-check.rs`'s, copied.
use anyhow::Result;
use native_client::paint::{Display, Function, Photometric, View, Voi};
use serde_json::Value;

/// The browser painter's `display` object, with its defaults.
pub fn parse(d: &Value) -> Result<Display> {
    let num = |v: &Value, k: &str, or: f64| v.get(k).and_then(Value::as_f64).unwrap_or(or);
    let flag = |v: &Value, k: &str| v.get(k).and_then(Value::as_bool).unwrap_or(false);
    let photometric = match d.get("photometric").and_then(Value::as_str).unwrap_or("MONOCHROME2") {
        "MONOCHROME1" => Photometric::Monochrome1,
        "MONOCHROME2" => Photometric::Monochrome2,
        "RGB" => Photometric::Rgb,
        p => anyhow::bail!("photometric interpretation {p} is not painted"),
    };
    let voi = match d.get("voi") {
        None => None,
        Some(v) => Some(Voi {
            center: num(v, "center", f64::NAN),
            width: num(v, "width", f64::NAN),
            function: match v.get("function").and_then(Value::as_str).unwrap_or("LINEAR") {
                "LINEAR" => Function::Linear,
                "LINEAR_EXACT" => Function::LinearExact,
                "SIGMOID" => Function::Sigmoid,
                f => anyhow::bail!("VOI LUT function {f} is not one of LINEAR, LINEAR_EXACT, SIGMOID"),
            },
        }),
    };
    let r = d.get("rescale").cloned().unwrap_or(Value::Null);
    let v = &d["view"];
    Ok(Display {
        photometric,
        invert: flag(d, "invert"),
        slope: num(&r, "slope", 1.0),
        intercept: num(&r, "intercept", 0.0),
        voi,
        view: View {
            fit: v.get("fit").and_then(Value::as_bool).unwrap_or(true),
            zoom: num(v, "zoom", 1.0),
            pan_x: num(v, "panX", 0.0),
            pan_y: num(v, "panY", 0.0),
            rotate: num(v, "rotate", 0.0) as i32,
            flip_h: flag(v, "flipH"),
            flip_v: flag(v, "flipV"),
        },
    })
}
