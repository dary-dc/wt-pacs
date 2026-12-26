//! The web view's proxy inside the phone: each `CONNECT` to an origin it serves becomes one QUIC stream to the relay's
//! end at the server, which opens the matching one of its own ports and nothing else. docs/app/evidence/page-through-our-proxy.md

use anyhow::{bail, Context, Result};
use clap::{Parser, Subcommand};
use rustls::client::danger::{HandshakeSignatureValid, ServerCertVerified, ServerCertVerifier};
use rustls::pki_types::{CertificateDer, PrivateKeyDer, ServerName, UnixTime};
use rustls::{DigitallySignedStruct, SignatureScheme};
use std::net::SocketAddr;
use std::sync::Arc;
use std::time::Duration;
use tokio::io::{AsyncRead, AsyncReadExt, AsyncWrite, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::Mutex;

const ALPN: &[u8] = b"page-relay";
const ESTABLISHED: &[u8] = b"HTTP/1.1 200 Connection Established\r\n\r\n";
const HEAD_MAX: usize = 4096;

#[derive(Parser)]
struct Args {
    #[command(subcommand)]
    end: End,
}

#[derive(Subcommand)]
enum End {
    /// The phone's end: an HTTP CONNECT proxy on loopback for the web view.
    Phone {
        #[arg(long, default_value = "127.0.0.1:8118")]
        listen: String,
        /// The relay's end at the server, `host:port` (UDP).
        #[arg(long)]
        server: String,
        /// SHA-256 of the server end's certificate, hex.
        #[arg(long)]
        cert_sha256: String,
        /// A `host:port` a CONNECT may name, once each; any other is refused. The n-th is the server end's n-th target.
        #[arg(long, required = true)]
        origin: Vec<String>,
        /// A mutant: flip the byte at this offset of each tunnel's server-to-page bytes.
        #[arg(long)]
        alter_byte: Option<u64>,
    },
    /// The server's end: each QUIC stream opens the `target` its first byte numbers, and no other address.
    Server {
        #[arg(long, default_value = "0.0.0.0:4434")]
        listen: SocketAddr,
        #[arg(long, required = true)]
        target: Vec<SocketAddr>,
    },
}

#[tokio::main]
async fn main() -> Result<()> {
    let _ = rustls::crypto::ring::default_provider().install_default();
    match Args::parse().end {
        End::Phone {
            listen,
            server,
            cert_sha256,
            origin,
            alter_byte,
        } => phone(&listen, &server, &cert_sha256, &origin, alter_byte).await,
        End::Server { listen, target } => server(listen, Arc::new(target)).await,
    }
}

fn note(what: std::fmt::Arguments) {
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap_or_default();
    eprintln!("{:.3} {what}", now.as_secs_f64());
}

fn transport() -> Arc<quinn::TransportConfig> {
    let mut t = quinn::TransportConfig::default();
    t.keep_alive_interval(Some(Duration::from_secs(2)));
    t.max_idle_timeout(Some(Duration::from_secs(30).try_into().expect("30 s fits")));
    Arc::new(t)
}

async fn phone(
    listen: &str,
    server: &str,
    pin: &str,
    origins: &[String],
    alter_byte: Option<u64>,
) -> Result<()> {
    let server: SocketAddr = tokio::net::lookup_host(server)
        .await?
        .next()
        .context("no address for --server")?;
    let pin = hex(pin)?;
    let mut tls = rustls::ClientConfig::builder()
        .dangerous()
        .with_custom_certificate_verifier(Arc::new(Pinned(pin)))
        .with_no_client_auth();
    tls.alpn_protocols = vec![ALPN.to_vec()];
    let mut config = quinn::ClientConfig::new(Arc::new(
        quinn::crypto::rustls::QuicClientConfig::try_from(tls)?,
    ));
    config.transport_config(transport());
    let endpoint = quinn::Endpoint::client("0.0.0.0:0".parse()?)?;
    let dialer = Arc::new(Dialer {
        endpoint,
        config,
        server,
        live: Mutex::new(None),
    });
    let listener = TcpListener::bind(listen).await?;
    note(format_args!(
        "phone end on {}, origins {origins:?}, server end {server}",
        listener.local_addr()?
    ));
    for tunnel in 1u64.. {
        let (tcp, _) = listener.accept().await?;
        let (dialer, origins) = (dialer.clone(), origins.to_vec());
        tokio::spawn(async move {
            match carry(tunnel, tcp, &dialer, &origins, alter_byte).await {
                Ok((up, down)) => note(format_args!(
                    "tunnel {tunnel} closed, {up} B up, {down} B down"
                )),
                Err(e) => note(format_args!("tunnel {tunnel} ended: {e:#}")),
            }
        });
    }
    unreachable!()
}

struct Dialer {
    endpoint: quinn::Endpoint,
    config: quinn::ClientConfig,
    server: SocketAddr,
    live: Mutex<Option<quinn::Connection>>,
}

impl Dialer {
    /// The live connection, else a new one: a closed connection is dialled again at the next tunnel only.
    async fn connection(&self) -> Result<quinn::Connection> {
        let mut live = self.live.lock().await;
        if let Some(c) = live.as_ref().filter(|c| c.close_reason().is_none()) {
            return Ok(c.clone());
        }
        let c = self
            .endpoint
            .connect_with(self.config.clone(), self.server, "page-relay")?
            .await?;
        note(format_args!("connection to {} up", self.server));
        tokio::spawn(watch(c.clone()));
        *live = Some(c.clone());
        Ok(c)
    }
}

async fn carry(
    tunnel: u64,
    mut tcp: TcpStream,
    dialer: &Dialer,
    origins: &[String],
    alter: Option<u64>,
) -> Result<(u64, u64)> {
    tcp.set_nodelay(true)?;
    let target = connect_target(&mut tcp).await?;
    let Some(index) = origins.iter().position(|o| *o == target) else {
        tcp.write_all(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
            .await?;
        bail!("refused CONNECT {target}");
    };
    let (mut send, recv) = dialer.connection().await?.open_bi().await?;
    send.write_all(&[index as u8]).await?;
    tcp.write_all(ESTABLISHED).await?;
    note(format_args!("tunnel {tunnel} to {target} open"));
    let (from_page, to_page) = tcp.into_split();
    let (up, down) = tokio::join!(pipe(from_page, send, None), pipe(recv, to_page, alter));
    Ok((up?, down?))
}

/// The CONNECT line's `host:port`, the head read up to its blank line.
async fn connect_target(tcp: &mut TcpStream) -> Result<String> {
    let mut head = Vec::new();
    let mut byte = [0u8; 1];
    while !head.ends_with(b"\r\n\r\n") {
        if head.len() >= HEAD_MAX || tcp.read(&mut byte).await? == 0 {
            bail!("no request head");
        }
        head.push(byte[0]);
    }
    let line = String::from_utf8_lossy(&head);
    let mut words = line.split_whitespace();
    match (words.next(), words.next()) {
        (Some("CONNECT"), Some(target)) => Ok(target.to_owned()),
        _ => {
            tcp.write_all(b"HTTP/1.1 405 Method Not Allowed\r\nContent-Length: 0\r\n\r\n")
                .await?;
            bail!("not a CONNECT: {}", line.lines().next().unwrap_or(""))
        }
    }
}

/// Copies until the reader ends, then ends the writer; `alter` is the offset of the one byte the mutant flips.
async fn pipe(
    mut from: impl AsyncRead + Unpin,
    mut to: impl AsyncWrite + Unpin,
    alter: Option<u64>,
) -> Result<u64> {
    let mut buf = vec![0u8; 64 * 1024];
    let mut total = 0u64;
    loop {
        let n = match from.read(&mut buf).await {
            Ok(0) | Err(_) => break,
            Ok(n) => n,
        };
        if let Some(at) = alter.filter(|at| (total..total + n as u64).contains(at)) {
            buf[(at - total) as usize] ^= 0x01;
            note(format_args!("mutant: flipped byte {at} of a tunnel"));
        }
        to.write_all(&buf[..n]).await?;
        total += n as u64;
    }
    let _ = to.shutdown().await;
    Ok(total)
}

async fn server(listen: SocketAddr, targets: Arc<Vec<SocketAddr>>) -> Result<()> {
    let cert = rcgen::generate_simple_self_signed(vec!["page-relay".into()])?;
    let der = CertificateDer::from(cert.cert.der().to_vec());
    let key = PrivateKeyDer::try_from(cert.key_pair.serialize_der()).map_err(anyhow::Error::msg)?;
    println!(
        "cert_sha256={}",
        to_hex(ring::digest::digest(&ring::digest::SHA256, &der).as_ref())
    );
    let mut tls = rustls::ServerConfig::builder()
        .with_no_client_auth()
        .with_single_cert(vec![der], key)?;
    tls.alpn_protocols = vec![ALPN.to_vec()];
    let mut config = quinn::ServerConfig::with_crypto(Arc::new(
        quinn::crypto::rustls::QuicServerConfig::try_from(tls)?,
    ));
    config.transport_config(transport());
    let endpoint = quinn::Endpoint::server(config, listen)?;
    note(format_args!("server end on {listen}, targets {targets:?}"));
    while let Some(incoming) = endpoint.accept().await {
        let targets = targets.clone();
        tokio::spawn(async move {
            match incoming.await {
                Ok(c) => serve(c, targets).await,
                Err(e) => note(format_args!("handshake failed: {e}")),
            }
        });
    }
    Ok(())
}

async fn serve(c: quinn::Connection, targets: Arc<Vec<SocketAddr>>) {
    note(format_args!(
        "connection {} from {}",
        c.stable_id(),
        c.remote_address()
    ));
    tokio::spawn(watch(c.clone()));
    while let Ok((send, mut recv)) = c.accept_bi().await {
        let (id, targets) = (c.stable_id(), targets.clone());
        tokio::spawn(async move {
            let out = async {
                let mut index = [0u8; 1];
                recv.read_exact(&mut index).await?;
                let target = *targets.get(index[0] as usize).context("no such target")?;
                let tcp = TcpStream::connect(target).await?;
                note(format_args!("connection {id} stream to {target} open"));
                tcp.set_nodelay(true)?;
                let (from_server, to_server) = tcp.into_split();
                let (up, down) =
                    tokio::join!(pipe(recv, to_server, None), pipe(from_server, send, None));
                anyhow::Ok((up?, down?))
            };
            match out.await {
                Ok((up, down)) => note(format_args!(
                    "connection {id} stream closed, {up} B up, {down} B down"
                )),
                Err(e) => note(format_args!("connection {id} stream ended: {e:#}")),
            }
        });
    }
    note(format_args!(
        "connection {} closed: {:?}",
        c.stable_id(),
        c.close_reason()
    ));
}

/// A line each time the peer's address changes, so a move is seen from either end.
async fn watch(c: quinn::Connection) {
    let mut seen = c.remote_address();
    while c.close_reason().is_none() {
        tokio::time::sleep(Duration::from_millis(200)).await;
        let now = c.remote_address();
        if now != seen {
            note(format_args!(
                "connection {} peer moved {seen} -> {now}",
                c.stable_id()
            ));
            seen = now;
        }
    }
}

#[derive(Debug)]
struct Pinned([u8; 32]);

impl ServerCertVerifier for Pinned {
    fn verify_server_cert(
        &self,
        end: &CertificateDer,
        _: &[CertificateDer],
        _: &ServerName,
        _: &[u8],
        _: UnixTime,
    ) -> Result<ServerCertVerified, rustls::Error> {
        if ring::digest::digest(&ring::digest::SHA256, end).as_ref() == self.0 {
            Ok(ServerCertVerified::assertion())
        } else {
            Err(rustls::Error::General(
                "certificate not the pinned one".into(),
            ))
        }
    }
    fn verify_tls12_signature(
        &self,
        _: &[u8],
        _: &CertificateDer,
        _: &DigitallySignedStruct,
    ) -> Result<HandshakeSignatureValid, rustls::Error> {
        Err(rustls::Error::General("TLS 1.2 not offered".into()))
    }
    fn verify_tls13_signature(
        &self,
        m: &[u8],
        cert: &CertificateDer,
        dss: &DigitallySignedStruct,
    ) -> Result<HandshakeSignatureValid, rustls::Error> {
        rustls::crypto::verify_tls13_signature(
            m,
            cert,
            dss,
            &rustls::crypto::ring::default_provider().signature_verification_algorithms,
        )
    }
    fn supported_verify_schemes(&self) -> Vec<SignatureScheme> {
        rustls::crypto::ring::default_provider()
            .signature_verification_algorithms
            .supported_schemes()
    }
}

fn hex(s: &str) -> Result<[u8; 32]> {
    let bytes: Vec<u8> = (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(s.get(i..i + 2).unwrap_or("zz"), 16))
        .collect::<Result<_, _>>()?;
    bytes
        .try_into()
        .map_err(|_| anyhow::anyhow!("--cert-sha256: 64 hex digits"))
}

fn to_hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}
