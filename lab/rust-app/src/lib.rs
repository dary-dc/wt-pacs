//! The viewer as an app in Rust alone: one Slint window over `client/native`'s session, decoders, check, plan and
//! painter. The runner drives it from outside; what it does lands in `rows.json`. docs/native/evidence/rust-app.md

#[cfg(target_os = "android")]
mod android;
#[cfg(target_os = "ios")]
pub mod ios;
mod viewer;

use anyhow::{Context, Result};
use native_client::paint::{Display, Frame, Function, Painter, Photometric, View, Voi};
use serde_json::{json, Value};
use slint::{ComponentHandle, Image, Rgba8Pixel, SharedPixelBuffer, Timer, TimerMode};
use std::cell::RefCell;
use std::path::{Path, PathBuf};
use std::rc::Rc;
use std::sync::Mutex;
use std::time::{Duration, Instant};

slint::include_modules!();

/// Logical px the label and the slider take under the frame.
const CONTROLS: f32 = 140.0;

/// The platform's words on the network, from whichever thread they come, until the window takes them.
static HEARD: Mutex<Vec<(&str, bool)>> = Mutex::new(Vec::new());

/// `changed`: the session is dialled again on it; otherwise the word is only kept in the rows.
pub fn heard(what: &'static str, changed: bool) {
    HEARD.lock().unwrap().push((what, changed));
}

struct Visit {
    url: String,
    cert: String,
    metadata: String,
    /// Checks of the checks: one sample changed before the paint; the network's word not passed on.
    alter: bool,
    deaf: bool,
    /// The slider left to the system's back gesture, as the trial built it.
    open: bool,
    /// The frame fitted to the square rather than 1:1 and centred.
    fit: bool,
    /// Seconds after the first paint before the app moves its own slider, when no touch came; absent, never.
    own_drag_after: Option<f64>,
}

fn visit(files: &Path) -> Result<Visit> {
    let v: Value = serde_json::from_slice(&std::fs::read(files.join("visit.json")).context("visit.json")?)?;
    Ok(Visit {
        url: v["url"].as_str().context("url")?.to_owned(),
        cert: v["cert"].as_str().context("cert")?.to_owned(),
        metadata: v["metadata"].to_string(),
        alter: v["alter"].as_bool() == Some(true),
        deaf: v["deaf"].as_bool() == Some(true),
        open: v["open"].as_bool() == Some(true),
        fit: v["fit"].as_bool() == Some(true),
        own_drag_after: v["ownDragAfter"].as_f64(),
    })
}

struct State {
    files: PathBuf,
    visit: Visit,
    rows: Vec<Value>,
    painted: Option<(u32, u32)>,
    first_paint: Option<Instant>,
    touched: bool,
    /// The row count and layout `rows.json` holds: a layout the window changes with no row is written too.
    saved: Option<(usize, Value)>,
    kept: Option<[i32; 4]>,
}

impl State {
    fn row(&mut self, mut row: Value, at: f64) {
        row["at"] = json!(at);
        self.rows.push(row);
    }

    fn save(&mut self, layout: Value) {
        if self.saved.as_ref().is_some_and(|(n, l)| *n == self.rows.len() && *l == layout) {
            return;
        }
        let all = json!({ "alter": self.visit.alter, "deaf": self.visit.deaf, "layout": &layout, "rows": self.rows });
        let tmp = self.files.join("rows.json.tmp");
        if std::fs::write(&tmp, all.to_string()).and_then(|_| std::fs::rename(&tmp, self.files.join("rows.json"))).is_ok() {
            self.saved = Some((self.rows.len(), layout));
        }
    }
}

/// Opens the series `files/visit.json` names and runs the window until the platform ends it.
pub fn run(files: PathBuf) -> Result<()> {
    let visit = visit(&files)?;
    let core = Rc::new(viewer::Viewer::open(&visit.url, &visit.cert, &visit.metadata)?);
    let painter = Painter::new()?;
    let ui = Viewer::new()?;
    ui.set_last(core.shape.count.saturating_sub(1) as f32);
    ui.set_label("Waiting for the first frame".into());
    let state = Rc::new(RefCell::new(State { files, visit, rows: vec![], painted: None, first_paint: None, touched: false, saved: None, kept: None }));
    state.borrow_mut().row(json!({ "renderer": painter.renderer }), core.ms());

    let (c, s) = (core.clone(), state.clone());
    ui.on_moved(move |v| {
        let index = v.round().max(0.0) as u32;
        c.show(index);
        let mut s = s.borrow_mut();
        s.touched = true;
        s.row(json!({ "moved": index }), c.ms());
    });

    let (c, s) = (core.clone(), state.clone());
    ui.on_pointer(move |x, y, hover| s.borrow_mut().row(json!({ "pointer": [x, y], "hover": hover }), c.ms()));

    let weak = ui.as_weak();
    let tick = Timer::default();
    tick.start(TimerMode::Repeated, Duration::from_millis(30), move || {
        let Some(ui) = weak.upgrade() else { return };
        let mut s = state.borrow_mut();
        for e in core.events.try_iter() {
            s.row(e, core.ms());
        }
        let words = std::mem::take(&mut *HEARD.lock().unwrap());
        for (what, changed) in words {
            let passed = changed && !s.visit.deaf;
            s.row(json!({ "word": what, "changed": changed, "passed": passed }), core.ms());
            if passed {
                core.network_changed();
            }
        }
        let layout = place(&ui);
        keep_from_edges(&mut s, &layout, core.ms());
        if let Err(e) = repaint(&ui, &core, &painter, &mut s, &layout) {
            s.row(json!({ "error": format!("{e:#}") }), core.ms());
        }
        let press = own_drag(&mut s, &layout, core.ms());
        s.save(layout);
        drop(s);
        // Slint calls `moved` from inside dispatch_event, which borrows the state again.
        for event in press {
            ui.window().dispatch_event(event);
        }
    });
    ui.run()?;
    Ok(())
}

/// The frame's side and top in device pixels, and the slider's ends, from the window as it is now.
fn place(ui: &Viewer) -> Value {
    let scale = ui.window().scale_factor();
    let size = ui.window().size();
    let top = (ui.get_top() * scale).ceil();
    let bottom = (ui.get_bottom() * scale).ceil();
    let room = size.height as f32 - top - bottom - CONTROLS * scale;
    let side = (size.width as f32).min(room).max(1.0).floor();
    ui.set_side(side / scale);
    ui.set_frame_top(top / scale);
    let slider = ui.get_slider_at();
    json!({
        "scale": scale, "width": size.width, "height": size.height, "side": side as u32, "top": top as u32,
        "slider": { "x0": (slider.x * scale).round(), "x1": ((slider.x + slider.width) * scale).round(), "y": (slider.y * scale).round() },
    })
}

/// The shown frame painted again when it, or the frame's side, changed and the store holds it.
fn repaint(ui: &Viewer, core: &viewer::Viewer, painter: &Painter, s: &mut State, layout: &Value) -> Result<()> {
    let side = layout["side"].as_u64().unwrap_or(1) as u32;
    if side < 2 {
        return Ok(());
    }
    let plan = core.plan.lock().unwrap();
    let index = plan.current;
    if s.painted == Some((index, side)) {
        return Ok(());
    }
    let Some(held) = plan.store.get(index) else { return Ok(()) };
    let mut pixels = held.to_vec();
    if s.visit.alter {
        pixels[0] ^= 1;
    }
    let (display_json, display) = display_of(&core.meta, &core.shape, plan.ranges.get(&index).copied(), s.visit.fit)?;
    let (exact, count) = (plan.exact, core.shape.count);
    drop(plan);
    let sh = &core.shape;
    let frame = Frame { pixels: &pixels, width: sh.width, height: sh.height, bits: sh.bits, components: sh.components, signed: sh.signed };
    let at = Instant::now();
    let rgba = painter.paint(&frame, &display, side, side, 1.0)?;
    let ms = at.elapsed().as_secs_f64() * 1e3;
    ui.set_frame(Image::from_rgba8(SharedPixelBuffer::<Rgba8Pixel>::clone_from_slice(&rgba, side, side)));
    ui.set_label(format!("Frame {} of {count} · {exact} checked exact", index + 1).into());
    std::fs::write(s.files.join("last.rgba"), &rgba)?;
    std::fs::write(s.files.join("last.samples"), &pixels)?;
    s.painted = Some((index, side));
    s.first_paint.get_or_insert_with(Instant::now);
    s.row(json!({ "paint": index, "side": side, "ms": ms, "display": display_json, "layout": layout }), core.ms());
    Ok(())
}

/// The slider's rectangle, with a finger's room above and below, out of Android's back gesture, as its SeekBar is.
fn keep_from_edges(s: &mut State, layout: &Value, at: f64) {
    let px = |k: &str| layout["slider"][k].as_f64().unwrap_or(0.0) as i32;
    let room = (24.0 * layout["scale"].as_f64().unwrap_or(1.0)) as i32;
    let rect = [px("x0"), px("y") - room, px("x1"), px("y") + room];
    if s.visit.open || s.kept == Some(rect) || px("x1") == 0 {
        return;
    }
    s.kept = Some(rect);
    #[cfg(target_os = "android")]
    let kept = android::keep_from_edges(rect).map_err(|e| format!("{e}"));
    #[cfg(not(target_os = "android"))]
    let kept: Result<(), String> = Ok(());
    s.row(json!({ "kept": rect, "ok": kept.is_ok(), "error": kept.err() }), at);
}

/// Where no touch can be sent from outside, a press on the slider at 60 %, as Slint's own events.
fn own_drag(s: &mut State, layout: &Value, at: f64) -> Vec<slint::platform::WindowEvent> {
    use slint::platform::WindowEvent::{PointerMoved, PointerPressed, PointerReleased};
    let (Some(after), Some(first)) = (s.visit.own_drag_after, s.first_paint) else { return vec![] };
    if s.touched || first.elapsed().as_secs_f64() < after {
        return vec![];
    }
    s.touched = true;
    let slider = &layout["slider"];
    let scale = layout["scale"].as_f64().unwrap_or(1.0) as f32;
    let px = |k: &str| slider[k].as_f64().unwrap_or(0.0) as f32 / scale;
    let (x0, x1, y) = (px("x0"), px("x1"), px("y"));
    let at_x = |f: f32| slint::LogicalPosition::new(x0 + (x1 - x0) * f, y);
    let button = slint::platform::PointerEventButton::Left;
    s.row(json!({ "ownDrag": [x0, x1, y] }), at);
    vec![
        PointerMoved { position: at_x(0.1) },
        PointerPressed { position: at_x(0.1), button },
        PointerMoved { position: at_x(0.6) },
        PointerReleased { position: at_x(0.6), button },
    ]
}

/// `client/view/controller.js`'s `display` at full depth: the metadata's window, else the frame's decoded range;
/// 1:1 with the samples and centred in the square, or fitted to it. As JSON for `client/paint/reference.js`, and as the painter takes it.
fn display_of(meta: &Value, shape: &viewer::Shape, range: Option<(i64, i64)>, fit: bool) -> Result<(Value, Display)> {
    let rescale = meta.get("rescale").cloned().unwrap_or(json!({ "slope": 1, "intercept": 0 }));
    let (slope, intercept) = (rescale["slope"].as_f64().unwrap_or(1.0), rescale["intercept"].as_f64().unwrap_or(0.0));
    let (center, width, function) = match meta.get("window") {
        Some(w) => (
            w["center"][0].as_f64().context("window.center")?,
            w["width"][0].as_f64().context("window.width")?,
            w.get("function").and_then(Value::as_str).unwrap_or("LINEAR").to_owned(),
        ),
        None => {
            let (lo, hi) = range.unwrap_or((0, 0));
            let (lo, hi) = (lo as f64 * slope + intercept, hi as f64 * slope + intercept);
            ((lo + hi) / 2.0, (hi - lo).abs() + 1.0, "LINEAR".to_owned())
        }
    };
    let photometric = meta["photometric"].as_str().unwrap_or(if shape.components == 3 { "RGB" } else { "MONOCHROME2" }).to_owned();
    let json = json!({
        "photometric": photometric, "rescale": rescale, "invert": false,
        "voi": { "center": center, "width": width, "function": function },
        "view": { "fit": fit, "zoom": 1, "panX": 0, "panY": 0, "rotate": 0, "flipH": false, "flipV": false },
    });
    let display = Display {
        photometric: match photometric.as_str() {
            "MONOCHROME1" => Photometric::Monochrome1,
            "RGB" => Photometric::Rgb,
            _ => Photometric::Monochrome2,
        },
        invert: false,
        slope,
        intercept,
        voi: Some(Voi {
            center,
            width,
            function: match function.as_str() {
                "LINEAR_EXACT" => Function::LinearExact,
                "SIGMOID" => Function::Sigmoid,
                _ => Function::Linear,
            },
        }),
        view: View { fit, zoom: 1.0, pan_x: 0.0, pan_y: 0.0, rotate: 0, flip_h: false, flip_v: false },
    };
    Ok((json, display))
}
