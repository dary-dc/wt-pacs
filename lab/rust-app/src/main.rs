//! The app's start on iOS and on a computer: the files beside it are the app's Documents, or the first argument.

fn main() -> anyhow::Result<()> {
    #[cfg(target_os = "ios")]
    rust_app::ios::listen();
    let files = std::env::args().nth(1).map(Into::into).unwrap_or_else(|| {
        let home = std::env::var("HOME").unwrap_or_default();
        std::path::PathBuf::from(home).join("Documents")
    });
    rust_app::run(files)
}
