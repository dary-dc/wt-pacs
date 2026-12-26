//! The relay alone on the host, for the lab's runs: prints the `ws_url` the page dials, its key included.

use anyhow::Result;
use clap::Parser;
use loopback_relay::Relay;
use native_client::transport::cert_hash;
use std::io::Read;

#[derive(Parser)]
struct Args {
    /// `https://host:port/`, the server's QUIC endpoint (or a link in front of it).
    #[arg(long)]
    server: String,
    /// The server's certificate by its hash; without it, the web's roots.
    #[arg(long)]
    cert_sha256: Option<String>,
    #[arg(long, default_value = "127.0.0.1:0")]
    listen: String,
    /// The key the page's upgrade must carry; without it, a new one for this launch. A kit names it ahead.
    #[arg(long)]
    key: Option<String>,
}

fn main() -> Result<()> {
    let args = Args::parse();
    let pin = args.cert_sha256.as_deref().map(cert_hash).transpose()?;
    let key = match args.key {
        Some(key) => key,
        None => {
            let mut random = [0u8; 16];
            std::fs::File::open("/dev/urandom")?.read_exact(&mut random)?;
            random.iter().map(|b| format!("{b:02x}")).collect()
        }
    };
    let relay = Relay::start(&args.server, pin, &args.listen, key.clone(), 0)?;
    println!("ws_url=ws://127.0.0.1:{}/?key={key}", relay.port());
    loop {
        std::thread::park();
    }
}
