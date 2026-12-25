use clap::Parser;
use native_client::transport::{dial, Windows};
use std::process::Command;
use std::time::{Duration, Instant};

/// Enough that an exit which loses its close one time in four or more fails the test.
const FILLS: usize = 8;
const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/us_cine_smoke/us_cine_smoke.sbnd");

#[derive(Parser)]
struct Server {
    #[command(flatten)]
    serve: series_server::ServeConfig,
}

/// **`native-fill` gives its server place back as it exits.** On a server of one place, a dial
/// within a second of each of eight fills' exits is admitted, not refused while the server waits
/// out its idle timeout for a close that never left; an exit without the wait leaves it unsent
/// about three times in four. `docs/server/evidence/load-by-transport.md` §A1.
#[tokio::test(flavor = "multi_thread", worker_threads = 2)]
async fn a_finished_fill_gives_its_place_back() {
    let _ = wtransport::tls::rustls::crypto::ring::default_provider().install_default();
    let dir = std::env::temp_dir().join(format!("native-client-exit-{}", std::process::id()));
    std::fs::create_dir_all(&dir).expect("tmpdir");
    let identity = wtransport::Identity::self_signed(["localhost", "127.0.0.1"]).expect("certificate");
    let (cert, key) = (dir.join("cert.pem"), dir.join("key.pem"));
    identity.certificate_chain().store_pemfile(&cert).await.expect("cert.pem");
    identity.private_key().store_secret_pemfile(&key).await.expect("key.pem");
    let port = std::net::UdpSocket::bind("127.0.0.1:0").and_then(|s| s.local_addr()).expect("free port").port();
    let [cert, key] = [cert, key].map(|p| p.display().to_string());
    let args = ["s", "--series", FIXTURE, "--port", &port.to_string(), "--bind", "127.0.0.1", "--raw-quic"];
    let one_place = ["--max-sessions", "1", "--max-sessions-per-address", "1", "--cert-pem", &cert, "--key-pem", &key];
    tokio::spawn(series_server::run_server(Server::parse_from([&args[..], &one_place].concat()).serve, std::future::pending()));
    while std::net::UdpSocket::bind(("127.0.0.1", port)).is_ok() {
        tokio::time::sleep(Duration::from_millis(20)).await;
    }

    let hash = *identity.certificate_chain().as_slice()[0].hash().as_ref();
    let hex: String = hash.iter().map(|b| format!("{b:02x}")).collect();
    let url = format!("https://127.0.0.1:{port}/");
    for turn in 1..=FILLS {
        let fill = Command::new(env!("CARGO_BIN_EXE_native-fill"))
            .args(["--url", &url, "--cert-sha256", &hex, "--bundle", FIXTURE, "--fill", "0-2"])
            .output()
            .expect("native-fill");
        let exited = Instant::now();
        assert!(fill.status.success(), "fill {turn} failed: {}", String::from_utf8_lossy(&fill.stderr));
        let next = tokio::time::timeout(Duration::from_secs(1), dial(&url, hash, &Windows::default())).await;
        let Ok(Ok(next)) = next else { panic!("after fill {turn} the place was not back {:?} after its exit", exited.elapsed()) };
        next.close().await;
    }
    std::fs::remove_dir_all(&dir).ok();
}
