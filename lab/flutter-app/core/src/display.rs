//! A frame's display: `client/view/controller.js` `display`'s rule, ported, as the browser's painter object and as the
//! native painter takes it (`parse`, `client/native/examples/paint-check.rs`'s, copied).
use anyhow::Result;
use native_client::paint::{Display, Function, Photometric, View, Voi};
use serde_json::{json, Value};

/// The view at zoom 1, unfitted: device pixels 1:1 with the frame's samples, so the paint compares to the code.
pub fn one_to_one() -> Value {
    json!({ "fit": false, "zoom": 1, "panX": 0, "panY": 0, "rotate": 0, "flipH": false, "flipV": false })
}

/// Frame `i`'s rescale and window from the metadata, per frame where it varies them; with no window, the frame's
/// decoded range through its rescale.
pub fn for_frame(meta: &Value, i: usize, min: i64, max: i64, components: u32) -> Value {
    let per = &meta["perFrame"];
    let pick = |k: &str| {
        Some(&per[k][i])
            .filter(|v| !v.is_null())
            .or(Some(&meta[k]).filter(|v| !v.is_null()))
    };
    let rescale = pick("rescale")
        .cloned()
        .unwrap_or(json!({ "slope": 1, "intercept": 0 }));
    let (slope, intercept) = (
        rescale["slope"].as_f64().unwrap_or(1.0),
        rescale["intercept"].as_f64().unwrap_or(0.0),
    );
    let voi = match pick("window") {
        Some(w) => {
            json!({ "center": w["center"][0], "width": w["width"][0], "function": w["function"].as_str().unwrap_or("LINEAR") })
        }
        None => {
            let (lo, hi) = (
                min as f64 * slope + intercept,
                max as f64 * slope + intercept,
            );
            json!({ "center": (lo + hi) / 2.0, "width": ((hi - lo).abs() + 1.0).max(1.0), "function": "LINEAR" })
        }
    };
    let photometric = meta["photometric"].as_str().unwrap_or(if components == 3 {
        "RGB"
    } else {
        "MONOCHROME2"
    });
    json!({ "photometric": photometric, "rescale": rescale, "voi": voi, "invert": false, "view": one_to_one() })
}

/// The browser painter's `display` object, with its defaults.
pub fn parse(d: &Value) -> Result<Display> {
    let num = |v: &Value, k: &str, or: f64| v.get(k).and_then(Value::as_f64).unwrap_or(or);
    let flag = |v: &Value, k: &str| v.get(k).and_then(Value::as_bool).unwrap_or(false);
    let photometric = match d
        .get("photometric")
        .and_then(Value::as_str)
        .unwrap_or("MONOCHROME2")
    {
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
            function: match v
                .get("function")
                .and_then(Value::as_str)
                .unwrap_or("LINEAR")
            {
                "LINEAR" => Function::Linear,
                "LINEAR_EXACT" => Function::LinearExact,
                "SIGMOID" => Function::Sigmoid,
                f => anyhow::bail!(
                    "VOI LUT function {f} is not one of LINEAR, LINEAR_EXACT, SIGMOID"
                ),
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
