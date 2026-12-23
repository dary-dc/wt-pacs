fn main() {
    println!("cargo:rerun-if-changed=../../patches/quinn-proto-0.11.19-probe-every-space.patch");
    println!("cargo:rerun-if-changed=../../patches/quinn-proto-0.11.19-reply-repeated-initial.patch");
    println!("cargo:rerun-if-changed=../../patches/quinn-proto-0.11.19-probe-rtt-clock-at-start.patch");
    println!("cargo:rerun-if-changed=../../scripts/patch_crate.sh");
    let lab = std::env::var_os("CARGO_FEATURE_LAB_PROBE_RTT_CLOCK_AT_START").is_some();
    let manifest = std::path::PathBuf::from(std::env::var("CARGO_MANIFEST_DIR").unwrap());
    let status = std::process::Command::new("bash")
        .arg(manifest.join("../../scripts/patch_crate.sh"))
        .arg("quinn-proto")
        .arg(std::env::var("OUT_DIR").unwrap())
        .env("PATCH_LAB", if lab { "1" } else { "" })
        .status()
        .expect("scripts/patch_crate.sh");
    assert!(status.success(), "scripts/patch_crate.sh quinn-proto failed");
}
