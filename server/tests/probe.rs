//! `series-probe` against a real `series-server` process: deploy/README.md §Health.

use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::time::Duration;

struct Server {
    child: Child,
    port: u16,
    dir: PathBuf,
}

impl Drop for Server {
    fn drop(&mut self) {
        signal(&self.child, libc::SIGCONT);
        let _ = self.child.kill();
        let _ = self.child.wait();
        let _ = std::fs::remove_dir_all(&self.dir);
    }
}

fn signal(child: &Child, sig: libc::c_int) {
    // SAFETY: `kill` takes a pid and a signal number; the pid is our own child's, not yet reaped.
    assert_eq!(unsafe { libc::kill(child.id() as libc::pid_t, sig) }, 0, "kill({sig})");
}

/// A 90-day certificate, as a supplied one is: the probe must not hold it to the browser's two-week pin rule.
fn write_cert(dir: &Path, name: &str) -> (PathBuf, PathBuf) {
    let now = time::OffsetDateTime::now_utc();
    let key = rcgen::KeyPair::generate_for(&rcgen::PKCS_ECDSA_P256_SHA256).expect("key");
    let mut params = rcgen::CertificateParams::new(vec!["pacs.example".to_string()]).expect("params");
    params.not_before = now - time::Duration::hours(1);
    params.not_after = now + time::Duration::days(90);
    let cert = params.self_signed(&key).expect("self-signed");
    let (cert_path, key_path) = (dir.join(format!("{name}.pem")), dir.join(format!("{name}.key")));
    std::fs::write(&cert_path, cert.pem()).expect("cert pem");
    std::fs::write(&key_path, key.serialize_pem()).expect("key pem");
    (cert_path, key_path)
}

fn start_server(test: &str) -> Server {
    start_server_bound(test, "127.0.0.1")
}

fn start_server_bound(test: &str, bind: &str) -> Server {
    let dir = std::env::temp_dir().join(format!("series-probe-{}-{test}", std::process::id()));
    std::fs::create_dir_all(&dir).expect("temp dir");
    let (cert, key) = write_cert(&dir, "served");
    let series = Path::new(env!("CARGO_MANIFEST_DIR")).join("../fixtures/us_cine_smoke/us_cine_smoke.sbnd");
    let child = Command::new(env!("CARGO_BIN_EXE_series-server"))
        .args(["--bind", bind, "--port", "0", "--series"])
        .arg(series)
        .arg("--cert-pem")
        .arg(&cert)
        .arg("--key-pem")
        .arg(&key)
        .stdout(std::fs::File::create(dir.join("server.log")).expect("server log"))
        .stderr(Stdio::null())
        .spawn()
        .expect("series-server");
    let port = bound_port(&dir.join("server.log"));
    let server = Server { child, port, dir };
    let ready_at = if bind == "0.0.0.0" { "127.0.0.1" } else { bind };
    assert!((0..40).any(|_| probe_at(&server, ready_at, "served") || pause()), "the server never answered a probe");
    server
}

/// The port the banner's `wt_url=` line names, once the server has printed it.
fn bound_port(log: &Path) -> u16 {
    for _ in 0..40 {
        let banner = std::fs::read_to_string(log).unwrap_or_default();
        if let Some(url) = banner.lines().find_map(|line| line.strip_prefix("wt_url=")) {
            let port = url.trim_end_matches('/').rsplit(':').next().expect("a port in wt_url");
            return port.parse().expect("wt_url's port");
        }
        pause();
    }
    panic!("the server never printed its wt_url");
}

fn pause() -> bool {
    std::thread::sleep(Duration::from_millis(250));
    false
}

fn probe(server: &Server, cert: &str) -> bool {
    probe_at(server, "127.0.0.1", cert)
}

fn probe_at(server: &Server, host: &str, cert: &str) -> bool {
    Command::new(env!("CARGO_BIN_EXE_series-probe"))
        .args(["--addr", &format!("{host}:{}", server.port), "--cert-pem"])
        .arg(server.dir.join(format!("{cert}.pem")))
        .stderr(Stdio::null())
        .status()
        .expect("series-probe")
        .success()
}

/// A server that answers passes; the same server stopped (SIGSTOP, a whole-process hang) fails within the
/// probe's timeout; resumed, it passes again.
#[test]
fn the_probe_fails_while_the_server_hangs() {
    let server = start_server("hang");
    assert!(probe(&server, "served"), "a live server failed the probe");
    signal(&server.child, libc::SIGSTOP);
    let started = std::time::Instant::now();
    assert!(!probe(&server, "served"), "a stopped server passed the probe");
    assert!(started.elapsed() < Duration::from_secs(3), "the probe took {:?} to fail", started.elapsed());
    signal(&server.child, libc::SIGCONT);
    assert!((0..8).any(|_| probe(&server, "served") || pause()), "the resumed server failed the probe");
}

/// A probe leaves no line in the server's log, so a healthcheck every 2 s does not fill it.
#[test]
fn a_probe_is_not_logged() {
    let server = start_server("quiet");
    let log = || std::fs::read_to_string(server.dir.join("server.log")).expect("server log");
    let before = log();
    assert!(before.contains("series_server"), "the server logs nowhere this test reads: {before:?}");
    assert!((0..5).all(|_| probe(&server, "served")), "a live server failed the probe");
    std::thread::sleep(Duration::from_millis(200));
    assert_eq!(log(), before, "the probes were logged");
}

/// The probe trusts only the certificate it is given: a live server with another certificate fails it.
#[test]
fn the_probe_trusts_only_the_given_certificate() {
    let server = start_server("trust");
    write_cert(&server.dir, "other");
    assert!(!probe(&server, "other"), "the probe passed on a certificate the server does not serve");
}

/// A host told to bind every address (`PUBLISH_ADDR=0.0.0.0`) gets the probe `--addr 0.0.0.0:<port>`: it must pass
/// against that server, or compose never marks it healthy and `web` never starts.
#[test]
fn the_probe_reaches_a_server_bound_to_every_address() {
    let server = start_server_bound("unspecified", "0.0.0.0");
    assert!(probe_at(&server, "0.0.0.0", "served"), "a live server bound to 0.0.0.0 failed the probe at 0.0.0.0");
}

/// A specified address is dialled as given, not replaced by the loopback: a server bound to 127.0.0.2 alone passes.
#[cfg(target_os = "linux")]
#[test]
fn the_probe_dials_a_specified_address_as_given() {
    let server = start_server_bound("specified", "127.0.0.2");
    assert!(probe_at(&server, "127.0.0.2", "served"), "a live server bound to 127.0.0.2 failed the probe there");
}
