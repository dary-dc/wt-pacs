//! A session on `docs/WIRE.md` §The raw QUIC mapping: the control stream out, envelopes in, each reported as an
//! event tagged with its connection's number.

use anyhow::{Context, Result};
use fod::{check_fod_len, decode_fod_body, encode_fod_msg, FodMsg};
use frame_envelope::{envelope_len, FRAME_HEAD_LEN};
use std::sync::Arc;
use std::time::Instant;
use tokio::sync::mpsc::UnboundedSender;
use wtransport::quinn;
use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
use wtransport::tls::{rustls::RootCertStore, Sha256Digest};

pub const ALPN: &[u8] = b"wt-pacs/1";

pub enum Net {
    /// Any media bytes read: what ends the silence.
    Read {
        at: Instant,
    },
    Handshake {
        conn: u32,
        at: Instant,
        note: &'static str,
    },
    FirstByte {
        frame: u32,
        at: Instant,
    },
    Whole {
        frame: u32,
        bytes: u64,
        at: Instant,
    },
    Broken {
        conn: u32,
        frame: Option<u32>,
        bytes: u64,
        at: Instant,
        why: String,
    },
    Refused {
        frame: u32,
        reason: String,
        at: Instant,
    },
    Closed {
        conn: u32,
        at: Instant,
        why: String,
    },
}

/// One client configuration for every dial, so its session tickets carry from one connection to the next.
pub fn client_config(cert_sha256: [u8; 32], zero_rtt: bool) -> Result<quinn::ClientConfig> {
    let pin = ServerHashVerification::new([Sha256Digest::new(cert_sha256)]);
    let mut tls = build_default_tls_config(Arc::new(RootCertStore::empty()), Some(Arc::new(pin)));
    tls.alpn_protocols = vec![ALPN.to_vec()];
    tls.enable_early_data = zero_rtt;
    Ok(quinn::ClientConfig::new(Arc::new(
        quinn::crypto::rustls::QuicClientConfig::try_from(tls)?,
    )))
}

pub struct Session {
    pub connection: quinn::Connection,
    control: quinn::SendStream,
}

/// The control stream opens at once on a 0-RTT connection; its `Handshake` event comes when the server accepts
/// or rejects the early data.
pub async fn open(
    connecting: quinn::Connecting,
    zero_rtt: bool,
    conn: u32,
    net: UnboundedSender<Net>,
) -> Result<Session> {
    let connection = if !zero_rtt {
        let c = connecting.await.context("handshake")?;
        let _ = net.send(Net::Handshake {
            conn,
            at: Instant::now(),
            note: "1rtt",
        });
        c
    } else {
        match connecting.into_0rtt() {
            Ok((c, accepted)) => {
                let net = net.clone();
                tokio::spawn(async move {
                    let note = if accepted.await {
                        "0rtt_accepted"
                    } else {
                        "0rtt_rejected"
                    };
                    let _ = net.send(Net::Handshake {
                        conn,
                        at: Instant::now(),
                        note,
                    });
                });
                c
            }
            Err(connecting) => {
                let c = connecting.await.context("handshake")?;
                let _ = net.send(Net::Handshake {
                    conn,
                    at: Instant::now(),
                    note: "0rtt_unavailable",
                });
                c
            }
        }
    };
    let (control, recv) = connection
        .open_bi()
        .await
        .context("open the control stream")?;
    tokio::spawn(refusals(recv, net.clone()));
    tokio::spawn(media(connection.clone(), conn, net.clone()));
    let watched = connection.clone();
    tokio::spawn(async move {
        let why = watched.closed().await.to_string();
        let _ = net.send(Net::Closed {
            conn,
            at: Instant::now(),
            why,
        });
    });
    Ok(Session {
        connection,
        control,
    })
}

impl Session {
    pub async fn send(&mut self, msg: &FodMsg) -> Result<()> {
        self.control
            .write_all(&encode_fod_msg(msg)?)
            .await
            .context("write FoD")
    }
}

async fn media(connection: quinn::Connection, conn: u32, net: UnboundedSender<Net>) {
    while let Ok(uni) = connection.accept_uni().await {
        tokio::spawn(envelopes(uni, conn, net.clone()));
    }
}

/// Reads a media stream's envelopes to its end, keeping none of their bytes.
async fn envelopes(mut uni: quinn::RecvStream, conn: u32, net: UnboundedSender<Net>) {
    let mut scratch = vec![0u8; 64 << 10];
    loop {
        let mut head = [0u8; FRAME_HEAD_LEN];
        let mut got = 0;
        while got < head.len() {
            match uni.read(&mut head[got..]).await {
                Ok(Some(n)) => {
                    let _ = net.send(Net::Read { at: Instant::now() });
                    got += n;
                    if got == head.len() {
                        let frame = u32::from_be_bytes(head[4..].try_into().expect("4 bytes"));
                        let _ = net.send(Net::FirstByte {
                            frame,
                            at: Instant::now(),
                        });
                    }
                }
                Ok(None) if got == 0 => return,
                end => {
                    let why = end.map_or_else(|e| e.to_string(), |_| "ended inside a head".into());
                    let _ = net.send(Net::Broken {
                        conn,
                        frame: None,
                        bytes: got as u64,
                        at: Instant::now(),
                        why,
                    });
                    return;
                }
            }
        }
        let frame = u32::from_be_bytes(head[4..].try_into().expect("4 bytes"));
        let total = match envelope_len(head[..4].try_into().expect("4 bytes")) {
            Ok(len) => 4 + len as u64,
            Err(why) => {
                let _ = net.send(Net::Broken {
                    conn,
                    frame: Some(frame),
                    bytes: got as u64,
                    at: Instant::now(),
                    why,
                });
                return;
            }
        };
        let mut read = FRAME_HEAD_LEN as u64;
        while read < total {
            let room = scratch.len().min((total - read) as usize);
            match uni.read(&mut scratch[..room]).await {
                Ok(Some(n)) => {
                    let _ = net.send(Net::Read { at: Instant::now() });
                    read += n as u64;
                }
                end => {
                    let why = end.map_or_else(|e| e.to_string(), |_| "ended inside a frame".into());
                    let _ = net.send(Net::Broken {
                        conn,
                        frame: Some(frame),
                        bytes: read,
                        at: Instant::now(),
                        why,
                    });
                    return;
                }
            }
        }
        let _ = net.send(Net::Whole {
            frame,
            bytes: total,
            at: Instant::now(),
        });
    }
}

async fn refusals(mut recv: quinn::RecvStream, net: UnboundedSender<Net>) {
    loop {
        let mut len = [0u8; 4];
        if recv.read_exact(&mut len).await.is_err() {
            return;
        }
        let len = u32::from_le_bytes(len) as usize;
        let mut body = vec![0u8; len];
        if check_fod_len(len).is_err() || recv.read_exact(&mut body).await.is_err() {
            return;
        }
        if let Ok(FodMsg::FrameError {
            frame_index,
            reason,
        }) = decode_fod_body(&body)
        {
            let _ = net.send(Net::Refused {
                frame: frame_index,
                reason,
                at: Instant::now(),
            });
        }
    }
}
