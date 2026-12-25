//! Exits 0 when the server on this host finishes a QUIC handshake within the timeout, 1 otherwise. deploy/README.md §Health

use anyhow::{bail, Context, Result};
use clap::Parser;
use rustls::client::danger::{HandshakeSignatureValid, ServerCertVerified, ServerCertVerifier};
use rustls::crypto::{
    ring, verify_tls12_signature, verify_tls13_signature, WebPkiSupportedAlgorithms,
};
use rustls::pki_types::{CertificateDer, ServerName, UnixTime};
use rustls::{DigitallySignedStruct, SignatureScheme};
use series_server::PROBE_ALPN;
use std::net::{Ipv4Addr, Ipv6Addr, SocketAddr};
use std::path::PathBuf;
use std::sync::Arc;
use std::time::Duration;
use wtransport::quinn;
use wtransport::tls::Certificate;

#[derive(Parser)]
#[command(name = "series-probe")]
struct Args {
    /// The server's address as it binds it: under `compose.host.yml`, `PUBLISH_ADDR` and its port; an unspecified one is dialled at the loopback.
    #[arg(long, default_value = "127.0.0.1:4433")]
    addr: SocketAddr,
    /// The certificate the server serves; the probe trusts that leaf and nothing else.
    #[arg(long)]
    cert_pem: PathBuf,
}

/// Under compose's 2 s healthcheck timeout. deploy/README.md §Health
const HANDSHAKE_TIMEOUT: Duration = Duration::from_millis(1500);

#[tokio::main(flavor = "current_thread")]
async fn main() -> std::process::ExitCode {
    match probe(Args::parse()).await {
        Ok(()) => std::process::ExitCode::SUCCESS,
        Err(err) => {
            eprintln!("series-probe: {err:#}");
            std::process::ExitCode::FAILURE
        }
    }
}

async fn probe(args: Args) -> Result<()> {
    let leaf = Certificate::load_pemfile(&args.cert_pem)
        .await
        .context("the server's certificate")?;
    let provider = Arc::new(ring::default_provider());
    let verifier = Arc::new(TheServersLeaf {
        der: leaf.der().to_vec(),
        algorithms: provider.signature_verification_algorithms,
    });
    let mut tls = rustls::ClientConfig::builder_with_provider(provider)
        .with_protocol_versions(&[&rustls::version::TLS13])?
        .dangerous()
        .with_custom_certificate_verifier(verifier)
        .with_no_client_auth();
    tls.alpn_protocols = vec![PROBE_ALPN.to_vec()];
    let config = quinn::ClientConfig::new(Arc::new(
        quinn::crypto::rustls::QuicClientConfig::try_from(tls)?,
    ));
    let (any, loopback): (SocketAddr, SocketAddr) = if args.addr.is_ipv6() {
        (
            (Ipv6Addr::UNSPECIFIED, 0).into(),
            (Ipv6Addr::LOCALHOST, args.addr.port()).into(),
        )
    } else {
        (
            (Ipv4Addr::UNSPECIFIED, 0).into(),
            (Ipv4Addr::LOCALHOST, args.addr.port()).into(),
        )
    };
    let remote = if args.addr.ip().is_unspecified() {
        loopback
    } else {
        args.addr
    };
    let endpoint = quinn::Endpoint::client(any)?;
    let handshake = endpoint.connect_with(config, remote, "localhost")?;
    let answered = async {
        handshake
            .await
            .context("handshake")?
            .close(quinn::VarInt::from_u32(0), b"");
        endpoint.wait_idle().await;
        Ok(())
    };
    match tokio::time::timeout(HANDSHAKE_TIMEOUT, answered).await {
        Ok(result) => result,
        Err(_) => bail!("no handshake in {HANDSHAKE_TIMEOUT:?}"),
    }
}

/// Trusts exactly the certificate the server was started with: the probe checks liveness, not a name or a date.
#[derive(Debug)]
struct TheServersLeaf {
    der: Vec<u8>,
    algorithms: WebPkiSupportedAlgorithms,
}

impl ServerCertVerifier for TheServersLeaf {
    fn verify_server_cert(
        &self,
        end_entity: &CertificateDer,
        _intermediates: &[CertificateDer],
        _server_name: &ServerName,
        _ocsp_response: &[u8],
        _now: UnixTime,
    ) -> Result<ServerCertVerified, rustls::Error> {
        if end_entity.as_ref() == self.der {
            Ok(ServerCertVerified::assertion())
        } else {
            Err(rustls::CertificateError::UnknownIssuer.into())
        }
    }

    fn verify_tls12_signature(
        &self,
        message: &[u8],
        cert: &CertificateDer,
        dss: &DigitallySignedStruct,
    ) -> Result<HandshakeSignatureValid, rustls::Error> {
        verify_tls12_signature(message, cert, dss, &self.algorithms)
    }

    fn verify_tls13_signature(
        &self,
        message: &[u8],
        cert: &CertificateDer,
        dss: &DigitallySignedStruct,
    ) -> Result<HandshakeSignatureValid, rustls::Error> {
        verify_tls13_signature(message, cert, dss, &self.algorithms)
    }

    fn supported_verify_schemes(&self) -> Vec<SignatureScheme> {
        self.algorithms.supported_schemes()
    }
}
