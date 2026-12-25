//! The product's viewer page in a Tauri 2 app: docs/native/evidence/viewer-in-tauri.md.
mod drive;

pub const PORT: u16 = 47200;

/// Beside tauri.conf.json's CSP: `Document-Isolation-Policy` is not among the headers Tauri's configuration sets.
const HEADERS: [(&str, &str); 4] = [
    ("Cross-Origin-Opener-Policy", "same-origin"),
    ("Cross-Origin-Embedder-Policy", "require-corp"),
    ("Cross-Origin-Resource-Policy", "same-origin"),
    ("Document-Isolation-Policy", "isolate-and-require-corp"),
];

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let localhost = tauri_plugin_localhost::Builder::new(PORT)
        .host("127.0.0.1")
        .on_request(|request, response| {
            // The lab's trace of each file served, to logcat: docs/native/evidence/viewer-in-tauri.md §Rerun.
            eprintln!("viewer-tauri served {}", request.url());
            for (name, value) in HEADERS {
                response.add_header(name, value);
            }
            if request.url().starts_with("/series/") {
                response.add_header("Content-Type", "application/json");
            }
        })
        .build();
    tauri::Builder::default()
        .plugin(localhost)
        .setup(drive::open)
        .build(tauri::generate_context!())
        .expect("the app builds")
        .run(drive::on_event);
}
