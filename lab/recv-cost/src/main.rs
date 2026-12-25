//! One whole-series fill through a quinn client at its best, marked for the driver that counts its CPU.
//! lab/recv-cost/README.md
//!
//! Prints `start` and waits for a line on stdin; dials with the opening fill in the URL and reads every uni stream;
//! prints `end` and waits again; then checks every frame against `--digests` and prints one JSON row.
use anyhow::{ensure, Context, Result};
use clap::Parser;
use std::io::BufRead;
use std::net::UdpSocket;
use std::sync::Arc;
use std::time::{Duration, Instant};
use tokio::io::AsyncReadExt;
use web_transport_quinn::quinn;
/// The largest envelope a client reads (docs/WIRE.md §The envelope).
const MAX_FRAME_LEN: usize = 64 * 1024 * 1024;
const STREAM_WINDOW: u32 = 16 << 20;
const SOCKET_BUFFER: usize = 8 << 20;

#[derive(Parser)]
struct Args {
    /// The session URL; `?ask=fill:0-<last>` is added.
    #[arg(long)]
    url: String,
    /// One SHA-256 per line, frame 0 first, written when the series was made.
    #[arg(long)]
    digests: std::path::PathBuf,
    #[arg(long, default_value_t = 600_000)]
    timeout_ms: u64,
}

#[derive(Debug)]
struct AcceptAny(Arc<rustls::crypto::CryptoProvider>);

impl rustls::client::danger::ServerCertVerifier for AcceptAny {
    fn verify_server_cert(&self, _: &rustls::pki_types::CertificateDer<'_>, _: &[rustls::pki_types::CertificateDer<'_>],
        _: &rustls::pki_types::ServerName<'_>, _: &[u8], _: rustls::pki_types::UnixTime)
        -> Result<rustls::client::danger::ServerCertVerified, rustls::Error> {
        Ok(rustls::client::danger::ServerCertVerified::assertion())
    }
    fn verify_tls12_signature(&self, m: &[u8], c: &rustls::pki_types::CertificateDer<'_>, d: &rustls::DigitallySignedStruct)
        -> Result<rustls::client::danger::HandshakeSignatureValid, rustls::Error> {
        rustls::crypto::verify_tls12_signature(m, c, d, &self.0.signature_verification_algorithms)
    }
    fn verify_tls13_signature(&self, m: &[u8], c: &rustls::pki_types::CertificateDer<'_>, d: &rustls::DigitallySignedStruct)
        -> Result<rustls::client::danger::HandshakeSignatureValid, rustls::Error> {
        rustls::crypto::verify_tls13_signature(m, c, d, &self.0.signature_verification_algorithms)
    }
    fn supported_verify_schemes(&self) -> Vec<rustls::SignatureScheme> {
        self.0.signature_verification_algorithms.supported_schemes()
    }
}

fn mark(name: &str) -> Result<()> {
    println!("{name}");
    std::io::stdin().lock().read_line(&mut String::new())?;
    Ok(())
}

/// The client's socket with the largest receive buffer the system grants up to `SOCKET_BUFFER`: (socket, bytes granted).
fn socket() -> Result<(UdpSocket, usize)> {
    let s = socket2::Socket::new(socket2::Domain::IPV4, socket2::Type::DGRAM, Some(socket2::Protocol::UDP))?;
    s.set_recv_buffer_size(SOCKET_BUFFER)?;
    s.bind(&"127.0.0.1:0".parse::<std::net::SocketAddr>()?.into())?;
    let granted = s.recv_buffer_size()?;
    Ok((s.into(), granted))
}

/// Every envelope on one uni stream until it ends; the release sends one frame a stream, ranked.
async fn read_frames(mut uni: web_transport_quinn::RecvStream, tx: tokio::sync::mpsc::UnboundedSender<Result<(u32, Vec<u8>)>>) {
    loop {
        let n = match uni.read_u32().await {
            Ok(n) => n as usize,
            Err(_) => return,
        };
        let frame = async {
            ensure!(n > 4 && n <= MAX_FRAME_LEN, "invalid frame length {n}");
            let mut payload = vec![0u8; n];
            uni.read_exact(&mut payload).await.context("stream ended mid-envelope")?;
            let (index, body) = frame_envelope::unwrap(&payload).map_err(anyhow::Error::msg)?;
            Ok((index, body.to_vec()))
        }
        .await;
        let failed = frame.is_err();
        if tx.send(frame).is_err() || failed {
            return;
        }
    }
}

struct Fill {
    frames: Vec<(u32, Vec<u8>)>,
    ms: f64,
    stats: quinn::ConnectionStats,
}

async fn fill(args: &Args, count: usize, endpoint: quinn::Endpoint) -> Result<Fill> {
    let provider = Arc::new(rustls::crypto::ring::default_provider());
    let mut crypto = rustls::ClientConfig::builder_with_provider(provider.clone())
        .with_protocol_versions(&[&rustls::version::TLS13])?
        .dangerous()
        .with_custom_certificate_verifier(Arc::new(AcceptAny(provider)))
        .with_no_client_auth();
    crypto.alpn_protocols = vec![web_transport_quinn::ALPN.as_bytes().to_vec()];
    let mut transport = quinn::TransportConfig::default();
    transport.stream_receive_window(STREAM_WINDOW.into());
    let mut config = quinn::ClientConfig::new(Arc::new(quinn::crypto::rustls::QuicClientConfig::try_from(crypto)?));
    config.transport_config(Arc::new(transport));
    let client = web_transport_quinn::Client::new(endpoint, config);
    let url = url::Url::parse(&format!("{}?ask=fill:0-{}", args.url, count - 1))?;
    let t0 = Instant::now();
    let session = client.connect(url).await.context("connect")?;
    let (_control, _recv) = session.open_bi().await?;
    let (tx, mut rx) = tokio::sync::mpsc::unbounded_channel();
    let accepting = session.clone();
    tokio::spawn(async move {
        while let Ok(uni) = accepting.accept_uni().await {
            tokio::spawn(read_frames(uni, tx.clone()));
        }
    });
    let mut frames = Vec::with_capacity(count);
    while frames.len() < count {
        frames.push(rx.recv().await.context("session ended")?.with_context(|| format!("after {} frames", frames.len()))?);
    }
    let ms = t0.elapsed().as_secs_f64() * 1e3;
    let stats = quinn::Connection::stats(&session);
    session.close(0, b"done");
    Ok(Fill { frames, ms, stats })
}

#[tokio::main]
async fn main() -> Result<()> {
    let args = Args::parse();
    rustls::crypto::ring::default_provider()
        .install_default()
        .map_err(|_| anyhow::anyhow!("rustls ring provider already installed"))?;
    let digests: Vec<String> = std::fs::read_to_string(&args.digests)?.lines().map(str::to_owned).collect();
    let (socket, socket_buffer) = socket()?;
    let gro_segments = quinn_udp::UdpSocketState::new((&socket).into())?.gro_segments();
    let endpoint = quinn::Endpoint::new(quinn::EndpointConfig::default(), None, socket, Arc::new(quinn::TokioRuntime))?;
    mark("start")?;
    let fill = tokio::time::timeout(Duration::from_millis(args.timeout_ms), fill(&args, digests.len(), endpoint))
        .await
        .context("fill timed out")??;
    mark("end")?;
    let mut seen = vec![false; digests.len()];
    let (mut exact, mut bytes) = (0usize, 0u64);
    for (index, body) in &fill.frames {
        let i = *index as usize;
        ensure!(i < seen.len() && !seen[i], "frame {index} unexpected or repeated");
        seen[i] = true;
        bytes += body.len() as u64;
        let hex: String = ring::digest::digest(&ring::digest::SHA256, body).as_ref().iter().map(|b| format!("{b:02x}")).collect();
        exact += (hex == digests[i]) as usize;
    }
    let s = &fill.stats;
    println!(
        "{{\"frames\":{},\"exact\":{},\"bytes\":{},\"fill_ms\":{:.1},\"gro_segments\":{},\"socket_buffer\":{},\"apple_fast\":{},\
         \"rx_datagrams\":{},\"acks_sent\":{},\"rtt_us\":{}}}",
        fill.frames.len(), exact, bytes, fill.ms, gro_segments, socket_buffer, cfg!(feature = "apple-fast"),
        s.udp_rx.datagrams, s.frame_tx.acks, s.path.rtt.as_micros(),
    );
    Ok(())
}
