//! One slow HTTP/3 body for any `GET`, on the QUIC stack series-server runs, with a moved connection accepted; each
//! connection's peer address is a JSON row on stdout at the start, at every change and at the close.
//! docs/transport/evidence/http3-switch.md
//!
//!   http3-get --port 4443 --bind 127.0.0.1 --cert-pem C --key-pem K [--chunks 60] [--bytes 102400] [--pace-ms 1000]
use std::net::{IpAddr, SocketAddr};
use std::sync::Arc;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use anyhow::{bail, Context, Result};
use bytes::Bytes;
use rustls::pki_types::pem::PemObject;
use rustls::pki_types::{CertificateDer, PrivateKeyDer};

struct Body {
    chunks: usize,
    bytes: usize,
    pace: Duration,
}

fn unix_ms() -> u128 {
    SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_millis()
}

fn row(conn: usize, fields: serde_json::Value) {
    let mut row = serde_json::json!({ "unix_ms": unix_ms(), "conn": conn });
    row.as_object_mut().unwrap().extend(fields.as_object().unwrap().clone());
    println!("{row}");
}

#[tokio::main]
async fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let arg = |k: &str| args.iter().position(|a| a == k).and_then(|i| args.get(i + 1)).cloned();
    let number = |k: &str, d: u64| -> Result<u64> { Ok(arg(k).map(|v| v.parse()).transpose()?.unwrap_or(d)) };
    let (Some(cert), Some(key)) = (arg("--cert-pem"), arg("--key-pem")) else { bail!("--cert-pem and --key-pem") };
    let bind: IpAddr = arg("--bind").unwrap_or("127.0.0.1".into()).parse()?;
    let addr = SocketAddr::new(bind, number("--port", 4443)? as u16);
    let body = Arc::new(Body {
        chunks: number("--chunks", 60)? as usize,
        bytes: number("--bytes", 102_400)? as usize,
        pace: Duration::from_millis(number("--pace-ms", 1000)?),
    });

    let chain = CertificateDer::pem_file_iter(&cert)?.collect::<Result<Vec<_>, _>>()?;
    let mut tls = rustls::ServerConfig::builder_with_provider(Arc::new(rustls::crypto::ring::default_provider()))
        .with_protocol_versions(&[&rustls::version::TLS13])?
        .with_no_client_auth()
        .with_single_cert(chain, PrivateKeyDer::from_pem_file(&key)?)?;
    tls.alpn_protocols = vec![b"h3".to_vec()];
    let mut quic = quinn::ServerConfig::with_crypto(Arc::new(quinn::crypto::rustls::QuicServerConfig::try_from(tls)?));
    quic.migration(true);
    let endpoint = quinn::Endpoint::server(quic, addr).with_context(|| format!("bind {addr}"))?;
    eprintln!("http3-get on {addr}: {} x {} B, one each {:?}", body.chunks, body.bytes, body.pace);

    while let Some(incoming) = endpoint.accept().await {
        let body = body.clone();
        tokio::spawn(async move {
            if let Err(err) = serve(incoming, body).await {
                eprintln!("connection: {err:#}");
            }
        });
    }
    Ok(())
}

async fn serve(incoming: quinn::Incoming, body: Arc<Body>) -> Result<()> {
    let connection = incoming.await?;
    let conn = connection.stable_id();
    tokio::spawn(watch_peer(connection.clone()));
    let mut h3 = h3::server::Connection::new(h3_quinn::Connection::new(connection)).await?;
    while let Some(resolver) = h3.accept().await? {
        let body = body.clone();
        tokio::spawn(async move {
            let result = async {
                let (request, mut stream) = resolver.resolve_request().await?;
                row(conn, serde_json::json!({ "request": request.uri().to_string() }));
                let response = http::Response::builder()
                    .status(200)
                    .header("access-control-allow-origin", "*")
                    .header("cache-control", "no-store")
                    .header("content-type", "application/octet-stream")
                    .header("content-length", body.chunks * body.bytes)
                    .body(())?;
                stream.send_response(response).await?;
                let chunk = Bytes::from(vec![0u8; body.bytes]);
                for i in 0..body.chunks {
                    if i > 0 {
                        tokio::time::sleep(body.pace).await;
                    }
                    stream.send_data(chunk.clone()).await?;
                }
                stream.finish().await?;
                row(conn, serde_json::json!({ "sent": body.chunks * body.bytes }));
                anyhow::Ok(())
            }
            .await;
            if let Err(err) = result {
                row(conn, serde_json::json!({ "failed": format!("{err:#}") }));
            }
        });
    }
    Ok(())
}

async fn watch_peer(connection: quinn::Connection) {
    let conn = connection.stable_id();
    let mut remote = connection.remote_address();
    row(conn, serde_json::json!({ "remote": remote.to_string() }));
    loop {
        tokio::select! {
            reason = connection.closed() => {
                row(conn, serde_json::json!({ "closed": reason.to_string() }));
                return;
            }
            _ = tokio::time::sleep(Duration::from_millis(200)) => {
                if connection.remote_address() != remote {
                    remote = connection.remote_address();
                    row(conn, serde_json::json!({ "remote": remote.to_string() }));
                }
            }
        }
    }
}
