//! The lab's driver: the visits of docs/native/evidence/viewer-in-app-shell.md, their files as lab/viewer-shell's shells
//! write them. Started with `visit.json` in the app's data folder: `page` (a path and query), `visit` (check or return)
//! and `serve` (scheme: Tauri's own protocol; localhost: the localhost plugin; localhost-serial: its write in the loop).
use std::path::PathBuf;
use std::sync::{mpsc, Mutex};
use std::thread::{sleep, spawn};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use serde_json::{json, Value};
use tauri::webview::PageLoadEvent;
use tauri::{App, AppHandle, Manager, RunEvent, WebviewUrl, WebviewWindow, WebviewWindowBuilder, WindowEvent};

const DRIVE: &str = include_str!("../../viewer-shell/drive.js");
const CHECK: &str = "globalThis.__viewerResult ? JSON.stringify({result: __viewerResult, userAgent: navigator.userAgent, \
    isolated: crossOriginIsolated, createWritable: typeof globalThis.FileSystemFileHandle?.prototype.createWritable}) : null";

/// The page's status line, its load state and its last resources, so a visit that never loads says where it stopped.
const PROGRESS: &str = "JSON.stringify({status: document.getElementById('status')?.textContent ?? null, readyState: document.readyState, \
    resources: performance.getEntriesByType('resource').map(e => e.name.replace(location.origin, '') + ' ' + Math.round(e.responseEnd)).slice(-8)})";

#[cfg(target_os = "android")]
const SCHEME_ORIGIN: &str = "http://tauri.localhost";
#[cfg(not(target_os = "android"))]
const SCHEME_ORIGIN: &str = "tauri://localhost";

struct Visit {
    dir: PathBuf,
    kind: String,
    native: Mutex<Value>,
    before: Mutex<Option<Value>>,
    started: Mutex<bool>,
}

impl Visit {
    fn note(&self, event: &str) {
        let ms = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_millis();
        self.native.lock().unwrap()["events"].as_array_mut().unwrap().push(json!(format!("{ms} {event}")));
    }

    fn write(&self, name: &str, mut body: Value) {
        let mut native = self.native.lock().unwrap().clone();
        // Written by MainActivity.kt, which alone holds the WebView's profile.
        if let Ok(allowlist) = std::fs::read_to_string(self.dir.join("allowlist.txt")) {
            native["allowlist"] = json!(allowlist);
        }
        body["native"] = native;
        std::fs::write(self.dir.join(format!("{name}.json")), body.to_string()).expect("the app's folder is writable");
    }
}

fn data_dir(app: &App) -> PathBuf {
    if cfg!(target_os = "ios") {
        PathBuf::from(std::env::var("HOME").expect("the app's home")).join("Documents")
    } else {
        app.path().app_data_dir().expect("a data folder")
    }
}

pub fn open(app: &mut App) -> Result<(), Box<dyn std::error::Error>> {
    let dir = data_dir(app);
    std::fs::create_dir_all(&dir)?;
    for name in ["check", "before", "return", "progress"] {
        let _ = std::fs::remove_file(dir.join(format!("{name}.json")));
    }
    let asked: Value = serde_json::from_str(&std::fs::read_to_string(dir.join("visit.json"))?)?;
    let page = asked["page"].as_str().unwrap_or("/client/viewer/index.html");
    let serve = asked["serve"].as_str().unwrap_or("scheme");
    tauri_plugin_localhost::SERIAL.store(serve == "localhost-serial", std::sync::atomic::Ordering::Relaxed);
    let url = match serve {
        "localhost" | "localhost-serial" => WebviewUrl::External(format!("http://127.0.0.1:{}{page}", crate::PORT).parse()?),
        _ => WebviewUrl::CustomProtocol(format!("{SCHEME_ORIGIN}{page}").parse()?),
    };
    let visit = Visit {
        dir,
        kind: asked["visit"].as_str().unwrap_or("check").into(),
        native: Mutex::new(json!({"shell": "tauri", "serve": serve, "url": url.to_string(), "visit": asked["visit"], "events": []})),
        before: Mutex::new(None),
        started: Mutex::new(false),
    };
    visit.note("load");
    app.manage(visit);
    WebviewWindowBuilder::new(app, "main", url)
        .on_page_load(|window, load| {
            if load.event() == PageLoadEvent::Finished {
                spawn(move || loaded(window));
            }
        })
        .build()?;
    let handle = app.handle().clone();
    spawn(move || progress(handle));
    Ok(())
}

pub fn on_event(app: &AppHandle, event: RunEvent) {
    let Some(visit) = app.try_state::<Visit>() else { return };
    let RunEvent::WindowEvent { event, .. } = event else { return };
    match event {
        WindowEvent::Suspended => visit.note("background"),
        WindowEvent::Resumed => {
            visit.note("active");
            let Some(before) = visit.before.lock().unwrap().take() else { return };
            let Some(window) = app.get_webview_window("main") else { return };
            spawn(move || {
                sleep(Duration::from_secs(1));
                let after = drive(&window, "after()");
                window.state::<Visit>().write("return", json!({"before": before, "after": after}));
            });
        }
        _ => {}
    }
}

fn loaded(window: WebviewWindow) {
    let visit = window.state::<Visit>();
    if std::mem::replace(&mut *visit.started.lock().unwrap(), true) {
        return;
    }
    visit.note("loaded");
    if visit.kind == "check" {
        let read = until(&window, CHECK);
        {
            let mut native = visit.native.lock().unwrap();
            native["userAgent"] = read["userAgent"].clone();
            native["crossOriginIsolated"] = read["isolated"].clone();
            native["createWritable"] = read["createWritable"].clone();
        }
        visit.write("check", json!({"page": read["result"]}));
    } else {
        eval(&window, &format!("{DRIVE}; null"));
        let before = json!({"page": drive(&window, "before()")});
        visit.write("before", before.clone());
        *visit.before.lock().unwrap() = Some(before);
    }
}

/// What the page shows every 5 s: a visit that times out still says how far it got.
fn progress(app: AppHandle) {
    loop {
        sleep(Duration::from_secs(5));
        let Some(window) = app.get_webview_window("main") else { continue };
        let status = eval(&window, PROGRESS);
        window.state::<Visit>().write("progress", json!({"status": status}));
    }
}

/// `shellDrive.<step>` of drive.js, its result once it settles.
fn drive(window: &WebviewWindow, step: &str) -> Value {
    let slot = format!("__shell_{}", step.replace(|c: char| !c.is_ascii_alphanumeric(), ""));
    eval(window, &format!(
        "shellDrive.{step}.then(r => globalThis.{slot} = JSON.stringify(r), e => globalThis.{slot} = JSON.stringify({{error: String(e)}})); null"
    ));
    until(window, &format!("globalThis.{slot} ?? null"))
}

fn until(window: &WebviewWindow, read: &str) -> Value {
    loop {
        let value = eval(window, read);
        if !value.is_null() {
            return value;
        }
        sleep(Duration::from_millis(500));
    }
}

/// The script's value, or null; a string holding JSON comes back parsed.
fn eval(window: &WebviewWindow, script: &str) -> Value {
    let (sent, got) = mpsc::channel();
    if window.eval_with_callback(script, move |raw| drop(sent.send(raw))).is_err() {
        return Value::Null;
    }
    let raw = got.recv_timeout(Duration::from_secs(10)).unwrap_or_default();
    match serde_json::from_str(&raw).unwrap_or(Value::Null) {
        Value::String(text) => serde_json::from_str(&text).unwrap_or(Value::String(text)),
        value => value,
    }
}
