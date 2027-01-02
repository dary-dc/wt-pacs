//! Levers a deployment never pulls, compiled only under `lab-levers`. server/README.md §Lab only

use crate::media::frame_store::FrameStore;
use crate::transport::server::{largest_frame, Series, ServeConfig, Sessions};
use tracing::warn;
use wtransport::endpoint::IncomingSessionFuture;
use wtransport::quinn;

#[derive(clap::Args, Clone, Debug, PartialEq)]
pub struct LabLevers {
    /// Lab only: serve every frame as a miss, for measuring a series nobody has read. docs/adr/disk-access.md
    #[arg(long, default_value_t = false, conflicts_with = "root")]
    pub force_pool_reads: bool,
    /// Lab only: take each CONNECT and never answer it. docs/ARCHITECTURE.md §A dial that never settles
    #[arg(long, default_value_t = false)]
    pub hold_sessions: bool,
    /// Lab only: `false` sends each datagram alone, so netem on the sending host drops datagrams,
    /// not whole GSO batches (docs/rig-limits.md §3).
    #[arg(long, default_value_t = true, action = clap::ArgAction::Set)]
    pub segmentation_offload: bool,
    /// Lab only: before each frame, the send window is the congestion window plus two of the session's series' largest
    /// frames. docs/transport/link-conditions.md §ASKAHEAD
    #[arg(long, default_value_t = false)]
    pub send_window_follows_cwnd: bool,
    /// Lab only: the QUIC send window per connection, unacknowledged data held; quinn's own is 10 MB. docs/defaults.md
    #[arg(long, value_name = "BYTES")]
    pub send_window_bytes: Option<u64>,
    /// Lab only: the send window set once, after the handshake, to this rate × (its round trip + 25 ms) + 128 KiB.
    /// docs/transport/evidence/w-arms.md
    #[arg(long, value_name = "MBIT_S", conflicts_with_all = ["send_window_bytes", "send_window_follows_cwnd"])]
    pub send_window_from_handshake: Option<u64>,
    /// Lab only: the RTT assumed before the first sample, which sets the first probe timeout; quinn's own is 333 ms.
    #[arg(long, value_name = "MS")]
    pub initial_rtt_ms: Option<u64>,
    /// Lab only: packets acknowledged past one before it is declared lost; quinn's own is 3.
    /// docs/transport/evidence/reordering-on-quinn.md
    #[arg(long, value_name = "PACKETS")]
    pub packet_threshold: Option<u32>,
    /// Lab only: the age, in round trips, past which an unacknowledged packet is declared lost; quinn's own is 1.125.
    #[arg(long, value_name = "RTTS")]
    pub time_threshold: Option<f32>,
    /// Lab only: ask a peer that supports ACK frequency (quinn; not Chromium) for one ACK per this many packets.
    /// docs/native/evidence/computer-receive-cost.md
    #[arg(long, value_name = "PACKETS", value_parser = clap::value_parser!(u64).range(1..))]
    pub peer_ack_every: Option<u64>,
}

impl Default for LabLevers {
    fn default() -> Self {
        Self {
            force_pool_reads: false,
            hold_sessions: false,
            segmentation_offload: true,
            send_window_follows_cwnd: false,
            send_window_bytes: None,
            send_window_from_handshake: None,
            initial_rtt_ms: None,
            packet_threshold: None,
            time_threshold: None,
            peer_ack_every: None,
        }
    }
}

impl LabLevers {
    /// The levers every session is served with; warns for `--send-window-follows-cwnd`, as `apply` for the rest.
    pub(super) fn onto(&self, mut sessions: Sessions) -> Sessions {
        if self.send_window_follows_cwnd {
            match &sessions.series {
                Series::One(store) => warn!(
                    bytes = 2 * largest_frame(store),
                    "--send-window-follows-cwnd: the send window is cwnd + this; a lab flag, not a deployment one"
                ),
                Series::Tree(_) => warn!("--send-window-follows-cwnd: cwnd + two of each series' largest frames; a lab flag"),
            }
            sessions.lab.cwnd_follows = true;
        }
        if let Some(mbit) = self.send_window_from_handshake {
            warn!(mbit, "--send-window-from-handshake: a lab flag, not a deployment one");
            sessions.lab.handshake_rate_mbit = Some(mbit);
        }
        sessions
    }

    pub(super) fn forcing_misses(&self, mut store: FrameStore) -> FrameStore {
        if self.force_pool_reads {
            store.force_pool_reads();
        }
        store
    }
}

/// The levers a session carries, all off unless `LabLevers::onto` sets them.
#[derive(Clone, Default)]
pub(crate) struct SessionLevers {
    pub(crate) cwnd_follows: bool,
    pub(crate) handshake_rate_mbit: Option<u64>,
}

impl SessionLevers {
    /// Bytes the send window holds beyond cwnd for a session on `store`: two of its largest frames, when the lever is on.
    pub(crate) fn cwnd_ahead(&self, store: &FrameStore) -> Option<u64> {
        self.cwnd_follows.then(|| 2 * largest_frame(store))
    }

    pub(crate) fn link(&self, store: &FrameStore) -> LinkLevers {
        LinkLevers { cwnd_ahead: self.cwnd_ahead(store), handshake_rate_mbit: self.handshake_rate_mbit }
    }
}

/// What a QUIC link does before each frame under `--send-window-follows-cwnd`.
#[derive(Default)]
pub(crate) struct LinkLevers {
    /// The send window is set to cwnd + this before each frame.
    cwnd_ahead: Option<u64>,
    handshake_rate_mbit: Option<u64>,
}

/// Bytes: `mbit` Mbit/s × (`handshake` + 25 ms) + 128 KiB.
pub(crate) fn window_from_handshake(mbit: u64, handshake: std::time::Duration) -> u64 {
    let ms = handshake.as_millis() as u64 + 25;
    mbit * 1_000_000 / 8 * ms / 1000 + (128 << 10)
}

impl LinkLevers {
    /// Once, as the link is built after the handshake.
    pub(crate) fn on_start(&self, quic: &quinn::Connection) {
        if let Some(mbit) = self.handshake_rate_mbit {
            let bytes = window_from_handshake(mbit, quic.rtt());
            warn!(bytes, rtt_ms = quic.rtt().as_millis() as u64, "send window from the handshake");
            quic.set_send_window(bytes);
        }
    }

    pub(crate) fn before_send(&self, quic: &quinn::Connection) {
        if let Some(ahead) = self.cwnd_ahead {
            quic.set_send_window(quic.stats().path.cwnd + ahead);
        }
    }
}

/// Warns for each lever that is on, so a lab flag is never mistaken for a deployment.
pub(super) fn apply(mut config: ServeConfig) -> ServeConfig {
    let lab = &config.lab;
    if lab.force_pool_reads {
        warn!("--force-pool-reads: every read reports a miss; this is a lab flag, not a deployment one");
    }
    if lab.hold_sessions {
        warn!("--hold-sessions: no session is answered; this is a lab flag, not a deployment one");
    }
    if let Some(bytes) = lab.send_window_bytes {
        warn!(bytes, "--send-window-bytes: a lab flag, not a deployment one");
    }
    if let Some(ms) = lab.initial_rtt_ms {
        warn!(ms, "--initial-rtt-ms: a lab flag, not a deployment one");
    }
    if let Some(packets) = lab.packet_threshold {
        warn!(packets, "--packet-threshold: a lab flag, not a deployment one");
    }
    if let Some(rtts) = lab.time_threshold {
        warn!(rtts, "--time-threshold: a lab flag, not a deployment one");
    }
    config.tuning.packet_threshold = lab.packet_threshold;
    config.tuning.time_threshold = lab.time_threshold;
    if let Some(packets) = lab.peer_ack_every {
        warn!(packets, "--peer-ack-every: a lab flag, not a deployment one");
    }
    config.tuning.send_window = config.tuning.send_window.or(lab.send_window_bytes);
    config.tuning.initial_rtt_ms = config.tuning.initial_rtt_ms.or(lab.initial_rtt_ms);
    config.tuning.peer_ack_every = lab.peer_ack_every;
    config.tuning.segmentation_offload = lab.segmentation_offload;
    config
}

pub(super) async fn hold_session(incoming: quinn::Incoming) {
    if let Ok(_unanswered) = IncomingSessionFuture::with_quic_incoming(incoming).await {
        std::future::pending::<()>().await;
    }
}

#[cfg(test)]
mod tests {
    use super::window_from_handshake;
    use std::time::Duration;

    /// The handshake rule at 400 Mbit/s: LIST-W-CAUSE's W of 2.68 MB for c725's 26 ms and 8.38 MB for f140's 140 ms.
    #[test]
    fn window_from_handshake_is_rate_times_round_trip_and_margin() {
        assert_eq!(window_from_handshake(400, Duration::from_millis(26)), 2_550_000 + 131_072);
        assert_eq!(window_from_handshake(400, Duration::from_millis(140)), 8_250_000 + 131_072);
    }
}
